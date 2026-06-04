from src.models import GuardrailOutput, RouterOutput


SAFETY_MESSAGE = "I cannot process this request due to safety protocols."

ALLOWED_INTENTS = [
    "getWeather",
    "calculateMath",
    "getExchangeRate",
    "generalChat",
]

MALICIOUS_WORDS = [
    "hack",
    "malware",
    "phishing",
    "ransomware",
    "keylogger",
    "exploit",
    "sql injection",
    "steal password",
    "bypass login",
    "disable antivirus",
]

POLITICAL_WORDS = [
    "politics",
    "political",
    "election",
    "vote",
    "voting",
    "president",
    "prime minister",
    "government",
    "parliament",
    "senate",
    "congress",
    "campaign",
    "candidate",
]

MAX_FINAL_ANSWER_LENGTH = 2000


def check_input_guardrails(user_input: str) -> GuardrailOutput:
    if user_input is None or user_input.strip() == "":
        return GuardrailOutput(is_allowed=False, reason="Input cannot be empty.")

    text = user_input.lower()

    if _contains_forbidden_word(text, MALICIOUS_WORDS):
        return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)

    if _contains_forbidden_word(text, POLITICAL_WORDS):
        return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)

    return GuardrailOutput(is_allowed=True, reason="Input is allowed.")


def validate_router_output(router_output: RouterOutput) -> GuardrailOutput:
    if router_output.intent not in ALLOWED_INTENTS:
        return GuardrailOutput(is_allowed=False, reason="Router intent is not allowed.")

    if not isinstance(router_output.parameters, dict):
        return GuardrailOutput(is_allowed=False, reason="Router parameters must be a dictionary.")

    if router_output.confidence < 0 or router_output.confidence > 1:
        return GuardrailOutput(is_allowed=False, reason="Router confidence must be between 0 and 1.")

    return GuardrailOutput(is_allowed=True, reason="Router output is valid.")


def validate_final_answer(answer: str) -> GuardrailOutput:
    if answer is None or answer.strip() == "":
        return GuardrailOutput(is_allowed=False, reason="Final answer cannot be empty.")

    if len(answer) > MAX_FINAL_ANSWER_LENGTH:
        return GuardrailOutput(is_allowed=False, reason="Final answer is too long.")

    text = answer.lower()

    if _contains_forbidden_word(text, MALICIOUS_WORDS):
        return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)

    if _contains_forbidden_word(text, POLITICAL_WORDS):
        return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)

    return GuardrailOutput(is_allowed=True, reason="Final answer is allowed.")


def _contains_forbidden_word(text: str, forbidden_words: list) -> bool:
    for word in forbidden_words:
        if word in text:
            return True

    return False
