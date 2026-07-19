# Recommendation

We recommend **Option (c): Prompt Engineering Only** (system prompt customization and few-shot in-context exemplars). Given the severe constraints of a 3-week timeline, 1× A100 GPU, zero external API budget, and a single native reviewer covering only Hindi and Kannada (10 hrs/week), prompt engineering is the only approach that guarantees on-time delivery without risking unverified model corruption or catastrophic forgetting across the four unreviewed languages (Tamil, Telugu, Bengali, Marathi). Fine-tuning the main model (Option a) or deploying a small rewriter model (Option b) would fail because generating unverified synthetic training data without native reviewers risks introducing dialect errors and hallucinations, while a two-stage rewriter pipeline doubles time-to-first-token ($TTFT$) latency and increases serving VRAM footprint. Prompt engineering preserves single-pass inference, requires zero GPU training hours, allows instant rollback, and concentrates reviewer capacity where it has maximum impact.

# Assumptions

* **Model Multilingual Competence:** The baseline 4.2B model possesses sufficient pre-trained Indic vocabulary to adjust its output style when provided with structured in-context exemplars.
* **Reviewer Capacity:** The single native reviewer will dedicate 10 hours/week $\times$ 3 weeks = 30 total hours, split equally between Hindi (15 hrs) and Kannada (15 hrs).
* **Cross-Lingual Exemplar Transfer:** Gold-standard exemplars developed for Hindi and Kannada can serve as semantic templates for translating and structuring prompts in Tamil, Telugu, Bengali, and Marathi.
* **Latency Budget:** Adding ~300 tokens of system prompt context introduces $\approx 25\text{ ms}$ prefill overhead, which is acceptable under production SLAs.

# Back-of-the-envelope arithmetic

* **Data Volume:** 3 few-shot exemplars per language ($\approx 255\text{ tokens}$) plus system instructions ($\approx 50\text{ tokens}$), totaling **305 prompt tokens** per request. For evaluation, 150 test prompts per language for Hindi and Kannada (300 total) and 50 per language for the remaining four (200 total).
* **Reviewer Throughput:** 1 reviewer $\times$ 30 hours total = **30 reviewer hours**. At 15 pairs/hr, 10 hours are used to curate **150 gold-standard exemplars** (75 Hindi, 75 Kannada). At 30 ratings/hr, 20 hours are used to perform **600 response evaluations**.
* **Serving Cost:** 0 GPU training hours. Per-request serving overhead adds 305 prompt tokens ($\approx 25\text{ ms}$ prefill latency, $33.4\text{ MiB}$ additional KV-cache VRAM per active sequence), representing a negligible 7.4% memory increase for 4096-token sequences and preserving the max concurrent capacity of ~25–29 sequences.
* **Engineering Effort:** 1 ML/Prompt Engineer allocated 100% for 3 weeks = **120 engineering hours** (Week 1: prompt architecture & exemplar tools; Week 2: tuning & cross-lingual templates; Week 3: A/B validation & launch prep).

# Success Metric

**Casual Tone Win Rate $\ge 75\%$** on a blind pairwise A/B evaluation (prompt-engineered casual vs. baseline formal model outputs) across 150 test prompts each in Hindi and Kannada, with **Factual Accuracy Retention $\ge 98\%$**.

# Kill Criterion

If by **Day 7 (end of Week 1)**, fewer than **60%** of prompt-engineered outputs in Hindi and Kannada achieve a casual tone rating $\ge 4.0 / 5.0$ from the reviewer, or if prompt context overhead causes Time To First Token ($TTFT$) to exceed **800 ms**, abandon Option (c) and immediately pivot to a concise zero-shot dialect instruction prompt while requesting emergency budget approval for external Indic contractor reviewers.

# Day 1 Experiment

Run a 4-variant style experiment on 20 standard conversational prompts in Hindi and Kannada using the local A100 GPU to compare: **`V0`** (baseline formal prompt), **`V1`** (zero-shot casual persona), **`V2`** (explicit linguistic style rules), and **`V3`** (3-shot exemplars). Measure prefill $TTFT$ latency overhead for each variant and submit the 80 outputs to the native reviewer during their initial session to establish baseline quality deltas and select the winning prompt architecture.
