# Corrected Cross-Language Comparison

| Language | GPT-2 tokens/word | GPT-2 tokens/sentence | XLM-R tokens/word | XLM-R tokens/sentence |
|---|---|---|---|---|
| English | 1.27 | 26.78 | 1.41 | 29.58 |
| Hindi | 7.80 | 192.42 | 1.49 | 36.75 |
| Kannada | 22.67 | 350.85 | 2.57 | 39.74 |
| Tamil | 24.62 | 398.38 | 2.42 | 39.23 |

## Denominator Analysis

### 1. Tokens per Whitespace Word

* **What quantity remains constant:** The individual space-delimited string token (`" "`) within a specific corpus file.
* **What question the metric answers:** How heavily a tokenizer fragments a single space-delimited word in a given language.
* **What the metric is useful for:** Measuring local subword tokenization fragmentation per lexical unit within a single language.
* **Limitations when comparing languages:** Words across different languages do not carry uniform information density. In the FLORES-200 evaluation corpus, the 997 parallel sentences contain 20,954 words in English but only 15,430 words in Kannada and 16,134 words in Tamil. Comparing tokens per word across languages compares unequal lexical units, which distorts cross-lingual comparisons.

---

### 2. Tokens per Parallel Sentence

* **What quantity remains constant:** The underlying semantic message payload across parallel translated text (fixed at 997 aligned sentences per language).
* **What question the metric answers:** How many subword tokens are generated to process a complete, semantically equivalent user request or prompt.
* **What the metric is useful for:** Directly estimating per-request LLM serving cost, context window utilization, and total token payload volume across parallel multilingual requests.
* **Limitations when comparing languages:** It requires aligned parallel corpora (or equivalent semantic prompt pairs) and does not reflect local subword fragmentation rates on unaligned single-language text.

---

### Conclusion: Impact of Denominator Choice on Serving Cost Estimation

The choice of denominator is critical when estimating serving infrastructure costs. 

Evaluating serving cost using **tokens per whitespace word** scales subword fragmentation by a variable word-count denominator. Under GPT-2, this yields a misleading 17.85x ratio for Kannada (22.67 tok/word vs 1.27 tok/word in English).

Conversely, evaluating serving cost using **tokens per parallel sentence** measures actual token volume per request. When evaluated under a multilingual tokenizer (XLM-R), total tokens per sentence for Hindi (36.75), Kannada (39.74), and Tamil (39.23) are only **1.24x to 1.34x** higher than English (29.58). Selecting the sentence-level semantic payload as the denominator prevents severe overestimation of multilingual serving infrastructure costs.

