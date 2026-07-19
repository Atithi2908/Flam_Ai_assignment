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

---

## H4 – Lowercasing Preprocessing

### Observation

Line 60 of `starter_kit/fertility.py` calls `line = line.lower()` inside `analyze()` before passing each sentence to `encode(line)`.

### Hypothesis

The script converts all text to lowercase before tokenization.

For cased scripts like English (`eng_Latn`), lowercasing converts uppercase characters to lowercase, which may alter token counts and fertility metrics depending on how the tokenizer represents casing.

For uncased scripts like Hindi (`hin_Deva`), Kannada (`kan_Knda`), and Tamil (`tam_Taml`), lowercasing should have zero effect on line text, token counts, or fertility metrics.

### Planned Experiment

1. Create `partA/scripts/experiments/test_H4_lowercase.py`.
2. Create `partA/scripts/experiments/fertility_no_lower.py` with `line = line.lower()` removed.
3. Run both `starter_kit/fertility.py` (with lowercasing) and `fertility_no_lower.py` (without lowercasing) on all four FLORES-200 corpora (`eng`, `hin`, `kan`, `tam`) using `gpt2`.
4. Measure and compare fertility (tok/word) and tok/char metrics across both versions.

### Result

**Command executed:**
`.venv\Scripts\python partA/scripts/experiments/test_H4_lowercase.py`

**Output:**
```
=== STEP 1: Running original fertility.py (WITH Lowercasing) ===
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

=== STEP 2: Running fertility_no_lower.py (WITHOUT Lowercasing) ===
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
eng                       1.24       0.208
hin                       7.82       1.528
kan                      22.15       2.655
tam                      24.73       2.717

hin is 6.33x the fertility of eng (worse tokenization)
kan is 17.91x the fertility of eng (worse tokenization)
tam is 20.00x the fertility of eng (worse tokenization)
```

Direction: Lowercasing increases English fertility (+0.04 tok/word, +0.007 tok/char) while leaving Indic languages completely unchanged (0.00 difference). Consequently, lowercasing reduces the reported relative fertility ratio of Indic languages vs English.
Magnitude:
- English fertility shift: 1.24 $\rightarrow$ 1.28 (+0.04 tok/word, +3.23%)
- English tok/char shift: 0.208 $\rightarrow$ 0.215 (+0.007 tok/char, +3.37%)
- Hindi vs English ratio shift: 6.33x $\rightarrow$ 6.10x (-0.23x)
- Kannada vs English ratio shift: 17.91x $\rightarrow$ 17.27x (-0.64x)
- Tamil vs English ratio shift: 20.00x $\rightarrow$ 19.28x (-0.72x)

### Interpretation

Lowercasing changes the English input before tokenization, increasing English fertility from 1.24 to 1.28 (+3.23%) and tok/char from 0.208 to 0.215 (+3.37%).

In contrast, Hindi, Kannada, and Tamil input remain completely unchanged because these Indic scripts have no letter case distinction.

Because English is used as the baseline (`base = langs[0]`), the increase in English fertility decreases every reported Indic/English comparison ratio (Hindi/English ratio drops from 6.33x to 6.10x, Kannada from 17.91x to 17.27x, Tamil from 20.00x to 19.28x).

The experiment measures this numerical effect, but does not determine whether lowercasing is the correct evaluation methodology.

### Revision

**Classification:** Intentional preprocessing (not a coding bug)

Lowercasing intentionally changes the English evaluation text before tokenization and therefore slightly changes the reported fertility metrics and cross-language ratios.

This behavior is explicitly documented in the source code ("lowercase so casing doesn't add noise to the comparison") and is therefore an intentional methodological preprocessing step rather than an implementation defect.

---

## H5 – Word Splitting Methodology

### Observation

Line 62 of `starter_kit/fertility.py` computes word count via `words = line.split(" ")` inside `analyze()`.

### Hypothesis

The script counts words by splitting each line on single space characters (`" "`).

If the text contains multiple consecutive spaces (e.g., `"  "`), splitting strictly on `" "` creates empty string elements (`""`) in the `words` list, artificially inflating the word count `len(words)`.

Comparing `line.split(" ")` with standard whitespace splitting `line.split()` (which collapses arbitrary whitespace runs) will measure how splitting on explicit single spaces distorts word counts and reported fertility metrics.

### Planned Experiment

1. Create `partA/scripts/experiments/test_H5_split.py`.
2. Inspect all 3,988 sentences in FLORES-200 to count total words using:
   - Naive `line.split(" ")` (original)
   - Collapsed whitespace `line.split()`
3. Measure the number of empty string elements (`""`) produced by `line.split(" ")` per language.
4. Create `partA/scripts/experiments/fertility_split_whitespace.py` with `line.split()`.
5. Run both `starter_kit/fertility.py` (with `line.split(" ")`) and `fertility_split_whitespace.py` (with `line.split()`) on the FLORES-200 corpus using `gpt2` and compare reported fertility metrics.

### Result

**Command executed:**
`.venv\Scripts\python partA/scripts/experiments/test_H5_split.py`

**Output:**
```
=== STEP 1: Word Counts: line.split(" ") vs line.split() ===
Language  line.split(" ")     line.split()        Empty String Artifacts   
---------------------------------------------------------------------------
eng       20955               20954               1                        
hin       24616               24607               9                        
kan       16122               15430               692                      
tam       16235               16134               101                      
---------------------------------------------------------------------------

=== STEP 2: Running Original fertility.py (line.split(" ")) ===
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

=== STEP 3: Running fertility_split_whitespace.py (line.split()) ===
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
eng                       1.28       0.215
hin                       7.83       1.528
kan                      22.95       2.655
tam                      24.87       2.717

hin is 6.10x the fertility of eng (worse tokenization)
kan is 17.89x the fertility of eng (worse tokenization)
tam is 19.39x the fertility of eng (worse tokenization)
```

Direction: `line.split(" ")` creates empty string elements `""` whenever multiple consecutive spaces occur. In Kannada, this introduces 692 empty string elements across 997 sentences, artificially inflating the word count denominator and under-reporting Kannada sentence-level fertility from 22.95 down to 22.15 (-0.80 tok/word).
Magnitude:
- Kannada fertility error: 22.15 vs 22.95 (-0.80 tok/word, -3.49% distortion).
- Tamil fertility error: 24.73 vs 24.87 (-0.14 tok/word).
- Hindi fertility error: 7.82 vs 7.83 (-0.01 tok/word).
- Kannada vs English ratio error: 17.27x vs 17.89x (-0.62x shift due to multiple-space artifacts).

### Interpretation

`line.split(" ")` contains a direct implementation bug: splitting on explicit single space characters `" "` fails to collapse consecutive whitespace (`"  "`), generating empty string tokens `""` that enter the `words` list.

In Kannada, where 692 multiple-space instances exist in FLORES-200, these empty string tokens inflate `len(words)` from 15,430 to 16,122. Because `len(words)` is in the denominator (`len(tokens) / len(words)`), this bug artificially depresses reported Kannada fertility by -0.80 tokens/word.

### Revision

**Classification:** Confirmed implementation bug

`line.split(" ")` is an implementation bug. Splitting strictly on `" "` creates empty string elements on multiple spaces, inflating word counts and distorting reported fertility metrics (under-reporting Kannada fertility by -0.80 tokens per word). The standard Python string split `line.split()` should be used instead.

---

## H6 – Averaging Strategy

### Observation

Lines 56–67 of `starter_kit/fertility.py` compute fertility and tok/char as an unweighted sentence-level macro-average:
```python
per_line_fertility.append(len(tokens) / len(words))
per_line_tpc.append(len(tokens) / chars)
...
return sum(per_line_fertility) / n, sum(per_line_tpc) / n
```
This averages per-line ratios (`len(tokens) / len(words)`) across all sentences $n$.

### Hypothesis

The script computes fertility using sentence-level macro-averaging (mean of ratios: $\frac{1}{n} \sum \frac{\text{tokens}_i}{\text{words}_i}$).

Because the mean of ratios is mathematically not equal to the ratio of totals ($\frac{\sum \text{tokens}}{\sum \text{words}}$), sentence-level averaging gives equal weight to short and long sentences regardless of word count.

Comparing sentence-level macro-averaging with corpus-level micro-averaging (`total_tokens / total_words` and `total_tokens / total_chars`) will measure whether sentence-level averaging introduces mathematical skew or alters reported fertility metrics and cross-language comparative ratios.

### Planned Experiment

1. Create `partA/scripts/experiments/test_H6_averaging.py`.
2. Create `partA/scripts/experiments/fertility_corpus_avg.py` which computes corpus-level micro-averages (`sum(all_tokens) / sum(all_words)` and `sum(all_tokens) / sum(all_chars)`).
3. Run both `starter_kit/fertility.py` (sentence-level macro-average) and `fertility_corpus_avg.py` (corpus-level micro-average) on the FLORES-200 corpus using `gpt2`.
4. Measure and compare reported fertility (tok/word), tok/char, and cross-language comparative ratios numerically.

### Result

**Command executed:**
`.venv\Scripts\python partA/scripts/experiments/test_H6_averaging.py`

**Output:**
```
=== STEP 1: Original fertility.py (Sentence-Level Macro-Average) ===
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

=== STEP 2: fertility_corpus_avg.py (Corpus-Level Micro-Average) ===
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
eng                       1.27       0.213
hin                       7.79       1.529
kan                      21.70       2.655
tam                      24.46       2.718

hin is 6.12x the fertility of eng (worse tokenization)
kan is 17.03x the fertility of eng (worse tokenization)
tam is 19.20x the fertility of eng (worse tokenization)
```

Direction: Sentence-level macro-averaging (`sum(per_line_fertility) / n`) produces slightly higher fertility numbers across all languages than corpus-level micro-averaging (`total_tokens / total_words`) because short sentences with higher per-word ratios receive equal weight to long sentences.
Magnitude:
- English fertility shift: 1.28 $\rightarrow$ 1.27 (-0.01 tok/word)
- Hindi fertility shift: 7.82 $\rightarrow$ 7.79 (-0.03 tok/word)
- Kannada fertility shift: 22.15 $\rightarrow$ 21.70 (-0.45 tok/word, -2.03%)
- Tamil fertility shift: 24.73 $\rightarrow$ 24.46 (-0.27 tok/word, -1.09%)
- Hindi vs English ratio shift: 6.10x $\rightarrow$ 6.12x (+0.02x)
- Kannada vs English ratio shift: 17.27x $\rightarrow$ 17.03x (-0.24x)
- Tamil vs English ratio shift: 19.28x $\rightarrow$ 19.20x (-0.08x)

### Interpretation

Sentence-level macro-averaging weights every sentence equally regardless of sentence length, slightly elevating absolute fertility figures compared to corpus-wide totals.

However, because macro-averaging elevates fertility across all languages in similar proportions, the resulting cross-lingual comparative ratios remain nearly identical (Hindi/English ratio changes from 6.10x to 6.12x; Kannada from 17.27x to 17.03x; Tamil from 19.28x to 19.20x).

### Revision

**Classification:** Methodological choice under investigation

Sentence-level macro-averaging (`sum(per_line_fertility) / n`) is mathematically distinct from corpus-level micro-averaging (`total_tokens / total_words`). While the numerical effect on relative cross-language ratios in FLORES-200 is small (<1.5%), whether this matches the intended metric definition depends on how fertility is defined and interpreted in the intern's report (`REPORT_v0.md`).

---

## H7 – Conceptual Metric Audit

### Observation

`starter_kit/fertility.py` reports `fertility (tok/word)` and `tok/char`. In `starter_kit/REPORT_v0.md`, the intern uses these metrics to conclude:
1. "Serving Hindi will cost us roughly 6x more per request than English."
2. "Root cause: Hindi simply has more Unicode characters per word, so any tokenizer will struggle. This is a property of the script, not the tokenizer."

### Hypothesis

This experiment addresses two separate conceptual questions:

1. **Question 1 (Serving Cost Metric):** Does tokens-per-word accurately represent cross-language serving cost per request on parallel text, or does the conclusions about serving cost depend on the choice of evaluation metric (tokens per word vs tokens per sentence)?
2. **Question 2 (Root Cause):** Is the high Indic token overhead observed with GPT-2 an inherent property of Indic scripts, or does it depend on the tokenizer vocabulary?

### Planned Experiment

1. Create `partA/scripts/experiments/test_H7_conceptual_metric.py`.
2. Evaluate all 997 parallel aligned sentences across English, Hindi, Kannada, and Tamil in FLORES-200 under two tokenizers:
   - `gpt2` (English-centric BPE tokenizer)
   - `hf:xlm-roberta-base` (Multilingual BPE tokenizer)
3. Measure for each language and tokenizer:
   - Total words, total characters, total tokens
   - Tokens per parallel sentence (`total_tokens / 997`) to measure per-request token volume
   - Tokens per word (`fertility`) and tokens per character (`tok/char`)
4. Compare how metrics and cross-language overhead change across tokenizers.

### Result

**Command executed:**
`.venv\Scripts\python partA/scripts/experiments/test_H7_conceptual_metric.py`

**Output:**
```
=== TOKENIZER: gpt2 ===
Lang    Sentences   Words       Tokens      Tok/Sent       Tok/Word (Fert)   Tok/Char    Sent Ratio vs Eng   
---------------------------------------------------------------------------------------------------------
eng     997         20954       26696       26.78          1.27              0.213       1.00x (base)        
hin     997         24607       191842      192.42         7.80              1.529       7.19x               
kan     997         15430       349802      350.85         22.67             2.655       13.10x              
tam     997         16134       397189      398.38         24.62             2.718       14.88x              

=== TOKENIZER: hf:xlm-roberta-base ===
Lang    Sentences   Words       Tokens      Tok/Sent       Tok/Word (Fert)   Tok/Char    Sent Ratio vs Eng   
---------------------------------------------------------------------------------------------------------
eng     997         20954       29495       29.58          1.41              0.236       1.00x (base)        
hin     997         24607       36637       36.75          1.49              0.292       1.24x               
kan     997         15430       39617       39.74          2.57              0.301       1.34x               
tam     997         16134       39113       39.23          2.42              0.268       1.33x               
```

Direction: Under `xlm-roberta-base`, the measured token overhead for Indic languages decreases significantly compared to `gpt2`. Total Hindi tokens drop from 191,842 to 36,637 (80.9% reduction), Kannada from 349,802 to 39,617 (88.7% reduction), and Tamil from 397,189 to 39,113 (90.1% reduction).
Magnitude:
- Hindi per-sentence token ratio vs English: 7.19x (`gpt2`) $\rightarrow$ 1.24x (`xlm-roberta-base`).
- Kannada per-sentence token ratio vs English: 13.10x (`gpt2`) $\rightarrow$ 1.34x (`xlm-roberta-base`).
- Tamil per-sentence token ratio vs English: 14.88x (`gpt2`) $\rightarrow$ 1.33x (`xlm-roberta-base`).

### Interpretation

The experiment shows that the measured token overhead depends strongly on the tokenizer being evaluated. Replacing GPT-2 with the multilingual tokenizer `xlm-roberta-base` reduces Indic token counts by approximately 80–90% while evaluating the exact same parallel corpus. This indicates that the observed token overhead is not determined solely by the writing system.

Regarding serving cost, the measurements show that:
- tokens per word changes substantially across tokenizers (e.g., Hindi fertility drops from 7.80 to 1.49),
- tokens per sentence (parallel requests) changes much less under a multilingual tokenizer (Hindi is 1.24x English per sentence),
- therefore, conclusions about serving cost depend on both the tokenizer selected and the evaluation metric used.

### Revision

**Classification:** Conceptual problem

The implementation correctly computes the chosen metric (tokens per word), but the report over-interprets this metric when drawing conclusions about serving cost and script properties.

The experiment demonstrates that changing only the tokenizer dramatically changes the measured overhead while evaluating the same parallel corpus. Therefore, attributing the observed overhead solely to the writing system is not supported by the experimental evidence.




A3 — Corrected Analysis
Observation

The original report measured tokenizer fertility using a single tokenizer (GPT-2) and normalized token counts by whitespace words. It was unclear whether the reported cross-language overhead was a property of the languages themselves or a consequence of the tokenizer and normalization strategy.

Hypothesis 1

The measured cross-language token overhead depends on the tokenizer used for evaluation.

Planned Experiment

Evaluate the same FLORES-200 parallel corpus using two tokenizers:

GPT-2 (English-centric tokenizer)
XLM-R (xlm-roberta-base, multilingual tokenizer)

Measure:

Tokens per whitespace word
Tokens per parallel sentence
Result

GPT-2 produced substantially higher token counts for Hindi, Kannada, and Tamil than XLM-R, while English token counts changed only modestly.

The relative per-sentence overhead compared to English decreased from:

Hindi: 7.18× → 1.24×
Kannada: 13.10× → 1.34×
Tamil: 14.88× → 1.33×
Interpretation

The measured token overhead depends strongly on the tokenizer used for evaluation. Conclusions about multilingual serving cost should therefore be based on the tokenizer deployed in production rather than a single tokenizer evaluated in isolation.

Revision

The corrected analysis compares both GPT-2 and XLM-R instead of relying on a single tokenizer.

Observation

Token counts can be normalized using different denominators. The original analysis used whitespace words, but routing decisions are made per user request rather than per word.

Hypothesis 2

The choice of denominator changes the interpretation of cross-language token overhead.

Planned Experiment

Compare two normalization strategies:

Tokens per whitespace word
Tokens per parallel sentence

using the same measured token counts.

Result

Tokens per whitespace word produced much larger cross-language ratios because the number of whitespace-delimited words differs across parallel translations.

Tokens per parallel sentence compared token volume for semantically equivalent requests while holding the request constant across languages.

Interpretation

The denominator determines what quantity is held constant during comparison.

Tokens per word measures tokenizer fragmentation relative to whitespace-delimited words.
Tokens per sentence measures the token volume required to process an equivalent request.
Revision

For routing and serving-cost analysis, tokens per parallel sentence was selected as the primary operational metric because it aligns with the unit of inference processed by the serving system.

---

# A4 – Executive Recommendation Memo

## Observation

The corrected analysis showed that both tokenizer choice and the normalization denominator substantially affect estimated multilingual serving costs. GPT-2 suggested very large overheads for Indic languages, while XLM-R produced much smaller per-request differences.

## Hypothesis

An executive recommendation should focus on the operational metric that best reflects serving cost rather than implementation details or audit findings.

## Planned Experiment

Review the corrected analysis and identify:
- the corrected headline numbers,
- the routing recommendation,
- the primary limitation of the study,
- the single production metric that would validate or falsify the analysis.

## Result

The recommendation memo advises using **average tokens per request** as the primary routing and capacity-planning metric. The corrected analysis indicates only modest (24–34%) per-request token overhead under a multilingual tokenizer. The largest caveat is that the analysis uses offline corpus measurements rather than production workloads.

## Interpretation

Executive decisions should be based on request-level token measurements obtained with the production tokenizer. Production telemetry should monitor average tokens per request by language to detect deviations from the assumptions used in this analysis.

## Revision

The memo was revised to be concise, remove unnecessary implementation details, and focus on the four items required by the assignment: corrected headline numbers, routing recommendation, biggest caveat, and one production monitoring metric.

---

# B1 – Capacity Reconciliation

## Objective

Determine from `model_spec.md` the exact KV-cache bytes required per token and calculate the maximum number of concurrent 4096-token sequences an NVIDIA L4 GPU can hold. Reconcile this theoretical capacity limit with the empirical load test data in `bench_log.csv`.

## Observation

Inspecting `model_spec.md` revealed a Grouped-Query Attention (GQA) architecture with 28 layers, 8 KV heads, and a head dimension of 128 in FP16 precision. 

Reviewing `bench_log.csv` showed that for long-context runs (`prompt_len = 3584`, `gen_len = 512`), `kv_cache_util` scaled linearly up to batch size 24 (utilization = 0.93, 0 preemptions). However, at batch size 32, utilization hit 0.97 and 7 sequences were preempted.

## Hypothesis

The theoretical KV-cache capacity limit for 4096-token sequences can be computed from first principles by subtracting the model weight footprint and runtime overhead from the GPU memory budget allocated to the serving engine. This theoretical limit will correspond directly to the batch size threshold where preemption begins in the benchmark log.

## Investigation

1. **KV Bytes per Token:** Derived from first principles ($2 \times L \times N_{\text{kv\_heads}} \times d_{\text{head}} \times b_{\text{kv}}$), multiplying across 28 layers, 8 GQA KV heads, head dimension 128, FP16 precision (2 bytes), and factoring in both Keys and Values ($2\times$). Query heads ($N_Q=24$) were excluded as Query vectors are transient.
2. **Sequence Footprint:** Calculated the exact memory occupied by a 4096-token sequence ($4096 \times 114,688 \text{ bytes} = 448 \text{ MiB}$).
3. **Net Available Memory:** Calculated available VRAM by taking allocated engine memory ($24 \text{ GiB} \times 0.92 = 22.08 \text{ GiB}$) and subtracting model weight memory ($4.2\text{B} \times 2\text{ bytes} = 8.40 \text{ GB}$) and non-KV overhead ($1.60 \text{ GB}$). Divided net available memory by per-sequence memory footprint to find maximum concurrent capacity.

## Validation

The theoretical capacity estimate (~25 to 29 sequences) matched the benchmark log. At `batch_size = 24`, the workload executed without preemption (`preempted_seqs = 0`). At `batch_size = 32`, memory demand exceeded available capacity, causing `kv_cache_util` to hit saturation (0.97) and triggering 7 preempted sequences.

## Revision

Initially, model weight subtraction from allocated engine memory was treated as an implicit fact. During review, this was explicitly refined as an **engineering assumption**: assuming that the engine's allocated memory pool (`gpu_memory_utilization = 0.92`) encompasses both model weights and the KV cache. Additionally, dual unit representations (decimal GB vs binary GiB) were standardized onto binary units (GiB/MiB) to eliminate ambiguity.

## Key Takeaway

Static GPU memory budgeting derived from Transformer architectural dimensions accurately predicts physical serving capacity and pinpoints the exact concurrency boundary where memory saturation and sequence preemption occur.

---

# B2 – Throughput Anomaly & Scaling Analysis

## Objective

Audit Section 2 of `REPORT_v0.md` ("Serving throughput"). Identify the throughput anomaly in the long-context sweep (`prompt_len = 3584`), explain its physical mechanism using specific rows and columns of `bench_log.csv`, and propose a concrete configuration change with a predicted quantitative effect.

## Observation

Inspecting `bench_log.csv` showed that while throughput increased monotonically with batch size for short prompts, long prompts exhibited a clear throughput drop beyond batch 24: `reported_tok_s` peaked at 1607.4 tok/s at batch 24, but dropped to 1384.0 tok/s at batch 32 and 1298.5 tok/s at batch 48.

## Hypothesis

The naive assumption that throughput scales linearly with batch size up to batch 48 is invalid for long prompts because exceeding the GPU's physical KV-cache capacity forces sequence preemption, causing preemption thrashing that inflates execution time and degrades system throughput.

## Investigation

1. **Metric Inspection:** Analyzed `reported_tok_s`, `wall_clock_s`, `kv_cache_util`, and `preempted_seqs` across rows 9–14 of `bench_log.csv`.
2. **Mechanism Identification:** Traced how `kv_cache_util` hits saturation (0.97) at batch 32, forcing 7 preemptions at batch 32 and 23 preemptions at batch 48. Preempted sequences are evicted and must have their 3584 prompt tokens recomputed when rescheduled. Recomputing prefill tokens consumes GPU compute cycles without generating new output tokens, inflating wall-clock time from 61.16s (batch 24) to 151.41s (batch 48).
3. **Remediation Design:** Formulated a concrete engine configuration change to cap concurrent execution at the peak capacity point.

## Validation

The empirical evidence directly supported the preemption thrashing mechanism. Peak throughput (1607.4 tok/s) occurs at batch 24 where `preempted_seqs = 0`. At batch 48, severe preemption (23 sequences) degrades throughput by 19.2% relative to peak and doubles median TTFT (500.5 ms $\rightarrow$ 955.4 ms).

## Revision

An initial explanation considered whether the throughput drop was caused by memory bandwidth saturation during decode. However, inspecting `preempted_seqs` confirmed that the dominant cause of the severe throughput drop at batch 32 and 48 was preemption thrashing (prompt recomputation overhead), not decode memory bandwidth alone.

## Key Takeaway

Configuring engine admission control (`max_num_seqs = 24`) caps active sequence concurrency at physical memory limits, completely eliminating preemption thrashing, increasing system throughput by +23.8% over unconstrained batching, and reducing end-to-end latency by 34.3%.

---

# B3 – Goodput Reconciliation & Audit

## Objective

Audit `REPORT_v0.md` to identify the specific metric misinterpretation in `bench_log.csv`, derive true generation throughput ("goodput") for the batch-24 long-prompt run using two independent calculation methods, prove their mathematical equivalence, and establish what `REPORT_v0.md` should have concluded.

## Observation

`REPORT_v0.md` claimed long prompts had superior throughput (1311.4 vs 883.2 tok/s at batch 16) and recommended scaling linearly to batch 48 (~3200 tok/s). However, examining `bench_log.csv` showed that long prompt runs spend 87.5% of their total sequence length in the prompt phase (`prompt_len = 3584`, `gen_len = 512`), while short prompt runs spend only 66.7% (`prompt_len = 512`, `gen_len = 256`).

## Hypothesis

The intern misinterpreted `reported_tok_s` (which counts both prompt and output tokens) as generation throughput. Because prompt tokens are processed rapidly during prefill, counting prefill tokens artificially inflates reported throughput for long prompts. Calculating true goodput ($\text{generated tokens} / t_{\text{wall}}$) will reveal that long prompts are actually slower at generating output tokens than short prompts.

## Investigation

1. **Method 1 (Direct Output Calculation):** Calculated goodput directly as total generated output tokens divided by wall-clock time ($24 \times 512 / 61.16\text{ s} = 200.92\text{ gen tok/s}$).
2. **Method 2 (De-inflating `reported_tok_s`):** Multiplied `reported_tok_s` ($1607.4$) by the output token fraction ($512 / 4096 = 0.125$) to obtain $200.92\text{ gen tok/s}$.
3. **Equivalence Proof:** Demonstrated algebraically that Method 2 reduces to Method 1 by canceling out the total sequence length term ($L_{\text{prompt}} + L_{\text{gen}}$).

## Validation

Comparing goodput at batch 16 confirmed the hypothesis: short prompts achieve $294.46\text{ gen tok/s}$, while long prompts achieve only $163.94\text{ gen tok/s}$ ($44.3\%$ slower). Long prompts spend 87.5% of their tokens in the compute-bound prefill phase (inflating `reported_tok_s`), but suffer from memory-bandwidth bottlenecks during decode. Furthermore, at batch 48, goodput drops to $162.31\text{ gen tok/s}$ (-19.2% from peak) due to 23 preempted sequences thrashing memory.

## Revision

Initially, the difference between total throughput and goodput was treated as a minor reporting detail. The investigation proved it is a fundamental metric misinterpretation that completely inverted the intern's conclusions regarding prompt length efficiency and throughput scaling.

## Key Takeaway

Evaluations of LLM serving capacity must use generation throughput (goodput) rather than total token throughput. Counting prefill tokens creates a false illusion of high throughput on long prompts and masks severe generation latency penalties.

---

# B4 – Serving Stack Validation Metric

## Objective

Identify the single metric or counter from the serving engine stack that directly validates the B2 preemption thrashing mechanism, justify why it is superior to alternative metrics, and specify its expected values under capacity saturation.

## Observation

Analyzing `bench_log.csv` showed that several metrics change when throughput drops beyond batch 24: `kv_cache_util` plateaus at 0.97, `itl_ms_p50` increases from 96.07 ms to 101.79 ms, `wall_clock_s` inflates from 61.16 s to 151.41 s, and `preempted_seqs` spikes from 0 to 7 (batch 32) and 23 (batch 48).

## Hypothesis

The cumulative sequence preemption counter (`vllm:num_preemptions_total` / `preempted_seqs`) is the single definitive metric that proves the B2 mechanism because it directly counts scheduler eviction events caused by KV-cache exhaustion, whereas latency or memory utilization metrics can be ambiguous.

## Investigation

Evaluated three candidate metrics:
1. `kv_cache_util`: Rejected as primary proof because high utilization (97%) merely indicates efficient pool allocation, not necessarily thrashing or failure.
2. `itl_ms_p50` / `e2e_ms_p95`: Rejected because latency inflation can stem from general memory bandwidth saturation or batching overhead rather than eviction.
3. `vllm:num_preemptions_total` (`preempted_seqs`): Selected as the primary metric because it uniquely isolates engine eviction events.

## Validation

The benchmark log validates this selection: `preempted_seqs` remains strictly 0 for batch sizes 4 to 24 (where memory fits), and exhibits a sharp step-function jump to 7 (batch 32) and 23 (batch 48) exactly where throughput drops by 19.2%.

## Revision

Initially considered recommending a composite metric combining `kv_cache_util` and ITL. Refined the choice to a single counter (`vllm:num_preemptions_total`) to meet the prompt's requirement for a single unambiguous engine counter.

## Key Takeaway

Engine-level preemption counters provide definitive, unambiguous proof of KV-cache memory over-commitment, distinguishing true memory thrashing from general compute or bandwidth slowdowns.

---

# Part C – Indic Persona & Dialect Adaptation

## Objective

Evaluate three technical strategies—(a) SFT fine-tuning on synthetic casual response pairs, (b) deploying a small $\le$1B inference-time rewriter model, and (c) prompt engineering only—to adapt the assistant's persona to be casual and conversational across 6 Indic languages (Hindi, Kannada, Tamil, Telugu, Bengali, Marathi) under severe constraints: 1× A100 GPU for 2 weeks, zero external API budget, launch review in 3 weeks, and 1 native reviewer (Hindi + Kannada only, 10 hrs/week).

## Observation

Analyzing the operational constraints revealed a critical structural bottleneck: 4 out of 6 target languages (Tamil, Telugu, Bengali, Marathi) have **zero native reviewer coverage**. Furthermore, zero API budget meant synthetic data generation or LLM-as-a-judge evaluation could not rely on proprietary models like GPT-4, forcing all generation onto local open-source models on the single A100 GPU.

## Hypothesis

Weight-modifying approaches (SFT or Rewriter models) present unacceptable risks of unverified generation errors in the 4 unmonitored languages and introduce serving penalties. Prompt engineering (system prompt instructions + few-shot exemplars) will achieve the required persona shift with zero GPU training time, minimal latency overhead, zero risk of catastrophic forgetting, and complete alignment with reviewer availability.

## Investigation

1. **Option (a) SFT Evaluation:** Generating synthetic formal $\rightarrow$ casual pairs using local open-source models risks grammatical errors in low-resource Indic scripts. Fine-tuning the 4.2B base model risks catastrophic forgetting on core reasoning tasks and requires extensive regression testing. With no reviewers for 4 languages, unverified model outputs cannot be deployed safely.
2. **Option (b) Rewriter Evaluation:** A sub-1B rewriter model requires two-pass inference, doubling time-to-first-token ($TTFT$) and consuming additional KV-cache VRAM. Small models frequently suffer from semantic drift (dropping facts or altering entities), which cannot be validated without native reviewers.
3. **Option (c) Prompt Engineering Evaluation:** Adding 3 few-shot exemplars ($\approx 305\text{ prompt tokens}$) adds only $\approx 25\text{ ms}$ prefill overhead and $33.4\text{ MiB}$ KV VRAM per sequence. Reviewer capacity (30 hours) is fully concentrated on curating 150 gold-standard exemplars and conducting 600 evaluations for Hindi and Kannada.

## Validation

Back-of-the-envelope calculations confirmed that prompt engineering preserves single-pass serving capacity (~25–29 concurrent sequences) while allowing daily iteration. Reviewer throughput (15 exemplars/hr, 30 ratings/hr) perfectly matches the 30-hour budget.

## Revision

Initially considered whether a hybrid zero-shot rewriter might work. Abandoned it after verifying that two-pass inference violates latency SLAs and degrades max sequence throughput. Selected Option (c) Prompt Engineering as the sole defensible approach.

## Key Takeaway

Under severe reviewer and timeline constraints, prompt engineering with concentrated human-in-the-loop exemplar curation provides a safer, faster, and zero-cost adaptation path than unverified weight fine-tuning.





















