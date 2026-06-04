import json
from agents import Agent, AgentOutputSchema, Runner, function_tool, set_default_openai_api, set_default_openai_client, set_tracing_disabled
from src.config import get_model_name, get_openai_client
from src.guardrails import get_review_analysis_problems
from src.models import ReviewAnalysisOutput, RouterOutput
from src.prompts import EXCHANGE_AGENT_PROMPT, GENERAL_CHAT_AGENT_PROMPT, MATH_AGENT_PROMPT, REVIEW_ANALYZER_PROMPT, REVIEW_CORRECTION_PROMPT, ROUTER_AGENT_PROMPT, TRIAGE_AGENT_PROMPT, WEATHER_AGENT_PROMPT
from src.tools import calculate_math, get_exchange_rate, get_weather
from openai import RateLimitError
from openai import APIError

set_default_openai_client(get_openai_client(), use_for_tracing=False)
set_default_openai_api("chat_completions")
set_tracing_disabled(True)
MODEL_NAME = get_model_name()

@function_tool
def getWeather(city: str) -> str:
    """Get the current weather for a city."""
    return get_weather(city)

@function_tool
def calculateMath(expression: str) -> str:
    """Calculate a safe arithmetic expression."""
    return calculate_math(expression)

@function_tool
def getExchangeRate(from_currency: str, to_currency: str) -> str:
    """Get the exchange rate between two currencies."""
    return get_exchange_rate(from_currency, to_currency)

weather_agent = Agent(name="weather_agent", instructions=WEATHER_AGENT_PROMPT, model=MODEL_NAME, tools=[getWeather])
math_agent = Agent(name="math_agent", instructions=MATH_AGENT_PROMPT, model=MODEL_NAME, tools=[calculateMath])
exchange_agent = Agent(name="exchange_agent", instructions=EXCHANGE_AGENT_PROMPT, model=MODEL_NAME, tools=[getExchangeRate])
general_chat_agent = Agent(name="general_chat_agent", instructions=GENERAL_CHAT_AGENT_PROMPT, model=MODEL_NAME)
review_analyzer_agent = Agent(name="review_analyzer_agent", instructions=REVIEW_ANALYZER_PROMPT, model=MODEL_NAME, output_type=AgentOutputSchema(ReviewAnalysisOutput, strict_json_schema=False))
review_correction_agent = Agent(name="review_correction_agent", instructions=REVIEW_CORRECTION_PROMPT, model=MODEL_NAME, output_type=AgentOutputSchema(ReviewAnalysisOutput, strict_json_schema=False))
router_classifier_agent = Agent(name="router_classifier_agent", instructions=ROUTER_AGENT_PROMPT, model=MODEL_NAME, output_type=AgentOutputSchema(RouterOutput, strict_json_schema=False))
router_agent = Agent(name="router_agent", instructions=TRIAGE_AGENT_PROMPT, model=MODEL_NAME, handoffs=[weather_agent, math_agent, exchange_agent, review_analyzer_agent, general_chat_agent])

# async def run_router(user_input: str) -> RouterOutput:
#     result = await Runner.run(router_classifier_agent, user_input)
#     return _normalize_router_output(result.final_output)

async def run_router(user_input: str) -> RouterOutput:
    try:
        result = await Runner.run(router_classifier_agent, user_input)
        return _normalize_router_output(result.final_output)
    except RateLimitError:
        return RouterOutput(
            intent="generalChat",
            parameters={
                "message": "Model quota exceeded. Please wait, change model, or use another API key."
            },
            confidence=0.0,
        )
    except APIError:
        return RouterOutput(
            intent="generalChat",
            parameters={
                "message": "Model API error. Please try again later."
            },
            confidence=0.0,
        )

# async def run_agent_system(user_input: str, history_context: list | None = None) -> tuple[RouterOutput, str]:
#     router_output = await run_router(user_input)
#     if router_output.intent == "analyzeReview":
#         review_json = await run_review_analysis_flow(router_output, user_input, history_context)
#         return router_output, review_json
#     main_prompt = _build_main_handoff_prompt(user_input, history_context)
#     result = await Runner.run(router_agent, main_prompt)
#     return router_output, str(result.final_output)




async def run_agent_system(
    user_input: str,
    history_context: list | None = None,
) -> tuple[RouterOutput, str]:
    try:
        router_output = await run_router(user_input)

        if router_output.confidence == 0.0 and "quota" in str(router_output.parameters).lower():
            return router_output, "Model quota exceeded. Please wait, change model, or use another API key."

        if router_output.intent == "analyzeReview":
            review_json = await run_review_analysis_flow(
                router_output,
                user_input,
                history_context,
            )
            return router_output, review_json

        main_prompt = _build_main_handoff_prompt(user_input, history_context)
        result = await Runner.run(router_agent, main_prompt)

        return router_output, str(result.final_output)

    except RateLimitError:
        fallback_router = RouterOutput(
            intent="generalChat",
            parameters={"message": "Model quota exceeded."},
            confidence=0.0,
        )
        return fallback_router, "Model quota exceeded. Please wait, change model, or use another API key."

    except APIError:
        fallback_router = RouterOutput(
            intent="generalChat",
            parameters={"message": "Model API error."},
            confidence=0.0,
        )
        return fallback_router, "Model API error. Please try again later."



async def run_review_analysis_flow(router_output: RouterOutput, user_input: str, history_context: list | None = None) -> str:
    review_text = _extract_review_text(router_output, user_input)
    analysis_result = await Runner.run(review_analyzer_agent, _build_review_analysis_prompt(review_text, history_context))
    review_output = _normalize_review_output(analysis_result.final_output)
    problems = get_review_analysis_problems(review_output)
    if problems:
        correction_result = await Runner.run(review_correction_agent, _build_review_correction_prompt(review_text, review_output, problems))
        review_output = _normalize_review_output(correction_result.final_output)
    return _review_output_to_json(review_output)

async def run_task_agent(router_output: RouterOutput, user_input: str, history_context: list | None = None) -> str:
    selected_agent = _choose_task_agent(router_output.intent)
    result = await Runner.run(selected_agent, _build_task_prompt(router_output, user_input, history_context))
    output_text = str(result.final_output)
    tool_result = _execute_tool_fallback(output_text)
    if tool_result is None: return output_text
    final_result = await Runner.run(selected_agent, _build_final_synthesis_prompt(router_output, user_input, tool_result, history_context))
    return str(final_result.final_output)

def _build_main_handoff_prompt(user_input: str, history_context: list | None) -> str:
    prompt = "Original user input:\n" + user_input
    if history_context: prompt += "\n\nRecent history:\n" + str(history_context)
    return prompt

def _choose_task_agent(intent: str) -> Agent:
    if intent == "getWeather": return weather_agent
    if intent == "calculateMath": return math_agent
    if intent == "getExchangeRate": return exchange_agent
    if intent == "analyzeReview": return review_analyzer_agent
    return general_chat_agent

def _build_task_prompt(router_output: RouterOutput, user_input: str, history_context: list | None) -> str:
    prompt = "Original user input:\n" + user_input + "\n\nRouter intent:\n" + router_output.intent + "\n\nRouter parameters:\n" + str(router_output.parameters)
    if history_context: prompt += "\n\nRecent history:\n" + str(history_context)
    return prompt

def _build_final_synthesis_prompt(router_output: RouterOutput, user_input: str, tool_result: str, history_context: list | None) -> str:
    prompt = "Original user input:\n" + user_input + "\n\nRouter output:\n" + str(router_output) + "\n\nTool result:\n" + tool_result + "\n"
    if history_context: prompt += "\nRecent history:\n" + str(history_context) + "\n"
    return prompt + "\nInstructions:\nUse the tool result as factual data. Answer the user's actual question. Do not invent live data. Keep it short and natural.\n"

def _build_review_analysis_prompt(review_text: str, history_context: list | None) -> str:
    prompt = "Analyze this review and return JSON only:\n" + review_text
    if history_context: prompt += "\n\nRecent conversation context, only if relevant:\n" + str(history_context)
    return prompt

def _build_review_correction_prompt(review_text: str, previous_output: ReviewAnalysisOutput, problems: list[str]) -> str:
    return "Original review:\n" + review_text + "\n\nPrevious JSON:\n" + _review_output_to_json(previous_output) + "\n\nDetected problems:\n" + json.dumps(problems, ensure_ascii=False, indent=2) + "\n\nFix the JSON. Return corrected JSON only."

def _extract_review_text(router_output: RouterOutput, user_input: str) -> str:
    review_text = router_output.parameters.get("reviewText")
    if isinstance(review_text, str) and review_text.strip() != "": return review_text.strip()
    return user_input.strip()

def _execute_tool_fallback(output_text: str) -> str | None:
    try: tool_call = json.loads(output_text)
    except json.JSONDecodeError: return None
    if not isinstance(tool_call, dict) or "name" not in tool_call or "arguments" not in tool_call: return None
    tool_name = tool_call["name"]; arguments = tool_call["arguments"]
    if not isinstance(arguments, dict): return None
    if tool_name == "getWeather": return get_weather(arguments.get("city"))
    if tool_name == "calculateMath": return calculate_math(arguments.get("expression"))
    if tool_name == "getExchangeRate": return get_exchange_rate(arguments.get("from_currency"), arguments.get("to_currency"))
    return None

def _normalize_router_output(raw_output) -> RouterOutput:
    if isinstance(raw_output, RouterOutput): return raw_output
    if isinstance(raw_output, dict): return RouterOutput(**raw_output)
    if isinstance(raw_output, str):
        try: return RouterOutput(**json.loads(raw_output))
        except (json.JSONDecodeError, TypeError, ValueError): return RouterOutput(intent="generalChat", parameters={"message": raw_output}, confidence=0.0)
    return RouterOutput(intent="generalChat", parameters={"message": str(raw_output)}, confidence=0.0)

def _normalize_review_output(raw_output) -> ReviewAnalysisOutput:
    if isinstance(raw_output, ReviewAnalysisOutput): return raw_output
    if isinstance(raw_output, dict): return ReviewAnalysisOutput(**raw_output)
    if isinstance(raw_output, str): return ReviewAnalysisOutput(**json.loads(_strip_json_markdown(raw_output)))
    if hasattr(raw_output, "model_dump"): return ReviewAnalysisOutput(**raw_output.model_dump())
    raise ValueError("Could not normalize review analysis output.")

def _strip_json_markdown(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```json"): cleaned = cleaned.removeprefix("```json").strip()
    if cleaned.startswith("```"): cleaned = cleaned.removeprefix("```").strip()
    if cleaned.endswith("```"): cleaned = cleaned.removesuffix("```").strip()
    return cleaned

def _review_output_to_json(review_output: ReviewAnalysisOutput) -> str:
    return json.dumps(review_output.model_dump(), ensure_ascii=False, indent=2)
