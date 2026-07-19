## Executive Summary

The preliminary report suggested substantially higher serving costs for Indic-language traffic because it relied on a single English-centric tokenizer and normalized token counts per whitespace word. Our corrected analysis shows that both tokenizer choice and normalization strategy have a major impact on the estimated cross-language token overhead. When evaluated with a multilingual tokenizer, the additional token volume required for equivalent Indic-language requests is much smaller than originally reported. Accordingly, capacity planning, cost estimation, and traffic-routing decisions should be based on **tokens per request**, measured using the tokenizer deployed in production, rather than conclusions drawn from a single tokenizer evaluation.

---

## Corrected Headline Numbers

Under a production multilingual tokenizer (XLM-R), the per-request token volume for equivalent parallel requests across evaluated languages is:

* **English:** 29.58 tokens / request (1.00x baseline)
* **Hindi:** 36.75 tokens / request (1.24x English volume; **+24% overhead**)
* **Kannada:** 39.74 tokens / request (1.34x English volume; **+34% overhead**)
* **Tamil:** 39.23 tokens / request (1.33x English volume; **+33% overhead**)