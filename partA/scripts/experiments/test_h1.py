import sys
import subprocess

def run_script(script_path):
    cmd = [
        sys.executable,
        script_path,
        "--corpus", "eng=partA/corpus/eng_Latn.txt",
        "--corpus", "hin=partA/corpus/hin_Deva.txt",
        "--corpus", "kan=partA/corpus/kan_Knda.txt",
        "--corpus", "tam=partA/corpus/tam_Taml.txt",
        "--tokenizer", "gpt2"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout

# Read original fertility.py
with open("starter_kit/fertility.py", "r", encoding="utf-8") as f:
    orig_code = f.read()

# Run original
out_orig = run_script("starter_kit/fertility.py")

# Create copy without random.seed(1337)
no_seed_code = orig_code.replace("random.seed(1337)", "# random.seed(1337)")
with open("partA/scripts/experiments/fertility_no_seed.py", "w", encoding="utf-8") as f:
    f.write(no_seed_code)

out_no_seed = run_script("partA/scripts/experiments/fertility_no_seed.py")

print("--- ORIGINAL OUTPUT ---")
print(out_orig)

print("--- NO SEED OUTPUT ---")
print(out_no_seed)

print("--- ARE OUTPUTS EXACTLY IDENTICAL? ---")
print(out_orig == out_no_seed)
