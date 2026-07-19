# NOTEBOOK.md

## Goal

Construct a multilingual evaluation corpus for auditing the tokenizer fertility claims in the intern's report.

---

## Hypothesis

The intern's conclusions are based on a very small sample corpus. Using a larger parallel corpus should provide more reliable measurements.

---

## Experiment 1: Corpus Selection

### Actions

- Reviewed the assignment requirements.
- Chose **FLORES-200** as the evaluation corpus since it is recommended in the assignment and provides parallel translations.
- Selected four languages:
  - English (`eng_Latn`)
  - Hindi (`hin_Deva`)
  - Kannada (`kan_Knda`)
  - Tamil (`tam_Taml`)

### Observation

The dataset is gated on Hugging Face. The initial download failed due to missing access permission.

### Revision

Requested access, authenticated, and successfully downloaded the dataset.

---

## Experiment 2: Corpus Verification

### Actions

- Exported the selected languages into separate UTF-8 text files.
- Compared the first few sentences across all languages.
- Verified the number of sentences in each file.

### Result

- The sentences are parallel translations of the same content.
- Each language file contains **997 aligned sentences**.

### Conclusion

The corpus is suitable for comparing tokenizer behavior across languages.

---

## A1 Status

- ✅ Selected FLORES-200
- ✅ Downloaded dataset
- ✅ Extracted English, Hindi, Kannada and Tamil
- ✅ Verified sentence alignment
- ✅ Verified 997 aligned sentences per language
- ✅ Documented the corpus (`corpus_description.md`)

**Status:** A1 Complete

---

## Next Step

Audit the implementation of `fertility.py` before running tokenizer experiments.