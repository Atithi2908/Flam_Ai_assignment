# Corpus Description

## Overview

To evaluate tokenizer fertility across languages, a multilingual **parallel corpus** was constructed using the **FLORES-200** benchmark dataset. The corpus contains semantically equivalent sentences translated into multiple languages, allowing tokenization statistics to be compared on identical content rather than on unrelated text.

The assignment recommends FLORES-200 as a suitable starting point for multilingual evaluation, making it an appropriate choice for this analysis.

---

## Dataset

- **Dataset:** FLORES-200
- **Split Used:** `dev`
- **Languages Selected:**
  - English (`eng_Latn`)
  - Hindi (`hin_Deva`)
  - Kannada (`kan_Knda`)
  - Tamil (`tam_Taml`)

These four languages were selected because they represent the languages discussed in the intern's report and allow direct comparison between English and major Indic languages.

---

## Corpus Size

The corpus consists of parallel sentences extracted from the FLORES development split.

| Language | File |
|----------|------|
| English | `eng_Latn.txt` |
| Hindi | `hin_Deva.txt` |
| Kannada | `kan_Knda.txt` |
| Tamil | `tam_Taml.txt` |

Each file contains the same number of sentences, with sentence *i* in every file representing a translation of the same underlying content.

---

## Preprocessing

Only minimal preprocessing was performed to preserve the original text.

The preprocessing steps were:

- Extract the selected languages from the FLORES dataset.
- Save each language as a UTF-8 encoded text file.
- Preserve the original sentence order to maintain parallel alignment.
- Remove any leading or trailing whitespace during export.
- No lowercasing was performed.
- No punctuation was removed.
- No Unicode normalization was applied.
- No transliteration or language-specific text normalization was performed.

The objective was to measure tokenizer behavior on naturally occurring text rather than on aggressively normalized input.

---

## Rationale

Using a parallel corpus ensures that differences in tokenizer fertility arise primarily from differences in language and script rather than differences in semantic content or writing style.

Compared to the small demonstration corpus provided with the assignment, FLORES provides a substantially larger and more diverse evaluation set, reducing the risk of drawing conclusions from a small sample.

---

## Limitations

Although FLORES is substantially larger than the provided sample corpus, it is still a curated benchmark dataset and may not perfectly represent production traffic.

Additionally, this corpus contains primarily well-formed written text. The observed tokenizer fertility may differ for conversational text, code-mixed language, social media posts, or domain-specific documents.