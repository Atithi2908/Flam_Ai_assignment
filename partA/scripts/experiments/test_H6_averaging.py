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

print("=== STEP 1: Original fertility.py (Sentence-Level Macro-Average) ===")
res_orig = subprocess.run([sys.executable, "starter_kit/fertility.py"] + cmd_args, capture_output=True, text=True)
print(res_orig.stdout)

print("=== STEP 2: fertility_corpus_avg.py (Corpus-Level Micro-Average) ===")
res_corp = subprocess.run([sys.executable, "partA/scripts/experiments/fertility_corpus_avg.py"] + cmd_args, capture_output=True, text=True)
print(res_corp.stdout)
