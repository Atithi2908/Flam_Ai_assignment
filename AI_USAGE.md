# AI_USAGE.md

## AI Usage Declaration

I used a Large Language Model (ChatGPT) as a development assistant throughout this assignment. AI was used to accelerate drafting, brainstorming, and reviewing my work, but not as an unquestioned source of truth.

### Where AI Helped

AI assisted with:

- Breaking the assignment into manageable tasks and planning the workflow.
- Explaining unfamiliar concepts related to tokenizer fertility, KV-cache memory, serving throughput, and LLM inference.
- Reviewing my derivations for clarity and checking arithmetic.
- Suggesting report structure, section organization, and improving technical writing.
- Reviewing the final answers for consistency with the assignment requirements.
- Generating initial drafts of notebook entries and helping refine them into a chronological engineering notebook.

### Where AI Was Incorrect or Needed Verification

Several AI-generated suggestions required independent verification or revision:

- Some quantitative estimates (for example, latency overheads and evaluation thresholds) were initially presented with unjustified precision. These were replaced with clearly stated assumptions or approximate engineering estimates.
- Some explanations about serving-engine internals (such as how sequence preemption is implemented) were stronger than what the benchmark data directly supported. These statements were rewritten to remain evidence-based.
- AI occasionally produced notebook entries that read like polished summaries rather than chronological investigation logs. These were revised to better reflect the actual reasoning process, revisions, and engineering assumptions.
- Recommendations were checked against the assignment wording to ensure every required deliverable was explicitly addressed.

### Verification Process

For every technical claim included in the submission, I independently verified it by:

- Re-deriving mathematical formulas and calculations manually.
- Cross-checking benchmark values directly from the provided logs and model specification.
- Ensuring every numerical result was either:
  - directly derived from the provided data,
  - computed from stated assumptions, or
  - explicitly marked as an engineering estimate.
- Reviewing the assignment requirements multiple times to ensure each section answered the exact question being asked rather than including unnecessary analysis.

### Final Responsibility

All submitted work, calculations, engineering decisions, assumptions, and conclusions were reviewed and verified by me before submission. I take responsibility for the correctness of the final submission.