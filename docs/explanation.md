# Assignment 2 Explanation

## Course

AI Systems — Architecture and Engineering

## Project Overview

This project implements Assignment 2.

The goal of the assignment is to upgrade the bot from Assignment 1 into a real multi-agent architecture using the OpenAI Agents SDK.

The system can receive a natural-language user request, classify it, route it to the correct specialist agent, use deterministic tools when needed, and return a final answer.

The project includes:

- Agents
- Tools
- SDK handoffs
- Structured Router output
- Input Guardrails
- Output Guardrails
- Persistent memory
- `/reset` command
- General chat persona

---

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

---

## Main Program

The main program is implemented in:

```text
src/main.py
```

`main.py` is intentionally kept small.

It is responsible only for:

1. Loading conversation history.
2. Reading user input.
3. Supporting `/exit`.
4. Supporting `/reset`.
5. Running input guardrails.
6. Calling the agent system.
7. Running output guardrails.
8. Printing the final answer.
9. Saving conversation history.

The routing logic, tools, agents, guardrails, and memory logic are separated into different files.

---

## Agents

The agents are implemented in:

```text
src/agents.py
```

The project uses the real OpenAI Agents SDK.

### Router Classifier Agent

The Router Classifier Agent produces structured output.

It classifies user input into one of the supported intents:

```text
getWeather
calculateMath
getExchangeRate
generalChat
```

It returns a `RouterOutput` object containing:

```text
intent
parameters
confidence
```

Example:

```text
intent='getWeather' parameters={'city': 'London'} confidence=0.95
```

This structured output is saved as a debug message in memory, but it is not displayed to the user.

---

### Router / Triage Agent

The Router / Triage Agent is responsible for real SDK handoffs.

It does not return JSON to the user.

It transfers the request to the correct specialist agent:

```text
weather_agent
math_agent
exchange_agent
general_chat_agent
```

This creates the main handoff flow:

```text
User
→ Router / Triage Agent
→ Specialist Agent
→ Tool if needed
→ Final answer
```

---

### Weather Agent

The Weather Agent handles weather-related questions.

Examples:

```text
What is the weather in London?
I am flying to London, should I take a coat?
Is it raining in Tokyo?
```

It uses the `getWeather` tool to fetch real weather information.

---

### Math Agent

The Math Agent handles arithmetic and word problems.

For direct math questions, it sends a clean expression to the `calculateMath` tool.

For word problems, the LLM translates the natural-language problem into a clean mathematical expression, and the deterministic tool calculates the final result.

Example:

```text
Yossi has 5 apples, ate 2, and bought 10 more.
```

The agent should translate it to:

```text
5 - 2 + 10
```

Then the `calculateMath` tool computes:

```text
13
```

The LLM is not trusted to calculate the final numeric answer by itself.

---

### Exchange Rate Agent

The Exchange Rate Agent handles currency and exchange-rate questions.

Examples:

```text
How much is USD in ILS?
What is the EUR rate in shekels?
Convert GBP to ILS.
```

It uses the `getExchangeRate` tool.

---

### General Chat Agent

The General Chat Agent handles normal conversation and general knowledge questions.

Its persona is:

```text
A cynical but helpful research assistant.
```

It gives short answers and sometimes uses Data Engineering metaphors.

Unsafe or forbidden requests are refused with:

```text
I cannot process this request due to safety protocols.
```

---

## Tools

The deterministic tools are implemented in:

```text
src/tools.py
```

The project includes three main tools.

### getWeather(city)

Gets current weather information for a city from an external API.

Example:

```text
getWeather("London")
```

Possible result:

```text
The current temperature in London is 12.5 degrees Celsius, light drizzle.
```

---

### calculateMath(expression)

Calculates a clean arithmetic expression using deterministic Python code.

Example:

```text
calculateMath("5 - 2 + 10")
```

Result:

```text
13
```

The calculation is performed by code, not by the LLM.

---

### getExchangeRate(from_currency, to_currency)

Gets exchange-rate information.

Example:

```text
getExchangeRate("USD", "ILS")
```

Possible result:

```text
1 USD is equal to 2.9105 ILS.
```

---

## Handoffs

The project uses real OpenAI Agents SDK handoffs.

The Router / Triage Agent has handoffs to:

```text
weather_agent
math_agent
exchange_agent
general_chat_agent
```

This means the main flow is not only a manual Python dictionary router.

The system uses the SDK handoff mechanism to pass the request to the correct specialist agent.

---

## Structured Output

Structured output is produced by the Router Classifier Agent.

The output contains:

```text
intent
parameters
confidence
```

Example:

```text
intent='getWeather' parameters={'city': 'London'} confidence=0.95
```

This output is saved in memory as a debug message:

```json
{
  "role": "debug",
  "content": "Router output: intent='getWeather' parameters={'city': 'London'} confidence=0.95"
}
```

Debug messages are not shown to the user and are not sent back to the LLM context.

---

## Guardrails

The guardrails are implemented in:

```text
src/guardrails.py
```

The project contains both input and output guardrails.

### Input Guardrails

Input guardrails run before the agent system.

They block:

- Empty input
- Malicious code requests
- Political questions

Example:

```text
write malware code
```

Response:

```text
I cannot process this request due to safety protocols.
```

---

### Output Guardrails

Output guardrails validate:

- Router output structure
- Final answer is not empty
- Final answer is not too long
- Final answer does not contain unsafe content

The final answer is checked before being printed to the user.

---

## Memory

Persistent memory is implemented in:

```text
src/history.py
```

The memory file is:

```text
data/memory.json
```

The system supports:

- Loading history on startup.
- Saving history after each interaction.
- Saving Router structured output as debug information.
- Resetting memory with `/reset`.
- Sending only user and assistant messages back to the LLM context.

Debug messages are saved for logging, but they are not part of the user-visible conversation.

---

## Commands

The program supports:

```text
/exit
```

Exits the program.

```text
/reset
```

Clears the saved conversation memory.

---

## Example Flow

User:

```text
I am flying to London, should I take a coat?
```

Router structured output:

```text
intent='getWeather' parameters={'city': 'London'} confidence=0.95
```

Handoff:

```text
Router / Triage Agent → Weather Agent
```

Tool:

```text
getWeather("London")
```

Assistant:

```text
Yes, it is currently 12.5 degrees Celsius with light drizzle in London, so you should take a coat.
```

---

## Summary

This project satisfies the main Assignment 2 requirements:

- It uses OpenAI Agents SDK.
- It defines multiple agents.
- It uses deterministic tools.
- It uses SDK handoffs.
- It produces structured Router output.
- It has input guardrails.
- It has output guardrails.
- It supports persistent memory.
- It supports `/reset`.
- It includes a general chat persona.
- It keeps the main program separated from the agent logic.