# Prompts Documentation

The actual prompt constants are in `src/prompts.py`.

Main prompts:

- `ROUTER_AGENT_PROMPT`
- `WEATHER_AGENT_PROMPT`
- `MATH_AGENT_PROMPT`
- `EXCHANGE_AGENT_PROMPT`
- `GENERAL_CHAT_AGENT_PROMPT`
- `REVIEW_ANALYZER_PROMPT`
- `REVIEW_CORRECTION_PROMPT`
- `TRIAGE_AGENT_PROMPT`

The Router includes few-shot examples for `analyzeReview` in Hebrew and English.
The Review Analyzer prompt requires JSON only and includes explicit slang/sarcasm rules.
