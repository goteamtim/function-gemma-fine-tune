"""
Score an off-the-shelf Ollama model on the frozen eval, with no fine-tuning: the "why not just
prompt a bigger model?" baseline. Same tool schema, same SYSTEM_PROMPT, same scoring as
scripts/inference.py. Only structured tool calls count; JSON written into a text reply is a
non-call, since an app wouldn't execute it.

Usage:
    .venv/bin/python scripts/baseline_ollama.py llama3.1:8b
    .venv/bin/python scripts/summarize_results.py results/eval_v1/ollama
"""

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))
from schema.gridfinity_tool import GRIDFINITY_TOOL, SYSTEM_PROMPT  # noqa: E402
from inference import coerce_types, eval_mode  # noqa: E402

OLLAMA_CHAT = "http://localhost:11434/api/chat"


def chat(model: str, user_msg: str, think: bool | None = None) -> dict:
    """think=None leaves the model's default (gemma4: reasoning on)."""
    body = {
        "model": model,
        "stream": False,
        "options": {"temperature": 0, "seed": 42},
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_msg}],
        "tools": [{"type": "function", "function": GRIDFINITY_TOOL}],
    }
    if think is not None:
        body["think"] = think
    req = urllib.request.Request(OLLAMA_CHAT, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.load(resp)["message"]


def make_predict(model: str):
    def predict(user_msg: str):
        t0 = time.perf_counter()
        message = chat(model, user_msg)
        elapsed = time.perf_counter() - t0
        calls = message.get("tool_calls") or []
        args = coerce_types(calls[0]["function"]["arguments"]) if calls else None
        return json.dumps(message), args, elapsed
    return predict


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", help="Ollama model tag, e.g. llama3.1:8b")
    parser.add_argument("--eval", default="data/eval/eval_v1.jsonl")
    parser.add_argument("--out", help="Default: results/eval_v1/ollama/<model>.json")
    args = parser.parse_args()
    out = args.out or f"results/eval_v1/ollama/{args.model.replace(':', '-')}.json"

    chat(args.model, "hello")  # load the model so the first example's latency doesn't include it
    eval_mode(None, None, args.eval, out, f"ollama:{args.model}", temperature=0.0,
              system_prompt_name="canonical", precision="ollama", predict=make_predict(args.model))
    # unload, freeing the GPU
    unload = json.dumps({"model": args.model, "keep_alive": 0}).encode()
    urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate", unload,
                                                  {"Content-Type": "application/json"}))
