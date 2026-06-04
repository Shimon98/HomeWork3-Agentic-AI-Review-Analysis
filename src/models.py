"""
Data models for the AI Agents project.

This file is similar to DTO classes in Java.
Each class defines the structure of data that agents return.
"""

from pydantic import BaseModel


class RouterOutput(BaseModel):
    """
    Structured output returned by the Router Agent.

    Example:
    {
        "intent": "getWeather",
        "parameters": {"city": "London"},
        "confidence": 0.93
    }
    """

    intent: str
    parameters: dict
    confidence: float


class MathExpressionOutput(BaseModel):
    """
    Output used by the Math Agent when translating a word problem
    into a clean mathematical expression.

    Example:
    {
        "expression": "5 - 2 + 10",
        "confidence": 0.95
    }
    """

    expression: str
    confidence: float


class GuardrailOutput(BaseModel):
    """
    Output used by guardrails.

    Example:
    {
        "is_allowed": true,
        "reason": "The input is safe"
    }
    """

    is_allowed: bool
    reason: str


class FinalAnswer(BaseModel):
    """
    Final answer structure.

    Example:
    {
        "answer": "The weather in London is 12°C."
    }
    """

    answer: str

class ToolStep(BaseModel):
    """
    One tool call inside a multi-step plan.

    Example:
    {
        "tool_name": "getWeather",
        "arguments": {"city": "London"},
        "save_as": "london_weather"
    }
    """

    tool_name: str
    arguments: dict
    save_as: str


class OrchestrationPlan(BaseModel):
    """
    A plan for requests that need more than one tool call.

    Example:
    {
        "is_multi_step": true,
        "steps": [...],
        "final_goal": "Compare the weather in two cities.",
        "confidence": 0.9
    }
    """

    is_multi_step: bool
    steps: list[ToolStep]
    final_goal: str
    confidence: float






class ReviewAspect(BaseModel):
    """
    One aspect detected in a free-text review.

    Example:
    {
        "topic": "Food",
        "sentiment": "Positive",
        "detail": "The food was described as excellent."
    }
    """

    topic: str
    sentiment: str
    detail: str


class ReviewAnalysisOutput(BaseModel):
    """
    Structured JSON output returned by the Review Analyzer Agent.

    The output must be valid JSON only and must not include free text
    outside this structure.

    Example:
    {
        "summary": "Great food, but the service and price hurt the experience.",
        "overall_sentiment": "Mixed",
        "score": 6,
        "aspects": [
            {
                "topic": "Food",
                "sentiment": "Positive",
                "detail": "The hamburger was described as excellent."
            },
            {
                "topic": "Price",
                "sentiment": "Negative",
                "detail": "The price was described as too high."
            }
        ]
    }
    """

    summary: str
    overall_sentiment: str
    score: float
    aspects: list[ReviewAspect]