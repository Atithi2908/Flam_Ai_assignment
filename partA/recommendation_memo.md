## Executive Summary

The preliminary report suggested substantially higher serving costs for Indic-language traffic because it relied on a single English-centric tokenizer and normalized token counts per whitespace word. Our corrected analysis shows that both tokenizer choice and normalization strategy have a major impact on the estimated cross-language token overhead. When evaluated with a multilingual tokenizer, the additional token volume required for equivalent Indic-language requests is much smaller than originally reported. Accordingly, capacity planning, cost estimation, and traffic-routing decisions should be based on **tokens per request**, measured using the tokenizer deployed in production, rather than conclusions drawn from a single tokenizer evaluation.

---

## Corrected Headline Numbers

Under a production multilingual tokenizer (XLM-R), the per-request token volume for equivalent parallel requests across evaluated languages is:

* **English:** 29.58 tokens / request (1.00x baseline)
* **Hindi:** 36.75 tokens / request (1.24x English volume; **+24% overhead**)
* **Kannada:** 39.74 tokens / request (1.34x English volume; **+34% overhead**)
* **Tamil:** 39.23 tokens / request (1.33x English volume; **+33% overhead**)

---

## Routing Recommendation

### 1. Core Engineering Recommendation

Standardize all multilingual traffic routing, capacity budgeting, and serving-cost models on **Tokens per Request** (`tokens / request`). 

Do not apply static routing penalties or mandate separate model infrastructure based on token-per-word metrics or single-tokenizer benchmarks. When served via modern multilingual tokenizers, Indic language traffic incurs a modest **24% to 34%** token volume overhead relative to English—not a 600% to 2000% multiplier.

---

### 2. Required Production Measurements Before Finalizing Routing Architecture

Before establishing production traffic routing rules, system capacity budgets, or specialized model routing tiers, engineering teams should measure the following metrics in the target serving environment:

1. **Target Model Tokenizer Benchmarking:**
   Measure token sequence length distributions using the exact tokenizer deployed in production (e.g., XLM-R, LLaMA-3, Gemma) rather than proxy tokenizers.

2. **Representative Production Payload Sampling:**
   Evaluate token volume across representative production prompt samples (customer queries, system prompts, conversational inputs) rather than relying exclusively on parallel news or web corpora.

3. **Request Sequence Length Ratios:**
   Establish the 50th, 90th, and 99th percentile sequence length ratios between target language requests and English requests to determine true context window utilization and batch density limits.

4. **Hardware-Level Resource & Cost Profiling:**
   Profile prefill time, decode latency, KV-cache memory footprint under PagedAttention, and dollar cost per 1M requests on the target hardware (e.g., L4 / A100 GPUs) to confirm that physical serving costs scale proportionally with token volume.

---

## Biggest Caveat

The single most critical limitation of this analysis is that it measures offline token sequence lengths rather than end-to-end inference hardware performance. Token sequence volume is a proxy for serving cost, but actual production overhead—including prefill latency, generation decode throughput, KV-cache memory bandwidth, and dollar-per-query cost under dynamic batching—depends on the specific LLM model architecture and GPU hardware deployed. Production deployment and routing decisions must validate token sequence ratios against hardware benchmarks run on real prompt distributions before allocating production infrastructure capacity.

---

## Production Metric to Monitor

Engineering teams should monitor **Average Token Volume per Request (`tokens / request`)** grouped by language in production telemetry. This metric directly reflects operational serving costs because API billing, GPU memory allocation, and prefill/generation compute are strictly proportional to the total token count processed per request payload. Monitoring `tokens / request` is far superior to monitoring tokens per word because it holds the user request constant, eliminating word-count variability across languages and directly providing the sequence length data required for context window budgeting, load balancing, and auto-scaling rules.