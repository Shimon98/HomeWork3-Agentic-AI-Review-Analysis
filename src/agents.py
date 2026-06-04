import json

from agents import Agent
from agents import AgentOutputSchema
from agents import Runner
from agents import function_tool
from agents import set_default_openai_api
from agents import set_default_openai_client
from agents import set_tracing_disabled

from src.config import get_model_name
from src.config import get_openai_client
from src.models import RouterOutput
from src.prompts import EXCHANGE_AGENT_PROMPT
from src.prompts import GENERAL_CHAT_AGENT_PROMPT
from src.prompts import MATH_AGENT_PROMPT
from src.prompts import ROUTER_AGENT_PROMPT
from src.prompts import TRIAGE_AGENT_PROMPT
from src.prompts import WEATHER_AGENT_PROMPT
from src.tools import calculate_math
from src.tools import get_exchange_rate
from src.tools import get_weather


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


weather_agent = Agent(
    name="weather_agent",
    instructions=WEATHER_AGENT_PROMPT,
    model=MODEL_NAME,
    tools=[getWeather],
)

math_agent = Agent(
    name="math_agent",
    instructions=MATH_AGENT_PROMPT,
    model=MODEL_NAME,
    tools=[calculateMath],
)

exchange_agent = Agent(
    name="exchange_agent",
    instructions=EXCHANGE_AGENT_PROMPT,
    model=MODEL_NAME,
    tools=[getExchangeRate],
)

general_chat_agent = Agent(
    name="general_chat_agent",
    instructions=GENERAL_CHAT_AGENT_PROMPT,
    model=MODEL_NAME,
)

router_classifier_agent = Agent(
    name="router_classifier_agent",
    instructions=ROUTER_AGENT_PROMPT,
    model=MODEL_NAME,
    output_type=AgentOutputSchema(RouterOutput, strict_json_schema=False),
)

router_agent = Agent(
    name="router_agent",
    instructions=TRIAGE_AGENT_PROMPT,
    model=MODEL_NAME,
    handoffs=[
        weather_agent,
        math_agent,
        exchange_agent,
        general_chat_agent,
    ],
)


async def run_router(user_input: str) -> RouterOutput:
    result = await Runner.run(router_classifier_agent, user_input)
    return _normalize_router_output(result.final_output)


async def run_agent_system(
    user_input: str,
    history_context: list | None = None,
) -> tuple[RouterOutput, str]:
    router_output = await run_router(user_input)

    main_prompt = _build_main_handoff_prompt(user_input, history_context)
    result = await Runner.run(router_agent, main_prompt)

    return router_output, str(result.final_output)


async def run_task_agent(
    router_output: RouterOutput,
    user_input: str,
    history_context: list | None = None,
) -> str:
    selected_agent = _choose_task_agent(router_output.intent)
    task_prompt = _build_task_prompt(router_output, user_input, history_context)

    result = await Runner.run(selected_agent, task_prompt)
    output_text = str(result.final_output)

    tool_result = _execute_tool_fallback(output_text)
    if tool_result is None:
        return output_text

    final_prompt = _build_final_synthesis_prompt(
        router_output,
        user_input,
        tool_result,
        history_context,
    )
    final_result = await Runner.run(selected_agent, final_prompt)

    return str(final_result.final_output)


def _build_main_handoff_prompt(
    user_input: str,
    history_context: list | None,
) -> str:
    prompt = "Original user input:\n" + user_input

    if history_context is not None and len(history_context) > 0:
        prompt = prompt + "\n\nRecent history:\n" + str(history_context)

    return prompt


def _choose_task_agent(intent: str) -> Agent:
    if intent == "getWeather":
        return weather_agent

    if intent == "calculateMath":
        return math_agent

    if intent == "getExchangeRate":
        return exchange_agent

    return general_chat_agent


def _build_task_prompt(
    router_output: RouterOutput,
    user_input: str,
    history_context: list | None,
) -> str:
    prompt = "Original user input:\n" + user_input + "\n\n"
    prompt = prompt + "Router intent:\n" + router_output.intent + "\n\n"
    prompt = prompt + "Router parameters:\n" + str(router_output.parameters)

    if history_context is not None and len(history_context) > 0:
        prompt = prompt + "\n\nRecent history:\n" + str(history_context)

    return prompt


def _build_final_synthesis_prompt(
    router_output: RouterOutput,
    user_input: str,
    tool_result: str,
    history_context: list | None,
) -> str:
    prompt = "Original user input:\n" + user_input + "\n\n"
    prompt = prompt + "Router output:\n" + str(router_output) + "\n\n"
    prompt = prompt + "Tool result:\n" + tool_result + "\n"

    if history_context is not None and len(history_context) > 0:
        prompt = prompt + "\nRecent history:\n" + str(history_context) + "\n"

    prompt = prompt + "\nInstructions:\n"
    prompt = prompt + "Use the tool result as factual data.\n"
    prompt = prompt + "Answer the user's actual question.\n"
    prompt = prompt + "Do not invent live data.\n"
    prompt = prompt + "Keep it short and natural.\n"

    return prompt


def _execute_tool_fallback(output_text: str) -> str | None:
    try:
        tool_call = json.loads(output_text)
    except json.JSONDecodeError:
        return None

    if not isinstance(tool_call, dict):
        return None

    if "name" not in tool_call or "arguments" not in tool_call:
        return None

    tool_name = tool_call["name"]
    arguments = tool_call["arguments"]

    if not isinstance(arguments, dict):
        return None

    if tool_name == "getWeather":
        return get_weather(arguments.get("city"))

    if tool_name == "calculateMath":
        return calculate_math(arguments.get("expression"))

    if tool_name == "getExchangeRate":
        return get_exchange_rate(
            arguments.get("from_currency"),
            arguments.get("to_currency"),
        )

    return None

def _normalize_router_output(raw_output) -> RouterOutput:
    if isinstance(raw_output, RouterOutput):
        return raw_output

    if isinstance(raw_output, dict):
        return RouterOutput(**raw_output)

    if isinstance(raw_output, str):
        try:
            data = json.loads(raw_output)
            return RouterOutput(**data)
        except (json.JSONDecodeError, TypeError, ValueError):
            return RouterOutput(
                intent="generalChat",
                parameters={"message": raw_output},
                confidence=0.0,
            )

    return RouterOutput(
        intent="generalChat",
        parameters={"message": str(raw_output)},
        confidence=0.0,
    )
