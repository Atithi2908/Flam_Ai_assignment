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

---

## Effect of Tokenizer Choice


### 1. Changes in Measured Token Counts

The choice of tokenizer produces dramatic changes in measured token counts for Indic languages while keeping English token counts relatively stable:

* **English:** Per-sentence token count remains virtually unchanged (26.78 tok/sent under GPT-2 vs 29.58 tok/sent under XLM-R).
* **Hindi:** Per-sentence token count drops from 192.42 tok/sent under GPT-2 to 36.75 tok/sent under XLM-R (80.9% reduction).
* **Kannada:** Per-sentence token count drops from 350.85 tok/sent under GPT-2 to 39.74 tok/sent under XLM-R (88.7% reduction).
* **Tamil:** Per-sentence token count drops from 398.38 tok/sent under GPT-2 to 39.23 tok/sent under XLM-R (90.1% reduction).

---

### 2. What Remains Consistent

* **English Baseline Stability:** English tokenization metrics remain consistent across both tokenizers, showing minimal variation in both tokens per word (1.27 vs 1.41) and tokens per sentence (26.78 vs 29.58).
* **Relative Ordering:** Across both tokenizers, English consistently exhibits the lowest token count per sentence and per word among the four evaluated languages.
* **Indic Convergence under XLM-R:** Under XLM-R, per-sentence token counts for all three Indic languages converge to a narrow range between 36.75 and 39.74 tok/sent.

---

### 3. What Changes Significantly

The relative token overhead of Indic languages compared to English changes by orders of magnitude depending on the tokenizer evaluated:

* **Hindi vs. English:** The per-sentence token ratio relative to English decreases from **7.18x** under GPT-2 to **1.24x** under XLM-R.
* **Kannada vs. English:** The per-sentence token ratio relative to English decreases from **13.10x** under GPT-2 to **1.34x** under XLM-R.
* **Tamil vs. English:** The per-sentence token ratio relative to English decreases from **14.88x** under GPT-2 to **1.33x** under XLM-R.
* **Tokens per Word:** Tokens per word drop precipitously for Hindi (7.80 to 1.49), Kannada (22.67 to 2.57), and Tamil (24.62 to 2.42).

---

## Selecting the Routing Metric

### Recommended Metric: Tokens per Request (Tokens per Sentence)

To drive traffic routing, capacity planning, and serving-cost infrastructure decisions, we recommend **Tokens per Parallel Request / Sentence** (`tokens / sentence`) as the single primary operational metric.

---

### Production & Engineering Justification

1. **Direct Alignment with Inference & API Billing Costs:**
   LLM serving infrastructure costs—including API pricing, GPU prefill computation, KV-cache memory allocation, and decode latency—are strictly determined by total token sequence length per request payload. System throughput and hardware utilization scale directly with total tokens per request, making `tokens / sentence` a direct reflection of production resource consumption.

2. **Semantic Payload Consistency Across Languages:**
   A user request represents a complete semantic task or query. Measuring tokens per parallel sentence holds the semantic payload constant across languages. This provides a unified operational baseline for comparing how much compute capacity a request consumes regardless of the target language.

3. **Context Window & Memory Budgeting:**
   GPU memory allocation for context windows, batch size limits, and KV cache sizing are defined in terms of max token sequence length. `tokens / sentence` directly informs context length limits and batch density planning, whereas per-word metrics cannot be translated into memory bounds without knowing word counts.

---

### Why Tokens per Sentence is Superior to Tokens per Word

* **Eliminates Denominator Noise Across Languages:** `tokens / word` divides token volume by space-delimited string counts, which vary substantially across parallel translations (20,954 English words vs 15,430 Kannada words in FLORES-200). `tokens / word` introduces artificial variance into capacity models because the word denominator itself shrinks or expands across languages.
* **Prevents Misleading Infrastructure Capital Allocation:** Relying on `tokens / word` distorts capacity projections. For instance, under GPT-2, `tokens / word` suggests a 17.27x cost multiplier for Kannada (22.15 vs 1.28), whereas the actual per-request token volume multiplier is 13.10x under GPT-2 and drops to **1.34x** under an Indic-supported model like XLM-R.
* **Operational Simplicity:** Load balancers, API gateways, and serving frameworks track token throughput and request sequence lengths natively. `tokens / sentence` integrates directly into standard observability and auto-scaling telemetry without requiring text tokenization/word-counting middleware at the gateway layer.




