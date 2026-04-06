import sys

input_path = sys.argv[1] if len(sys.argv) > 1 else "../data/examples.jsonl"
output_path = sys.argv[2] if len(sys.argv) > 2 else input_path.replace(".jsonl", ".clean.jsonl")

with open(input_path, "r", encoding="utf-8") as fin, open(output_path, "w", encoding="utf-8") as fout:
    for line in fin:
        if line.strip().startswith("//") or not line.strip():
            continue
        fout.write(line)

print(f"Wrote cleaned file to {output_path}")
