import sys
import subprocess

sys.stdout.reconfigure(encoding='utf-8')

cmd_args = [
    "--corpus", "eng=partA/corpus/eng_Latn.txt",
    "--corpus", "hin=partA/corpus/hin_Deva.txt",
    "--corpus", "kan=partA/corpus/kan_Knda.txt",
    "--corpus", "tam=partA/corpus/tam_Taml.txt",
    "--tokenizer", "gpt2"
]

print("=== STEP 1: Running original fertility.py (WITH Lowercasing) ===")
res_orig = subprocess.run([sys.executable, "starter_kit/fertility.py"] + cmd_args, capture_output=True, text=True)
print(res_orig.stdout)

print("=== STEP 2: Running fertility_no_lower.py (WITHOUT Lowercasing) ===")
res_no_lower = subprocess.run([sys.executable, "partA/scripts/experiments/fertility_no_lower.py"] + cmd_args, capture_output=True, text=True)
print(res_no_lower.stdout)
