# Corrected Cross-Language Comparison

| Language | GPT-2 tokens/word | GPT-2 tokens/sentence | XLM-R tokens/word | XLM-R tokens/sentence |
|---|---|---|---|---|
| English | 1.27 | 26.78 | 1.41 | 29.58 |
| Hindi | 7.80 | 192.42 | 1.49 | 36.75 |
| Kannada | 22.67 | 350.85 | 2.57 | 39.74 |
| Tamil | 24.62 | 398.38 | 2.42 | 39.23 |

## Denominator Analysis

### 1. Tokens per Whitespace Word

* **What quantity remains constant:** The individual space-delimited string token (`" "`) within a specific file.
* **What question the metric answers:** How many subword tokens a tokenizer produces per space-delimited word in a given text file.
* **What the metric is useful for:** Evaluating local subword tokenization fragmentation per space-delimited string unit within a single language.
* **Limitations when comparing languages:** Parallel translations across languages contain different numbers of whitespace-delimited words. In the FLORES-200 parallel evaluation corpus, the 997 aligned sentences contain 20,954 words in English, 24,607 in Hindi, 15,430 in Kannada, and 16,134 in Tamil. Because the number of whitespace words differs across parallel texts, comparing tokens per word evaluates metrics over unequal denominators across languages.

---

### 2. Tokens per Parallel Sentence

* **What quantity remains constant:** The parallel sentence unit across translated texts (fixed at 997 aligned sentences per language).
* **What question the metric answers:** How many total subword tokens are generated to process a semantically equivalent sentence across different languages.
* **What the metric is useful for:** Estimating per-request token volume and context length requirement when serving equivalent parallel requests.
* **Limitations when comparing languages:** It requires aligned parallel corpora (or equivalent semantic sentence pairs) and does not reflect local subword fragmentation rates per whitespace word.

---

### Conclusion: Impact of Denominator Choice on Serving Cost Estimation

The choice of denominator changes the interpretation of cross-language token overhead.

When using **tokens per whitespace word** as the denominator, cross-language comparisons yield much larger ratios (such as 22.67 tok/word for Kannada vs 1.27 for English under GPT-2) because the word-count denominator itself differs across parallel languages (15,430 words in Kannada vs 20,954 in English).

Conversely, **tokens per parallel sentence** holds the sentence request constant across languages. When evaluated under a multilingual tokenizer (XLM-R), total tokens per sentence for Hindi (36.75), Kannada (39.74), and Tamil (39.23) are 1.24x to 1.34x the token volume of English (29.58). Using tokens per sentence aligns more closely with estimating token volume for equivalent requests because it keeps the semantic request constant across languages.


