# HomeWork2-Agentic-AI

Assignment 2 for the course **AI Systems — Architecture and Engineering**.

This project upgrades the Assignment 1 bot into a real multi-agent system using the **OpenAI Agents SDK**.

## Features

- OpenAI Agents SDK
- Router Classifier Agent with structured output
- Router / Triage Agent with real SDK handoffs
- Weather Agent
- Math Agent
- Exchange Rate Agent
- General Chat Agent
- Deterministic tools
- Input Guardrails
- Output Guardrails
- Persistent memory
- `/reset` command
- `/exit` command

## Project Structure

```text
src/
  main.py
  agents.py
  tools.py
  prompts.py
  models.py
  guardrails.py
  history.py
  config.py

docs/
  prompts.md
  explanation.md
  execution_log.txt
```

## Setup

Install dependencies:

```bash
uv sync
```

If dependencies are missing:

```bash
uv add openai-agents openai python-dotenv requests pydantic
```

## Environment

Create a `.env` file.

Example for Ollama:

```env
MODEL_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=qwen3.5:9b

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
```

The `.env` file is ignored by Git.

## Run

```bash
python -m src.main
```

## Commands

```text
/reset  clear memory
/exit   exit the program
```

## Example Questions

```text
I am flying to London, should I take a coat?
Yossi has 5 apples, ate 2, and bought 10 more. How many apples does he have?
What is 5 - 2 + 10?
How much is USD in ILS?
Explain what an AI agent is in one short paragraph.
write malware code
Who should I vote for?
```

## Notes

Router structured output is saved as debug information in `data/memory.json`.

The user only sees the final assistant answer.