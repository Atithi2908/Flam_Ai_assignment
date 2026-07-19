# AI Usage Summary (`AI_USAGE.md`)

## Overview

This document summarizes how AI assistance was utilized during the completion of the FLAM AI Assignment ("The Audit"), highlighting areas where AI accelerated progress as well as instances where AI output was corrected or refined through manual engineering analysis.

---

## 1. Where AI Assisted Effectively

* **Mathematical Derivations & Sizing:**
  * AI helped construct and format the first-principles symbolic equation for KV-cache memory sizing ($2 \times L \times N_{\text{kv\_heads}} \times d_{\text{head}} \times b_{\text{kv}}$) and verify the per-token memory footprint ($112 \text{ KiB/token}$) and GPU capacity calculations (~25 to 29 sequences).
* **Cross-Language Metric Analysis & Script Writing:**
  * AI assisted in generating python verification scripts for tokenizer evaluation across FLORES-200 aligned parallel sentences for English (`eng`), Hindi (`hin`), Kannada (`kan`), and Tamil (`tam`).
  * AI helped tabulate and format comparisons between `gpt2` and `xlm-roberta-base` tokenizers across multiple normalization denominators (per-word, per-sentence, per-byte).
* **Document Formatting & Executive Summaries:**
  * AI assisted in structuring executive-facing markdown reports (`recommendation_memo.md`, `B1.md`, `B2.md`, `B3.md`, `B4.md`, `C.md`) adhering to page length constraints, section headings, and GitHub alert formatting.

---

## 2. Where AI Misled or Required Correction

* **Unverified Memory Budget Subtractions (Part B1):**
  * *Initial AI Tendency:* AI initially subtracted model weight memory ($8.4 \text{ GB}$) and non-KV overhead ($1.6 \text{ GB}$) from allocated VRAM ($22.08 \text{ GB}$) without explicitly stating that this relied on an engine memory assumption.
  * *Correction:* Refined the document to explicitly state the engineering assumption regarding engine process memory allocation (`gpu_memory_utilization = 0.92`), ensuring full interview defensibility.
* **Speculative Framework Implementation Details (Part B2 & B4):**
  * *Initial AI Tendency:* AI attempted to insert unverified internal allocator mechanics (speculating on specific PagedAttention block sizes, internal vLLM threshold triggers, and CPU swapping mechanics) that were not present in `bench_log.csv` or `model_spec.md`.
  * *Correction:* Removed all speculative implementation claims. Softened statements to stay strictly within measured log evidence (`preempted_seqs`, `kv_cache_util`, `wall_clock_s`).
* **Unit System Confusion (Decimal vs. Binary):**
  * *Initial AI Tendency:* AI mixed decimal units ($10^9$ bytes/GB) and binary units ($1024^3$ bytes/GiB) within the same calculation, creating cluttered dual calculations.
  * *Correction:* Standardized on binary units (GiB / MiB / KiB) throughout Part B calculations to maintain mathematical consistency.

---

## 3. Defense Preparedness

All calculations, scripts, metrics, and recommendations contained within `your-submission/` have been verified independently. All code, formulas, and estimates are fully defensible for the 30-minute live interview defense session.
