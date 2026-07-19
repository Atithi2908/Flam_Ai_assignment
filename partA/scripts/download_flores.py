from datasets import load_dataset
from pathlib import Path

# Languages required for the assignment
LANGS = [
    "eng_Latn",
    "hin_Deva",
    "kan_Knda",
    "tam_Taml",
]

OUTPUT_DIR = Path("../corpus")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Downloading FLORES-200...")

# Load all languages together
dataset = load_dataset("facebook/flores", "all", split="dev")

print(f"Loaded {len(dataset)} parallel sentences.")

# Save one text file per language
for lang in LANGS:
    filename = OUTPUT_DIR / f"{lang}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        for row in dataset:
            f.write(row[f"sentence_{lang}"] + "\n")

    print(f"Saved {filename}")

print("Done!")