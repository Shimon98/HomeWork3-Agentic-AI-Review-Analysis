"""Data models for the AI Agents project."""
from pydantic import BaseModel

class RouterOutput(BaseModel):
    intent: str
    parameters: dict
    confidence: float

class MathExpressionOutput(BaseModel):
    expression: str
    confidence: float

class GuardrailOutput(BaseModel):
    is_allowed: bool
    reason: str

class FinalAnswer(BaseModel):
    answer: str

class ToolStep(BaseModel):
    tool_name: str
    arguments: dict
    save_as: str

class OrchestrationPlan(BaseModel):
    is_multi_step: bool
    steps: list[ToolStep]
    final_goal: str
    confidence: float

class ReviewAspect(BaseModel):
    topic: str
    sentiment: str
    detail: str

class ReviewAnalysisOutput(BaseModel):
    summary: str
    overall_sentiment: str
    score: float
    aspects: list[ReviewAspect]
