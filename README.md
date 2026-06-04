# HomeWork3-Agentic-AI-Review-Analysis

Homework 3 for the course **AI Systems — Architecture and Engineering**.

This project is built on top of Homework 2, which was built on top of Homework 1.

Homework 3 adds review analysis, review summarization, ABSA, Israeli slang handling, sarcasm handling, JSON-only structured output, and self-correction.

## Preserved from Homework 1

- Intent recognition
- Routing
- Tool usage
- Weather tool
- Math calculation tool
- Exchange rate tool
- General chat
- Persistent memory using `data/memory.json`
- Loading and saving history
- `/reset`

## Preserved from Homework 2

- OpenAI Agents SDK architecture
- Router Agent
- Task Agents
- Tools
- Handoffs
- Input Guardrails
- Output Guardrails
- Structured Router output
- Few-shot Router examples
- Word-problem math handling
- GeneralChat persona: cynical but helpful research assistant
- Exact safety refusal: `I cannot process this request due to safety protocols.`

## Homework 3 flow

```text
User input -> Input Guardrails -> Router Agent -> Router Guardrail
If analyzeReview -> Review Analyzer -> JSON validation -> Self-Correction -> final JSON
Else -> existing Homework 2 agent flow -> Output Guardrails -> final answer
```

## Review JSON

```json
{
  "summary": "Great food, but high price and weak service.",
  "overall_sentiment": "Mixed",
  "score": 6,
  "aspects": [
    {"topic": "Food", "sentiment": "Positive", "detail": "The food was excellent."},
    {"topic": "Price", "sentiment": "Negative", "detail": "The price was too high."}
  ]
}
```

## Slang and sarcasm examples

- `האוכל היה אש` -> positive about food
- `היה הצגה` -> usually positive
- `שחיטה` about price -> negative
- `השליח דפק איחור` -> negative delivery
- `חבל על הזמן` depends on context
- `איזה כיף, שוב חיכינו ארבעים דקות למנה` -> sarcastic negative waiting time

## Run

```bash
pip install -r requirements.txt
python -m src.main
```

or with uv:

```bash
uv sync
python -m src.main
```

## Environment

Copy `.env.example` to `.env` and fill one provider.
