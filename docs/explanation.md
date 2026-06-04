# Homework 3 Explanation

The system upgrades Homework 2 with Review Summarizer & Insight Extraction.
It keeps Router, Task Agents, Handoffs, Tools, Guardrails, Structured Output, and persistent memory.

## New part

The Router detects `analyzeReview` and extracts `reviewText`.
The Review Analyzer returns JSON only with `summary`, `overall_sentiment`, `score`, and `aspects`.

## ABSA

ABSA separates the review into aspects such as Food, Service, Price, Delivery, Waiting Time, Room, Product Quality, Packaging, and Staff.

## Slang and sarcasm

The prompt handles Israeli slang such as `היה אש`, `היה הצגה`, `שחיטה`, `דפק איחור`, and sarcastic phrases like `איזה כיף, שוב חיכינו ארבעים דקות למנה`.

## Self-correction

The system checks contradictions such as Positive with score 2 or Mixed without positive and negative aspects. If found, the Correction Agent receives the original review and previous JSON and returns corrected JSON only.

## Memory

Memory is saved in `data/memory.json`, loaded on startup, saved after every interaction, and reset with `/reset`.
