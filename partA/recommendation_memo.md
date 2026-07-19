# Multilingual Routing & Serving Cost Recommendation Memo

## Executive Summary

The preliminary draft report significantly overestimated the infrastructure serving cost for Indic language traffic by evaluating an English-centric tokenizer (GPT-2) and normalizing token counts per whitespace word. Our corrected systems analysis demonstrates that cross-language token overhead is strongly dependent on both the choice of tokenizer and the evaluation metric: under a production multilingual tokenizer (XLM-R), total token volume per request for Indic traffic is only 1.24x to 1.34x that of English, rather than the 6x to 20x previously reported. Consequently, capacity planning, cost budgeting, and traffic routing decisions should be based on request-level token measurements using the specific production model and tokenizer deployed, rather than preliminary single-tokenizer benchmarks.
