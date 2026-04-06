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
from pathlib import Path

# -------------------------------------------------------------------
# NOTE: FunctionGemma's exact special token format should be verified
# against the model card at:
# https://huggingface.co/google/functiongemma-270m-it
# The prompt formatter below follows the standard Gemma IT format.
# -------------------------------------------------------------------

def load_jsonl(path: str) -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def format_example(example: dict, tokenizer) -> str:
    """
    Convert a messages-style example into the model's expected prompt format.
    Unsloth's apply_chat_template handles this if the tokenizer has a chat template.
    Falls back to manual formatting if not.
    """
    messages = example["messages"]

    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False
        )

    # Manual fallback - adjust special tokens to match your model's card
    parts = []
    for msg in messages:
        role = msg["role"]
        content = msg.get("content") or ""

        if msg.get("tool_calls"):
            tc = msg["tool_calls"][0]["function"]
            content = f"<tool_call>{json.dumps({'name': tc['name'], 'arguments': tc['arguments']})}</tool_call>"

        parts.append(f"<start_of_turn>{role}\n{content}<end_of_turn>")

    parts.append("<start_of_turn>model\n")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="google/functiongemma-270m-it", help="Base model id or path")
    parser.add_argument("--data", default="data/examples.jsonl")
    parser.add_argument("--val_data", default=None, help="Optional held-out validation set")
    parser.add_argument("--output", default="output/gridfinity-v1")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--lora_rank", type=int, default=16)
    parser.add_argument("--lora_alpha", type=int, default=32)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--grad_accum", type=int, default=4)
    parser.add_argument("--max_seq_len", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Unsloth fast loading + 4-bit quantization (RTX 3060 12GB friendly)
    # ------------------------------------------------------------------
    from unsloth import FastLanguageModel
    import torch

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_len,
        dtype=None,           # auto-detect
        load_in_4bit=True,
    )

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
    from transformers import TrainingArguments

    training_args = TrainingArguments(
        output_dir=args.output,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_ratio=0.05,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        logging_steps=10,
        eval_strategy="epoch" if val_dataset else "no",
        save_strategy="epoch",
        load_best_model_at_end=True if val_dataset else False,
        seed=args.seed,
        report_to="none",   # swap to "wandb" if you want tracking
    )

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        dataset_text_field="text",
        max_seq_length=args.max_seq_len,
        args=training_args,
    )

    trainer.train()

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------
    Path(args.output).mkdir(parents=True, exist_ok=True)
    model.save_pretrained(args.output)
    tokenizer.save_pretrained(args.output)
    print(f"\nModel saved to {args.output}")


if __name__ == "__main__":
    main()
