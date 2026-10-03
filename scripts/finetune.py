"""
Fine-tune FunctionGemma on Gridfinity tool-calling dataset using Unsloth + QLoRA.

Setup:
    pip install unsloth
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

Usage:
    python scripts/finetune.py --data data/examples.jsonl --output output/gridfinity-v1
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from schema.gridfinity_tool import GRIDFINITY_TOOL  # noqa: E402

# -------------------------------------------------------------------
# NOTE: FunctionGemma's exact special token format should be verified
# against the model card at:
# https://huggingface.co/google/functiongemma-270m-it
# The prompt formatter below follows the standard Gemma IT format.
# -------------------------------------------------------------------

class LossLogger:
    """Accumulates per-step train loss and per-epoch eval loss via Trainer callbacks."""

    def __init__(self):
        self.loss_log: list[dict] = []
        self.eval_loss: float | None = None

    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs and "loss" in logs:
            entry = {
                "step": state.global_step,
                "loss": round(logs["loss"], 6),
                "learning_rate": logs.get("learning_rate"),
            }
            self.loss_log.append(entry)
            lr = entry["learning_rate"]
            lr_str = f"  lr={lr:.2e}" if lr is not None else ""
            print(f"  step {state.global_step:>4}/{state.max_steps}  "
                  f"loss={entry['loss']:.4f}{lr_str}")

    def on_epoch_end(self, args, state, control, **kwargs):
        epoch = int(state.epoch)
        print(f"{'─' * 50}")
        print(f"  Epoch {epoch} complete  (step {state.global_step}/{state.max_steps})")
        print(f"{'─' * 50}")

    def on_evaluate(self, args, state, control, metrics=None, **kwargs):
        if metrics and "eval_loss" in metrics:
            self.eval_loss = round(metrics["eval_loss"], 6)
            print(f"  eval_loss={self.eval_loss:.4f}")


def load_jsonl(path: str) -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip() and not line.lstrip().startswith("//")]


# Tool definition in the format apply_chat_template expects
_TOOLS = [{"type": "function", "function": GRIDFINITY_TOOL}]


def format_example(example: dict, tokenizer) -> str:
    """
    Convert a messages-style example into the model's expected prompt format.
    Passes the tool schema to apply_chat_template so the model sees the function
    definition block in every training example — matching inference-time behaviour.
    Falls back to manual formatting if the tokenizer has no chat template.
    """
    messages = example["messages"]

    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        return tokenizer.apply_chat_template(
            messages,
            tools=_TOOLS,
            tokenize=False,
            add_generation_prompt=False
        )

    # Manual fallback — FunctionGemma tool-call format
    parts = []
    for msg in messages:
        role = msg["role"]
        content = msg.get("content") or ""

        if msg.get("tool_calls"):
            tc = msg["tool_calls"][0]["function"]
            content = (
                f"<start_function_call>call:{tc['name']}\n"
                f"{json.dumps(tc['arguments'])}<end_function_call>"
            )

        parts.append(f"<start_of_turn>{role}\n{content}<end_of_turn>")

    parts.append("<start_of_turn>model\n")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=None,
                        help="Base model id or path. Defaults to the unsloth copy of FunctionGemma 270M "
                             "for --precision (the pre-quantized one for 4bit, as the April runs used)")
    parser.add_argument("--precision", choices=["bf16", "4bit"], default="bf16",
                        help="Precision of the frozen base: bf16 = LoRA (default, D7), 4bit = QLoRA")
    parser.add_argument("--data", default="data/examples.jsonl")
    parser.add_argument("--val_data", default=None, help="Optional held-out validation set")
    parser.add_argument("--output", default=None,
                        help="Output dir. Defaults to output/gridfinity_e{epochs}_r{rank}_HHMMSS")
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--full", action="store_true",
                        help="Full fine-tune: train every weight instead of a LoRA adapter (bf16 only)")
    parser.add_argument("--lora_rank", type=int, default=16)
    parser.add_argument("--lora_alpha", type=int, default=32)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--grad_accum", type=int, default=4)
    parser.add_argument("--max_seq_len", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.full and args.precision != "bf16":
        parser.error("--full needs --precision bf16")
    if args.model is None:
        args.model = {"bf16": "unsloth/functiongemma-270m-it",
                      "4bit": "unsloth/functiongemma-270m-it-unsloth-bnb-4bit"}[args.precision]
    if args.output is None:
        args.output = (
            f"output/gridfinity_e{args.epochs}_r{args.lora_rank}"
            f"_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )

    # ------------------------------------------------------------------
    # Unsloth fast loading; the base is 4-bit only for QLoRA
    # ------------------------------------------------------------------
    from unsloth import FastLanguageModel
    import torch

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_len,
        dtype=None,           # auto-detect
        load_in_4bit=args.precision == "4bit",
        full_finetuning=args.full,
    )

    if not args.full:
        model = FastLanguageModel.get_peft_model(
            model,
            r=args.lora_rank,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                            "gate_proj", "up_proj", "down_proj"],
            lora_alpha=args.lora_alpha,
            lora_dropout=0.05,
            bias="none",
            use_gradient_checkpointing=True,
            random_state=args.seed,
        )
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)

    # ------------------------------------------------------------------
    # Dataset
    # ------------------------------------------------------------------
    from datasets import Dataset

    def make_dataset(path: str) -> Dataset:
        raw = load_jsonl(path)
        formatted = [{"text": format_example(ex, tokenizer)} for ex in raw]
        return Dataset.from_list(formatted)

    train_dataset = make_dataset(args.data)
    val_dataset = make_dataset(args.val_data) if args.val_data else None

    print(f"Train examples: {len(train_dataset)}")
    if val_dataset:
        print(f"Val examples:   {len(val_dataset)}")

    # Quick sanity check - print the first formatted example
    print("\n--- First training example (formatted) ---")
    print(train_dataset[0]["text"][:500])
    print("---\n")

    # ------------------------------------------------------------------
    # Trainer
    # ------------------------------------------------------------------
    from trl import SFTTrainer
    from transformers import TrainingArguments, TrainerCallback

    # Wrap LossLogger as a proper TrainerCallback
    class _LossLoggerCallback(LossLogger, TrainerCallback):
        pass

    loss_logger = _LossLoggerCallback()

    tb_log_dir = str(Path("runs") / "tensorboard")
    os.environ["TENSORBOARD_LOGGING_DIR"] = tb_log_dir

    import math
    total_steps = math.ceil(len(train_dataset) / (args.batch_size * args.grad_accum)) * args.epochs
    warmup_steps = max(1, round(total_steps * 0.05))

    print(f"\n{'═' * 50}")
    print(f"  Training config")
    print(f"{'═' * 50}")
    print(f"  model        {args.model}")
    print(f"  data         {args.data} ({len(train_dataset)} examples)")
    if val_dataset:
        print(f"  val_data     {args.val_data} ({len(val_dataset)} examples)")
    print(f"  output       {args.output}")
    print(f"  epochs       {args.epochs}")
    print(f"  lr           {args.lr}")
    if args.full:
        print(f"  full         all weights")
    else:
        print(f"  lora_rank    {args.lora_rank}  alpha={args.lora_alpha}")
    print(f"  trainable    {trainable:,} params")
    print(f"  batch_size   {args.batch_size}  grad_accum={args.grad_accum}")
    print(f"  total_steps  {total_steps}  warmup={warmup_steps}")
    print(f"  base         {args.precision}")
    print(f"  compute      {'bf16' if torch.cuda.is_bf16_supported() else 'fp16'}")
    print(f"  tensorboard  {tb_log_dir}")
    print(f"{'═' * 50}\n")

    training_args = TrainingArguments(
        output_dir=args.output,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_steps=warmup_steps,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        logging_steps=10,
        eval_strategy="epoch" if val_dataset else "no",
        save_strategy="epoch",
        load_best_model_at_end=True if val_dataset else False,
        seed=args.seed,
        report_to="tensorboard",
    )

    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        dataset_text_field="text",
        max_seq_length=args.max_seq_len,
        args=training_args,
        callbacks=[loss_logger],
    )

    print("\nStarting training...\n")
    train_result = trainer.train()

    metrics = train_result.metrics if hasattr(train_result, "metrics") else {}
    final_train_loss = (
        round(loss_logger.loss_log[-1]["loss"], 6) if loss_logger.loss_log else None
    )
    print(f"\n{'═' * 50}")
    print(f"  Training complete")
    print(f"{'═' * 50}")
    print(f"  final train loss  {final_train_loss}")
    if loss_logger.eval_loss is not None:
        print(f"  final eval  loss  {loss_logger.eval_loss}")
    print(f"  runtime           {metrics.get('train_runtime', 0):.0f}s")
    print(f"  samples/sec       {metrics.get('train_samples_per_second', 0):.2f}")
    print(f"{'═' * 50}\n")

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------
    Path(args.output).mkdir(parents=True, exist_ok=True)
    model.save_pretrained(args.output)
    tokenizer.save_pretrained(args.output)
    print(f"\nModel saved to {args.output}")

    # ------------------------------------------------------------------
    # Training summary JSON  (runs/train_YYYYMMDD_HHMMSS.json)
    # ------------------------------------------------------------------
    metrics = train_result.metrics if hasattr(train_result, "metrics") else {}
    summary = {
        "run_date": datetime.now().isoformat(),
        "model": args.model,
        "precision": args.precision,
        "full_finetune": args.full,
        "trainable_params": trainable,
        "output": args.output,
        "data": args.data,
        "val_data": args.val_data,
        "hyperparams": {
            "epochs": args.epochs,
            "lr": args.lr,
            "lora_rank": args.lora_rank,
            "lora_alpha": args.lora_alpha,
            "batch_size": args.batch_size,
            "grad_accum": args.grad_accum,
            "max_seq_len": args.max_seq_len,
            "seed": args.seed,
        },
        "train_runtime_s": round(metrics.get("train_runtime", 0), 2),
        "train_samples_per_second": round(metrics.get("train_samples_per_second", 0), 4),
        "final_train_loss": final_train_loss,
        "final_eval_loss": loss_logger.eval_loss,
        "loss_log": loss_logger.loss_log,
        "tensorboard_dir": tb_log_dir,
    }
    runs_dir = Path("runs")
    runs_dir.mkdir(exist_ok=True)
    train_out = runs_dir / f"train_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    train_out.write_text(json.dumps(summary, indent=2))
    print(f"Training summary written to {train_out}")
    print(f"TensorBoard logs: tensorboard --logdir {tb_log_dir}")


if __name__ == "__main__":
    main()
