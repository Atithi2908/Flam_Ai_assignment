import sys

corpora = {
    "eng": "partA/corpus/eng_Latn.txt",
    "hin": "partA/corpus/hin_Deva.txt",
    "kan": "partA/corpus/kan_Knda.txt",
    "tam": "partA/corpus/tam_Taml.txt",
}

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
print(f"Total empty lines across all corpora: {total_empty_overall}")

print("\n--- Testing empty line behavior in analyze() ---")
def dummy_encode(s):
    return []  # empty line encodes to empty list

line = ""
line = line.lower()
tokens = dummy_encode(line)
words = line.split(" ")
chars = len(line)

print(f"Line: '{line}' | Chars: {chars} | Words: {words} (count={len(words)}) | Tokens: {tokens} (count={len(tokens)})")
try:
    fertility = len(tokens) / len(words)
    print(f"Fertility (len(tokens)/len(words)): {fertility}")
    tpc = len(tokens) / chars
    print(f"Tok/Char (len(tokens)/chars): {tpc}")
except ZeroDivisionError as e:
    print(f"Caught expected ZeroDivisionError during tpc calculation: {e}")
