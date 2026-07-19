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

---

## H1 – Unused random seed

### Observation

Line 25 of `starter_kit/fertility.py` imports `random` and sets `random.seed(1337)`.

### Hypothesis

The `random` module is never invoked anywhere else in `fertility.py`. Setting `random.seed(1337)` has no effect on execution, output, or metric calculations.

### Experiment

1. Searched `starter_kit/fertility.py` for any usage of `random`.
2. Created a copy of `starter_kit/fertility.py` without `random.seed(1337)`.
3. Ran both versions on the FLORES-200 multilingual corpus (`eng`, `hin`, `kan`, `tam`) using `gpt2`:
   `python starter_kit/fertility.py --corpus eng=partA/corpus/eng_Latn.txt --corpus hin=partA/corpus/hin_Deva.txt --corpus kan=partA/corpus/kan_Knda.txt --corpus tam=partA/corpus/tam_Taml.txt --tokenizer gpt2`
4. Evaluated equality of both execution outputs.

### Result

```
--- ORIGINAL OUTPUT ---
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
eng                       1.28       0.215
hin                       7.82       1.528
kan                      22.15       2.655
tam                      24.73       2.717

hin is 6.10x the fertility of eng (worse tokenization)
kan is 17.27x the fertility of eng (worse tokenization)
tam is 19.28x the fertility of eng (worse tokenization)

--- NO SEED OUTPUT ---
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
eng                       1.28       0.215
hin                       7.82       1.528
kan                      22.15       2.655
tam                      24.73       2.717

hin is 6.10x the fertility of eng (worse tokenization)
kan is 17.27x the fertility of eng (worse tokenization)
tam is 19.28x the fertility of eng (worse tokenization)

--- ARE OUTPUTS EXACTLY IDENTICAL? ---
True
```

### Interpretation

Removing `random.seed(1337)` produces identical metrics and output formatting down to exact string equality. The seed plays no role in tokenization or metric calculations.

### Revision

**Classification:** Harmless

`random.seed(1337)` is a leftover line (likely boilerplate for reproducibility) that does not distort metrics or affect behavior. Claiming it as a bug would be incorrect.