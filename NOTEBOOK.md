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

If `tokens / words` is used to compare serving cost per request across languages, it conceptually assumes that space-delimited words in different languages carry equal semantic payload.

Because agglutinative/inflected languages (like Kannada, Tamil, Hindi) combine case markers, prepositions, and inflections into single space-delimited words (resulting in fewer words per sentence than English), `tokens / words` distorts semantic efficiency.

Furthermore, if high token count in `gpt2` is an artifact of an English-centric vocabulary rather than an inherent "property of the script", evaluating a multilingual tokenizer (such as `xlm-roberta-base`) on identical parallel text will demonstrate that tokenizer vocabulary coverage—not script property—determines token overhead.

### Planned Experiment

1. Create `partA/scripts/experiments/test_H7_conceptual_metric.py`.
2. Evaluate all 997 parallel aligned sentences across English, Hindi, Kannada, and Tamil in FLORES-200 under two tokenizers:
   - `gpt2` (English-centric BPE tokenizer)
   - `hf:xlm-roberta-base` (Multilingual BPE tokenizer)
3. Measure for each language and tokenizer:
   - Total words, total characters, total tokens
   - Tokens per parallel sentence (`total_tokens / 997`) to measure true per-request semantic cost multiplier
   - Tokens per word (`fertility`) and tokens per character (`tok/char`)
4. Compare whether `tokens / words` accurately predicts semantic serving cost, and test if high Indic tokenization overhead persists across a multilingual tokenizer.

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

Direction: Under an Indic-supported multilingual tokenizer (`xlm-roberta-base`), the per-request token ratio of Hindi vs English drops from **7.19x** down to **1.24x**, Kannada drops from **13.10x** down to **1.34x**, and Tamil drops from **14.88x** down to **1.33x**.
Magnitude:
- Hindi total tokens: 191,842 (`gpt2`) $\rightarrow$ 36,637 (`xlm-roberta-base`) (**80.9% reduction in tokens**).
- Kannada total tokens: 349,802 (`gpt2`) $\rightarrow$ 39,617 (`xlm-roberta-base`) (**88.7% reduction in tokens**).
- Tamil total tokens: 397,189 (`gpt2`) $\rightarrow$ 39,113 (`xlm-roberta-base`) (**90.1% reduction in tokens**).
- Per-sentence serving cost overhead vs English: Hindi is **1.24x** (not 6x or 7x), Kannada is **1.34x**, Tamil is **1.33x**.

### Interpretation

The experiment disproves both core claims made in `REPORT_v0.md`:

1. **Root Cause Analysis (Script Property vs Tokenizer Vocabulary):** The intern claimed high Indic token overhead is a "property of the script, not the tokenizer". Evaluating `xlm-roberta-base` on identical parallel text reduces Indic token counts by 80–90%, proving that high token counts in `gpt2` are caused by vocabulary omission (byte-fallback encoding in an English-centric model), NOT an inherent property of Indic scripts.
2. **Serving Cost Equivalence (tok/word vs per-request payload):** Equating `tokens / words` (fertility) with "serving cost per request" is conceptually flawed. `tok/word` measures subword splits per space-delimited token. Because Indic languages are morphologically rich and agglutinative, 1 word in Kannada/Tamil expresses content that requires multiple words in English. Measuring tokens per parallel sentence shows that serving Hindi costs **1.24x** more per request than English under a multilingual model, not 6x.

### Revision

**Classification:** Conceptual problem

The implementation of `tokens / words` is executed correctly in code, but using `tok/word` as a proxy for cross-lingual serving cost is conceptually wrong. `tok/word` ignores morphological differences between languages and mistakes tokenizer vocabulary deficit for an inherent script property.
















