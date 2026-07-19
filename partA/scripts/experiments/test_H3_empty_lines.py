import sys
import os
import subprocess

# Step 1: Scan evaluation corpus
corpora = {
    "eng": "partA/corpus/eng_Latn.txt",
    "hin": "partA/corpus/hin_Deva.txt",
    "kan": "partA/corpus/kan_Knda.txt",
    "tam": "partA/corpus/tam_Taml.txt",
}

print("=== STEP 1: Evaluation Corpus Scan ===")
print(f"{'Language':<10}{'Total Raw Lines':<18}{'Non-Empty Lines':<18}{'Empty Lines':<15}")
print("-" * 61)

total_empty_overall = 0

for lang, path in corpora.items():
    total_raw = 0
    non_empty = 0
    empty = 0

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            total_raw += 1
            line = raw.strip()
            if not line:
                empty += 1
            else:
                non_empty += 1

    total_empty_overall += empty
    print(f"{lang:<10}{total_raw:<18}{non_empty:<18}{empty:<15}")

print("-" * 61)
print(f"Total empty lines across evaluation corpora: {total_empty_overall}\n")

# Step 2: Create synthetic corpus with a blank line
temp_corpus_path = "partA/scripts/experiments/temp_empty_line_corpus.txt"
with open(temp_corpus_path, "w", encoding="utf-8") as f:
    f.write("Hello\n\nWorld\n")

print("=== STEP 2 & 3: Run original fertility.py on synthetic corpus ===")
cmd_orig = [
    sys.executable,
    "starter_kit/fertility.py",
    "--corpus", f"test={temp_corpus_path}",
    "--tokenizer", "gpt2"
]
res_orig = subprocess.run(cmd_orig, capture_output=True, text=True)
print("Return Code:", res_orig.returncode)
print("Output:\n" + res_orig.stdout)
if res_orig.stderr:
    print("Stderr:\n" + res_orig.stderr)

print("=== STEP 4 & 5: Run fertility_no_skip.py on synthetic corpus ===")
cmd_no_skip = [
    sys.executable,
    "partA/scripts/experiments/fertility_no_skip.py",
    "--corpus", f"test={temp_corpus_path}",
    "--tokenizer", "gpt2"
]
res_no_skip = subprocess.run(cmd_no_skip, capture_output=True, text=True)
print("Return Code:", res_no_skip.returncode)
print("Output:\n" + res_no_skip.stdout)
print("Stderr:\n" + res_no_skip.stderr)

# Clean up temp corpus file
if os.path.exists(temp_corpus_path):
    os.remove(temp_corpus_path)
