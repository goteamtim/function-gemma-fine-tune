"""
Test the fine-tuned Gridfinity model.

Usage:
    # Interactive mode - type prompts and see raw output + parsed tool call
    python scripts/inference.py --model output/v6_mixed

    # Single prompt
    python scripts/inference.py --model output/v6_mixed --prompt "2x3 bin, 4 tall, scooped"

    # Score on the frozen eval set and write results
    python scripts/inference.py --model output/v6_mixed --eval data/eval/eval_v1.jsonl --out results/eval_v1/bf16/v6_mixed.json

    # Score a checkpoint trained on raw data files (developer message was the literal placeholder)
    python scripts/inference.py --model output/synthetic_v2 --eval data/eval/eval_v1.jsonl --system-prompt placeholder

    # Eval with sampling (non-deterministic)
    python scripts/inference.py --model output/v6_mixed --eval data/eval/eval_v1.jsonl --temperature 0.2
"""

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

# Single source of truth for the tool schema
sys.path.insert(0, str(Path(__file__).parent.parent))
from schema.gridfinity_tool import (  # noqa: E402
    GRIDFINITY_TOOL, REQUIRED_PARAMS, SYSTEM_PROMPT, effective_divisions,
)

# A model should be scored with the developer message it was trained on.
#   canonical   — SYSTEM_PROMPT, injected by prepare_dataset.py (train.jsonl / val.jsonl)
#   placeholder — the literal "system_prompt" string; finetune.py does not substitute it, so
#                 checkpoints trained directly on examples.jsonl / synthetic*.jsonl saw this
#   legacy      — the short prompt inference.py used before 2026-10; reproduces old runs/
SYSTEM_PROMPTS = {
    "canonical": SYSTEM_PROMPT,
    "placeholder": "system_prompt",
    "legacy": (
        "You are a Gridfinity bin generator. Extract parameters from the user's description "
        "and call generate_gridfinity_bin. If you cannot determine the required parameters "
        "(width, depth, height, style), do not call the tool."
    ),
}

# Type and constraint info derived from schema — used for coercion and validation
_PROP = GRIDFINITY_TOOL["parameters"]["properties"]
_PARAM_TYPES = {name: props["type"] for name, props in _PROP.items()}


# Ungated copy of google/functiongemma-270m-it; the adapters were trained on its 4-bit variant
BASE_MODEL = "unsloth/functiongemma-270m-it"


def load_model(model_path: str, precision: str = "bf16"):
    """
    bf16 — merge the LoRA adapter into the 16-bit base weights (how the model would ship).
           Runs on the GPU if there is one, otherwise the CPU.
           A path without adapter_config.json is loaded as a full model, e.g. BASE_MODEL.
    4bit — unsloth 4-bit base + unmerged adapter, as used for runs/ before 2026-10.
    """
    if precision == "bf16":
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        if (Path(model_path) / "adapter_config.json").exists():
            from peft import PeftModel
            base = AutoModelForCausalLM.from_pretrained(BASE_MODEL, dtype=torch.bfloat16)
            model = PeftModel.from_pretrained(base, model_path).merge_and_unload()
        else:
            model = AutoModelForCausalLM.from_pretrained(model_path, dtype=torch.bfloat16)
        device = "cuda" if torch.cuda.is_available() else "cpu"
        return model.to(device).eval(), tokenizer

    from unsloth import FastLanguageModel
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_path,
        max_seq_length=512,
        dtype=None,
        load_in_4bit=True,
    )
    FastLanguageModel.for_inference(model)
    return model, tokenizer


def build_prompt(user_input: str, tokenizer, system_prompt: str = SYSTEM_PROMPT) -> str:
    messages = [
        {"role": "developer", "content": system_prompt},
        {"role": "user",      "content": user_input},
    ]
    # Pass the tool schema so the chat template renders the function declaration
    # block exactly as it appeared during training.
    tools = [{"type": "function", "function": GRIDFINITY_TOOL}]
    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        return tokenizer.apply_chat_template(
            messages,
            tools=tools,
            tokenize=False,
            add_generation_prompt=True,
        )
    # Manual fallback
    return (
        f"<start_of_turn>system\n{system_prompt}<end_of_turn>\n"
        f"<start_of_turn>user\n{user_input}<end_of_turn>\n"
        f"<start_of_turn>model\n"
    )


def run_inference(
    model,
    tokenizer,
    user_input: str,
    max_new_tokens: int = 256,
    temperature: float | None = None,
    system_prompt: str = SYSTEM_PROMPT,
) -> tuple[str, float]:
    """Returns (raw_output, elapsed_seconds). Greedy by default for reproducibility."""
    import torch
    prompt = build_prompt(user_input, tokenizer, system_prompt)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    # Stop at end of turn, or where the model would wait for the tool's response; without
    # this the model keeps generating after <end_function_call> until max_new_tokens.
    stop_ids = [tokenizer.eos_token_id] + tokenizer.convert_tokens_to_ids(
        ["<end_of_turn>", "<start_function_response>"]
    )
    generate_kwargs = dict(
        **inputs,
        max_new_tokens=max_new_tokens,
        eos_token_id=stop_ids,
        pad_token_id=tokenizer.eos_token_id,
    )
    if temperature is not None:
        generate_kwargs["do_sample"] = True
        generate_kwargs["temperature"] = temperature
    else:
        generate_kwargs["do_sample"] = False  # greedy — reproducible benchmarks

    t0 = time.perf_counter()
    with torch.no_grad():
        outputs = model.generate(**generate_kwargs)
    elapsed = time.perf_counter() - t0

    # Decode only the newly generated tokens (keep special tokens for parser)
    generated = outputs[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(generated, skip_special_tokens=False).strip(), elapsed


def _parse_fg_body(body: str) -> dict:
    """
    Parse FunctionGemma's custom k:v body format emitted by chat_template.jinja:
        key:<escape>string<escape>, key:123, key:3.5, key:true/false
    Returns a raw dict (types are still strings/ints/floats/bools as parsed).
    """
    result = {}
    i = 0
    while i < len(body):
        # Skip whitespace and commas between entries
        while i < len(body) and body[i] in " ,\n\r\t":
            i += 1
        if i >= len(body):
            break

        colon = body.find(":", i)
        if colon == -1:
            break
        key = body[i:colon].strip()
        i = colon + 1

        if body[i:].startswith("<escape>"):
            end = body.find("<escape>", i + 8)
            if end == -1:
                break
            result[key] = body[i + 8:end]
            i = end + 8
        elif body[i:i + 4] == "true":
            result[key] = True
            i += 4
        elif body[i:i + 5] == "false":
            result[key] = False
            i += 5
        else:
            end = i
            while end < len(body) and body[end] not in ",}":
                end += 1
            raw_val = body[i:end].strip()
            try:
                result[key] = int(raw_val)
            except ValueError:
                try:
                    result[key] = float(raw_val)
                except ValueError:
                    result[key] = raw_val
            i = end

    return result


def coerce_types(args: dict) -> dict:
    """Normalize parsed arg values to the Python types declared in the schema."""
    out = {}
    for k, v in args.items():
        schema_type = _PARAM_TYPES.get(k)
        try:
            if schema_type == "integer":
                out[k] = int(v)
            elif schema_type == "number":
                out[k] = float(v)
            elif schema_type == "boolean":
                out[k] = v if isinstance(v, bool) else str(v).lower() in ("true", "1", "yes")
            elif schema_type == "string":
                out[k] = str(v)
            else:
                out[k] = v
        except (ValueError, TypeError):
            out[k] = v
    return out


def parse_tool_call(raw_output: str) -> dict | None:
    """
    Extract tool call arguments from the model's raw output.

    Priority order:
    1. FunctionGemma native: <start_function_call>call:name{k:v,...}<end_function_call>
    2. <tool_call>{"name":..., "arguments":{...}}</tool_call>  (legacy fallback)
    3. Raw JSON object fallback
    """
    # Pattern 1 — FunctionGemma native (matches chat_template.jinja output)
    m = re.search(
        r"<start_function_call>call:\w+\{(.*?)\}<end_function_call>",
        raw_output,
        re.DOTALL,
    )
    if m:
        parsed = _parse_fg_body(m.group(1))
        if parsed:
            return coerce_types(parsed)

    # Pattern 2 — <tool_call>...</tool_call>
    m = re.search(r"<tool_call>(.*?)</tool_call>", raw_output, re.DOTALL)
    if m:
        try:
            parsed = json.loads(m.group(1).strip())
            return coerce_types(parsed.get("arguments") or parsed)
        except json.JSONDecodeError:
            pass

    # Pattern 3 — raw JSON object
    m = re.search(r"\{.*\}", raw_output, re.DOTALL)
    if m:
        try:
            parsed = json.loads(m.group(0))
            if "arguments" in parsed:
                return coerce_types(parsed["arguments"])
            if "width" in parsed or "style" in parsed:
                return coerce_types(parsed)
        except json.JSONDecodeError:
            pass

    return None


def validate_args(args: dict) -> tuple[bool, str]:
    missing = REQUIRED_PARAMS - args.keys()
    if missing:
        return False, f"Missing required params: {missing}"
    if args["style"] not in _PROP["style"]["enum"]:
        return False, f"Invalid style: {args['style']}"
    for param in ("width", "depth", "height"):
        val = args[param]
        mn = _PROP[param].get("minimum", float("-inf"))
        mx = _PROP[param].get("maximum", float("inf"))
        if not (mn <= val <= mx):
            return False, f"{param} out of range [{mn},{mx}]: {val}"
    return True, "OK"


def _score_match(predicted: dict | None, gt: dict | None) -> str:
    """
    Classify a prediction into one of six match types:
      exact            — all keys and values match ground truth
      required_match   — required params correct, optional params differ
      wrong_args       — tool called but required params are wrong
      missed_tool_call — ground truth expected a call, model produced none
      correct_rejection — ground truth was no call, model correctly produced none
      false_positive   — ground truth was no call, model incorrectly called the tool
    """
    if gt is not None:
        if predicted is None:
            return "missed_tool_call"
        if predicted == gt:
            return "exact"
        if all(predicted.get(k) == gt.get(k) for k in REQUIRED_PARAMS):
            return "required_match"
        return "wrong_args"
    else:
        return "correct_rejection" if predicted is None else "false_positive"


def _rendered_form(args: dict) -> dict:
    """
    The bin tool_call_to_scad() would actually build from these args: omitted booleans
    are False, and divisions follow effective_divisions(). Two calls with the same
    rendered form produce the same .scad file.
    """
    rendered = {k: args.get(k) for k in ("width", "depth", "height")}
    # style only matters through the scoop and the divisions
    rendered["scoop"] = args.get("style") == "scoop"
    rendered["divisions"] = effective_divisions(args)
    for flag in ("magnet_holes", "screw_holes", "label_tab"):
        rendered[flag] = bool(args.get(flag, False))
    return rendered


def _same_bin(predicted: dict | None, gt: dict | None) -> bool:
    """True if both are valid tool calls that render the same bin, or both are rejections."""
    if predicted is None or gt is None:
        return predicted is None and gt is None
    return validate_args(predicted)[0] and _rendered_form(predicted) == _rendered_form(gt)


def _update_param_stats(stats: dict, predicted: dict, gt: dict) -> None:
    """Accumulate per-param correct/total counts for all params present in gt."""
    for param in gt:
        if param not in stats:
            stats[param] = {"correct": 0, "total": 0}
        stats[param]["total"] += 1
        if predicted.get(param) == gt[param]:
            stats[param]["correct"] += 1


def interactive_mode(model, tokenizer, temperature: float | None, system_prompt: str):
    print("\nGridfinity inference — type a description, 'quit' to exit\n")
    while True:
        try:
            user_input = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.lower() in ("quit", "exit", "q"):
            break
        if not user_input:
            continue

        raw, elapsed = run_inference(model, tokenizer, user_input, temperature=temperature,
                                     system_prompt=system_prompt)
        print(f"\nRaw output:\n  {raw}")
        print(f"Latency: {elapsed * 1000:.0f}ms")

        tool_args = parse_tool_call(raw)
        if tool_args:
            valid, msg = validate_args(tool_args)
            print(f"\nParsed tool call: {json.dumps(tool_args, indent=2)}")
            print(f"Schema valid: {'✓' if valid else '✗'} {'' if valid else msg}")
        else:
            print("\nNo tool call detected (rejection or plain text response)")
        print()


def eval_mode(
    model,
    tokenizer,
    val_path: str,
    out_path: str | None,
    model_path: str,
    temperature: float | None,
    system_prompt_name: str = "canonical",
    precision: str = "bf16",
    predict=None,
):
    """
    Run inference over val.jsonl, compare against ground truth, compute metrics.
    predict: optional fn(user_msg) -> (raw_output, predicted_args, seconds), used instead of the
    local model, e.g. by scripts/baseline_ollama.py.
    """
    examples = []
    with open(val_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("//"):
                examples.append(json.loads(line))

    ALL_MATCH_TYPES = (
        "exact", "required_match", "wrong_args",
        "missed_tool_call", "correct_rejection", "false_positive",
    )
    # Pass rate counts exact matches and correct rejections only (strict).
    # required_match is visible in the breakdown but not inflating the headline number.
    CORRECT_MATCHES = {"exact", "correct_rejection"}
    system_prompt = SYSTEM_PROMPTS[system_prompt_name]

    results = []
    correct = 0
    same_bin = 0
    param_stats: dict[str, dict] = {}
    latencies: list[float] = []

    for i, ex in enumerate(examples):
        messages = ex["messages"]
        user_msg = next(m["content"] for m in messages if m["role"] == "user")
        assistant = next(m for m in messages if m["role"] == "assistant")
        gt_tool_call = None
        if assistant.get("tool_calls"):
            gt_tool_call = assistant["tool_calls"][0]["function"]["arguments"]

        if predict:
            raw, predicted_args, elapsed = predict(user_msg)
        else:
            raw, elapsed = run_inference(model, tokenizer, user_msg, temperature=temperature,
                                         system_prompt=system_prompt)
            predicted_args = parse_tool_call(raw)
        latencies.append(elapsed)
        match = _score_match(predicted_args, gt_tool_call)

        if match in CORRECT_MATCHES:
            correct += 1
        if _same_bin(predicted_args, gt_tool_call):
            same_bin += 1

        # Accumulate per-param stats when both sides produced a tool call
        if gt_tool_call is not None and predicted_args is not None:
            _update_param_stats(param_stats, predicted_args, gt_tool_call)

        results.append({
            "index": i,
            "user": user_msg,
            "raw_output": raw,
            "predicted_args": predicted_args,
            "gt_args": gt_tool_call,
            "match": match,
            "same_bin": _same_bin(predicted_args, gt_tool_call),
            "latency_ms": round(elapsed * 1000, 1),
        })

        running_acc = correct / (i + 1)
        print(
            f"[{i + 1:>3}/{len(examples)}] {match:20s} | "
            f"[acc={running_acc:.2f}] | {user_msg[:55]}"
        )

    total = len(examples)
    pass_rate = correct / total if total > 0 else 0.0
    same_bin_rate = same_bin / total if total > 0 else 0.0
    total_time = sum(latencies)
    mean_latency_ms = (total_time / total * 1000) if total > 0 else 0.0

    param_accuracy = {
        param: {
            "correct": v["correct"],
            "total": v["total"],
            "accuracy": round(v["correct"] / v["total"], 4) if v["total"] > 0 else 0.0,
        }
        for param, v in sorted(param_stats.items())
    }

    summary = {
        "run_date": datetime.now().isoformat(),
        "val_path": val_path,
        "model_path": model_path,
        "temperature": temperature,
        "system_prompt": system_prompt_name,
        "precision": precision,
        "total_examples": total,
        "correct": correct,
        "pass_rate": round(pass_rate, 4),
        "same_bin": same_bin,
        "same_bin_rate": round(same_bin_rate, 4),
        "breakdown": {k: sum(1 for r in results if r.get("match") == k) for k in ALL_MATCH_TYPES},
        "param_accuracy": param_accuracy,
        "total_time_s": round(total_time, 2),
        "mean_latency_ms": round(mean_latency_ms, 1),
        "results": results,
    }

    print(f"\n{'=' * 55}")
    print(f"Pass rate:  {pass_rate:.1%}  ({correct}/{total})  [strict: exact + correct_rejection]")
    print(f"Same bin:   {same_bin_rate:.1%}  ({same_bin}/{total})  [renders identically, or correct rejection]")
    print(f"Breakdown:  {summary['breakdown']}")
    print(f"Latency:    {mean_latency_ms:.0f}ms avg  /  {total_time:.1f}s total")
    if param_accuracy:
        print("\nPer-param accuracy:")
        print(f"  {'param':<15} {'correct':>7} {'total':>7} {'accuracy':>9}")
        print(f"  {'-' * 42}")
        for param, v in param_accuracy.items():
            bar = "█" * int(v["accuracy"] * 10) + "░" * (10 - int(v["accuracy"] * 10))
            print(f"  {param:<15} {v['correct']:>7} {v['total']:>7}   {v['accuracy']:.1%}  {bar}")

    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w") as f:
            json.dump(summary, f, indent=2)
        print(f"\nResults written to {out_path}")

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",       required=True, help="Path to fine-tuned model")
    parser.add_argument("--prompt",      help="Single prompt to test")
    parser.add_argument("--eval",        help="Path to val.jsonl for full eval")
    parser.add_argument("--out",         help="Path to write eval results JSON. Defaults to runs/run_YYYYMMDD_HHMMSS.json")
    parser.add_argument("--temperature", type=float, default=None,
                        help="Sampling temperature. Omit for greedy (default, reproducible).")
    parser.add_argument("--system-prompt", choices=SYSTEM_PROMPTS, default="canonical",
                        help="Developer message to prompt with; match what the model was trained on.")
    parser.add_argument("--precision", choices=["bf16", "4bit"], default="bf16",
                        help="bf16: adapter merged into 16-bit base (default). 4bit: unsloth QLoRA path.")
    args = parser.parse_args()

    print(f"Loading model from {args.model}...")
    model, tokenizer = load_model(args.model, args.precision)
    print("Model loaded.\n")

    if args.eval:
        out_path = args.out or f"runs/run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        eval_mode(model, tokenizer, args.eval, out_path, args.model, args.temperature, args.system_prompt,
                  args.precision)
    elif args.prompt:
        raw, elapsed = run_inference(model, tokenizer, args.prompt, temperature=args.temperature,
                                     system_prompt=SYSTEM_PROMPTS[args.system_prompt])
        print(f"Raw output:\n  {raw}")
        print(f"Latency: {elapsed * 1000:.0f}ms")
        tool_args = parse_tool_call(raw)
        if tool_args:
            valid, msg = validate_args(tool_args)
            print(f"Parsed: {json.dumps(tool_args, indent=2)}")
            print(f"Valid:  {'✓' if valid else '✗'} {'' if valid else msg}")
        else:
            print("No tool call detected.")
    else:
        interactive_mode(model, tokenizer, args.temperature, SYSTEM_PROMPTS[args.system_prompt])
