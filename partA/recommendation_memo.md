# Multilingual Routing & Serving Cost Recommendation Memo

## Executive Summary

The preliminary report significantly overestimated Indic serving costs by evaluating an English-centric tokenizer (GPT-2) and normalizing per whitespace word. Our corrected systems analysis demonstrates that cross-language token overhead depends heavily on tokenizer selection and metric design: under a production multilingual tokenizer (XLM-R), per-request Indic token volume is only 1.24x to 1.34x that of English (+24% to +34%), rather than 6x to 20x. Consequently, traffic routing and infrastructure capacity models must be based on tokens per request using the production model tokenizer, rather than isolated single-tokenizer benchmarks.

---

## Corrected Headline Numbers

Under a production multilingual tokenizer (XLM-R), the per-request token volume for equivalent parallel requests across evaluated languages is:

* **English:** 29.58 tokens / request (1.00x baseline)
* **Hindi:** 36.75 tokens / request (1.24x English volume; **+24% overhead**)
* **Kannada:** 39.74 tokens / request (1.34x English volume; **+34% overhead**)
* **Tamil:** 39.23 tokens / request (1.33x English volume; **+33% overhead**)

---

## Routing Recommendation

Standardize all multilingual traffic routing, capacity budgeting, and serving-cost models on **Tokens per Request** (`tokens / sentence`). We recommend against applying static routing penalties or routing Indic traffic to separate specialized clusters, as Indic requests incur only a modest 24% to 34% token volume overhead under a multilingual model. Before deploying language-specific routing policies, engineering teams should validate token sequence lengths on real production prompt distributions using the exact tokenizer of the deployed model.

---

## Biggest Caveat

This analysis measures offline token sequence lengths rather than end-to-end inference hardware performance. Token volume serves as a proxy for serving cost, but actual production resource consumption—including latency, compute throughput, and billing—depends on the deployed LLM architecture and GPU hardware. Engineering leadership should validate token sequence ratios against hardware benchmarks on representative prompt workloads before committing infrastructure capacity.

---

## One Production Metric to Monitor

Engineering teams should monitor **Average Tokens per Request (`tokens / request`)** grouped by language in production telemetry. This metric directly reflects serving costs because API billing and inference compute scale with request sequence length while avoiding whitespace word-count variance. If production telemetry reveals Indic per-request token overhead significantly exceeding the 24%–34% range measured here, it indicates that production prompt distributions or model tokenizers differ from this study, signaling that routing policies must be re-evaluated.