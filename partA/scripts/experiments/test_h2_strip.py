import os

corpora = {
    "eng": "partA/corpus/eng_Latn.txt",
    "hin": "partA/corpus/hin_Deva.txt",
    "kan": "partA/corpus/kan_Knda.txt",
    "tam": "partA/corpus/tam_Taml.txt",
}

print(f"{'Language':<10}{'Total Lines':<15}{'Leading Spaces':<18}{'Trailing Spaces':<18}{'Modified by strip()':<20}")
print("-" * 81)

total_modified_overall = 0

for lang, path in corpora.items():
    total_lines = 0
    leading_spaces = 0
    trailing_spaces = 0
    modified = 0

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            total_lines += 1
            # Remove trailing newline characters (\n and \r) to inspect content whitespace
            line_no_nl = raw.rstrip("\r\n")
            
            has_leading = line_no_nl.startswith(" ") or line_no_nl.startswith("\t")
            has_trailing = line_no_nl.endswith(" ") or line_no_nl.endswith("\t")
            
            if has_leading:
                leading_spaces += 1
            if has_trailing:
                trailing_spaces += 1
                
            # Check if stripping leading/trailing whitespace changes the line text
            if line_no_nl != line_no_nl.strip():
                modified += 1

    total_modified_overall += modified
    print(f"{lang:<10}{total_lines:<15}{leading_spaces:<18}{trailing_spaces:<18}{modified:<20}")

print("-" * 81)
print(f"Total modified lines across all corpora: {total_modified_overall}")
