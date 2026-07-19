import re
import sys
import subprocess

sys.stdout.reconfigure(encoding='utf-8')

corpora = {
    "eng": "partA/corpus/eng_Latn.txt",
    "hin": "partA/corpus/hin_Deva.txt",
    "kan": "partA/corpus/kan_Knda.txt",
    "tam": "partA/corpus/tam_Taml.txt",
}

print("=== STEP 1: Total Word Counts Across Word-Splitting Methods ===")
print(f"{'Language':<10}{'line.split(\" \")':<20}{'line.split()':<20}{'Empty String Artifacts':<25}")
print("-" * 75)

for lang, path in corpora.items():
    words_naive = 0
    words_collapsed = 0

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip().lower()
            if not line:
                continue
            words_naive += len(line.split(" "))
            words_collapsed += len(line.split())

    diff = words_naive - words_collapsed
    print(f"{lang:<10}{words_naive:<20}{words_collapsed:<20}{diff:<25}")

print("-" * 75)

cmd_args = [
    "--corpus", "eng=partA/corpus/eng_Latn.txt",
    "--corpus", "hin=partA/corpus/hin_Deva.txt",
    "--corpus", "kan=partA/corpus/kan_Knda.txt",
    "--corpus", "tam=partA/corpus/tam_Taml.txt",
    "--tokenizer", "gpt2"
]

print("\n=== STEP 2: Original fertility.py (Naive line.split(\" \")) ===")
res_orig = subprocess.run([sys.executable, "starter_kit/fertility.py"] + cmd_args, capture_output=True, text=True)
print(res_orig.stdout)

# Create variant for line.split() whitespace collapsing
with open("starter_kit/fertility.py", "r", encoding="utf-8") as f:
    orig_code = f.read()

no_space_split_code = orig_code.replace('line.split(" ")', 'line.split()')
with open("partA/scripts/experiments/fertility_split_whitespace.py", "w", encoding="utf-8") as f:
    f.write(no_space_split_code)

print("=== STEP 3: fertility_split_whitespace.py (Collapsed line.split()) ===")
res_ws = subprocess.run([sys.executable, "partA/scripts/experiments/fertility_split_whitespace.py"] + cmd_args, capture_output=True, text=True)
print(res_ws.stdout)

print("=== STEP 4: fertility_split_regex.py (Regex re.findall(r'\\w+')) ===")
res_regex = subprocess.run([sys.executable, "partA/scripts/experiments/fertility_split_regex.py"] + cmd_args, capture_output=True, text=True)
print(res_regex.stdout)
