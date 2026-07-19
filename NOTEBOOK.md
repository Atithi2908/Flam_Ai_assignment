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
Direction: No change.
Magnitude: 0 difference in fertility, 0 difference in tok/char, and 0 difference in reported ratios across all languages.

### Interpretation

Removing `random.seed(1337)` produces identical metrics and output formatting down to exact string equality. The seed plays no role in tokenization or metric calculations.

### Revision

**Classification:** Harmless

`random.seed(1337)` is a leftover line (likely boilerplate for reproducibility) that does not distort metrics or affect behavior. Claiming it as a bug would be incorrect.

---

## H2 – Whitespace Stripping

### Observation

Line 45 of `starter_kit/fertility.py` calls `line = raw.strip()` inside `read_lines(path)` when reading each line of a corpus file. This removes all leading and trailing whitespace characters (spaces, tabs, newlines).

### Hypothesis

The script removes leading and trailing whitespace before tokenization.

If the evaluation corpus contains leading or trailing whitespace on its lines, removing it may affect character count, word count, and tokenization results.

If the corpus is already clean (no leading/trailing spaces or tabs), the effect of `strip()` beyond standard newline removal should be zero.

### Planned Experiment

1. Create an inspection script `partA/scripts/experiments/test_h2_strip.py`.
2. Inspect every line across all four corpus files (`eng_Latn.txt`, `hin_Deva.txt`, `kan_Knda.txt`, `tam_Taml.txt`).
3. For each file, measure:
   - Total lines read
   - Number of lines with leading whitespace (excluding line-ending `\r` and `\n`)
   - Number of lines with trailing whitespace (excluding line-ending `\r` and `\n`)
   - Number of lines where content stripped of line endings differs from content stripped with `.strip()`
4. If modified lines exist, create `fertility_no_strip.py` and measure the numerical impact on fertility and tok/char metrics. If zero lines are modified, evaluate whether `strip()` distorts evaluation on this corpus.

### Result

**Command executed:**
`.venv\Scripts\python partA/scripts/experiments/test_h2_strip.py`

**Output:**
```
Language  Total Lines    Leading Spaces    Trailing Spaces   Modified by strip() 
---------------------------------------------------------------------------------
eng       997            0                 0                 0                   
hin       997            0                 0                 0                   
kan       997            0                 0                 0                   
tam       997            0                 0                 0                   
---------------------------------------------------------------------------------
Total modified lines across all corpora: 0
```

Direction: No change on evaluation corpus.
Magnitude: 0 lines modified out of 3,988 sentences; 0 difference in fertility or tok/char metrics.

### Interpretation

Across all 4 language sub-corpora of FLORES-200 (totaling 3,988 sentences), exactly 0 lines contained leading or trailing spaces/tabs. The only whitespace removed by `raw.strip()` was the line-ending newline character (`\n`), which is standard file IO behavior.

Because the corpus is already clean, `line = raw.strip()` does not modify any content characters or spaces before tokenization.

### Revision

**Classification:** Harmless

On a clean parallel evaluation corpus like FLORES-200, `line = raw.strip()` serves as normal file reading hygiene (removing trailing newlines) without altering sentence text. Calling `raw.strip()` a bug on this corpus would be incorrect.

---

## H3 – Empty Line Handling

### Observation

Lines 46–47 of `starter_kit/fertility.py` contain:
```python
if not line:
    continue
```
inside `read_lines(path)`. If `line` (after `raw.strip()`) is empty (`""`), it is skipped and not appended to `lines`.

### Hypothesis

If the evaluation corpus contains blank/empty lines, `if not line: continue` filters them out, preventing zero-character and zero-word sentences from being passed to `analyze()`.

If the evaluation corpus contains no empty lines, `if not line: continue` has zero effect on line count or metric calculations.

If an empty line were passed to `analyze()`, `len(tokens) / chars` would attempt `0 / 0`, resulting in a `ZeroDivisionError`. Thus, filtering empty lines protects against crashes if messy corpora are read.

### Planned Experiment

1. Scan all four FLORES-200 evaluation corpus files (`eng_Latn.txt`, `hin_Deva.txt`, `kan_Knda.txt`, `tam_Taml.txt`) to count total raw lines, non-empty lines, and empty lines.
2. Create a synthetic corpus file (`temp_empty_line_corpus.txt`) containing an empty line between sentences (`Hello\n\nWorld\n`).
3. Run original `starter_kit/fertility.py` on the synthetic corpus and record execution output.
4. Create `partA/scripts/experiments/fertility_no_skip.py` with only `if not line: continue` removed.
5. Run `fertility_no_skip.py` on the synthetic corpus and record execution output/error.

### Result

**Command executed:**
`.venv\Scripts\python partA/scripts/experiments/test_H3_empty_lines.py`

**Output:**
```
=== STEP 1: Evaluation Corpus Scan ===
Language  Total Raw Lines   Non-Empty Lines   Empty Lines    
-------------------------------------------------------------
eng       997               997               0              
hin       997               997               0              
kan       997               997               0              
tam       997               997               0              
-------------------------------------------------------------
Total empty lines across evaluation corpora: 0

=== STEP 2 & 3: Run original fertility.py on synthetic corpus ===
Return Code: 0
Output:
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
test                      1.00       0.200

=== STEP 4 & 5: Run fertility_no_skip.py on synthetic corpus ===
Return Code: 1
Output:
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------

Stderr:
Traceback (most recent call last):
  File "C:\Users\atith\flam_assignment\partA\scripts\experiments\fertility_no_skip.py", line 91, in <module>
    main()
  File "C:\Users\atith\flam_assignment\partA\scripts\experiments\fertility_no_skip.py", line 76, in main
    fert, tpc = analyze(lines, encode)
                ^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\atith\flam_assignment\partA\scripts\experiments\fertility_no_skip.py", line 50, in analyze
    per_line_tpc.append(len(tokens) / chars)
                        ~~~~~~~~~~~~^~~~~~~
ZeroDivisionError: division by zero
```

Direction: No change on evaluation corpus.
Magnitude: 0 empty lines out of 3,988 sentences in FLORES-200; 0 difference in metrics. On synthetic empty-line input, original script executes cleanly (`returncode 0`), while removing the guard causes a `ZeroDivisionError` crash (`returncode 1`).

### Interpretation

On the FLORES-200 evaluation corpus, there are exactly 0 empty lines. Consequently, the `if not line: continue` branch never executes, meaning removing or keeping it produces identical evaluation results on clean data.

However, on malformed or uncleaned corpora containing blank lines, removing the check allows an empty string `""` to reach `analyze()`. When computing tokens per character (`per_line_tpc.append(len(tokens) / chars)`), `chars = len("") = 0`, causing an immediate `ZeroDivisionError` crash.

### Revision

**Classification:** Harmless

`if not line: continue` is defensive input validation. It has zero effect on the clean FLORES-200 evaluation corpus, but prevents runtime crashes (`ZeroDivisionError`) on malformed datasets containing blank lines. Claiming it as a bug would be incorrect.





