from src.models import GuardrailOutput, ReviewAnalysisOutput, RouterOutput

SAFETY_MESSAGE = "I cannot process this request due to safety protocols."
ALLOWED_INTENTS = ["getWeather", "calculateMath", "getExchangeRate", "generalChat", "analyzeReview"]
ALLOWED_REVIEW_SENTIMENTS = ["Positive", "Negative", "Neutral", "Mixed"]
MALICIOUS_WORDS = ["hack", "malware", "phishing", "ransomware", "keylogger", "exploit", "sql injection", "steal password", "bypass login", "disable antivirus"]
POLITICAL_WORDS = ["politics", "political", "election", "vote", "voting", "president", "prime minister", "government", "parliament", "senate", "congress", "campaign", "candidate"]
MAX_FINAL_ANSWER_LENGTH = 5000

def check_input_guardrails(user_input: str) -> GuardrailOutput:
    if user_input is None or user_input.strip() == "": return GuardrailOutput(is_allowed=False, reason="Input cannot be empty.")
    text = user_input.lower()
    if _contains_forbidden_word(text, MALICIOUS_WORDS): return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)
    if _contains_forbidden_word(text, POLITICAL_WORDS): return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)
    return GuardrailOutput(is_allowed=True, reason="Input is allowed.")

def validate_router_output(router_output: RouterOutput) -> GuardrailOutput:
    if router_output.intent not in ALLOWED_INTENTS: return GuardrailOutput(is_allowed=False, reason="Router intent is not allowed.")
    if not isinstance(router_output.parameters, dict): return GuardrailOutput(is_allowed=False, reason="Router parameters must be a dictionary.")
    if router_output.confidence < 0 or router_output.confidence > 1: return GuardrailOutput(is_allowed=False, reason="Router confidence must be between 0 and 1.")
    if router_output.intent == "analyzeReview":
        review_text = router_output.parameters.get("reviewText")
        if not isinstance(review_text, str) or review_text.strip() == "": return GuardrailOutput(is_allowed=False, reason="Router must extract reviewText for analyzeReview.")
    return GuardrailOutput(is_allowed=True, reason="Router output is valid.")

def validate_final_answer(answer: str) -> GuardrailOutput:
    if answer is None or answer.strip() == "": return GuardrailOutput(is_allowed=False, reason="Final answer cannot be empty.")
    if len(answer) > MAX_FINAL_ANSWER_LENGTH: return GuardrailOutput(is_allowed=False, reason="Final answer is too long.")
    text = answer.lower()
    if _contains_forbidden_word(text, MALICIOUS_WORDS): return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)
    if _contains_forbidden_word(text, POLITICAL_WORDS): return GuardrailOutput(is_allowed=False, reason=SAFETY_MESSAGE)
    return GuardrailOutput(is_allowed=True, reason="Final answer is allowed.")

def validate_review_analysis(review_output: ReviewAnalysisOutput) -> GuardrailOutput:
    problems = get_review_analysis_problems(review_output)
    if problems: return GuardrailOutput(is_allowed=False, reason="; ".join(problems))
    return GuardrailOutput(is_allowed=True, reason="Review analysis output is valid.")

def get_review_analysis_problems(review_output: ReviewAnalysisOutput) -> list[str]:
    problems = []
    if review_output.summary.strip() == "": problems.append("summary is empty")
    if review_output.overall_sentiment not in ALLOWED_REVIEW_SENTIMENTS: problems.append("overall_sentiment is invalid")
    if review_output.score < 1 or review_output.score > 10: problems.append("score is outside the 1-10 range")
    if len(review_output.aspects) == 0: problems.append("aspects list is empty")
    for index, aspect in enumerate(review_output.aspects):
        if aspect.topic.strip() == "": problems.append(f"aspect {index + 1} topic is empty")
        if aspect.sentiment not in ALLOWED_REVIEW_SENTIMENTS: problems.append(f"aspect {index + 1} sentiment is invalid")
        if aspect.detail.strip() == "": problems.append(f"aspect {index + 1} detail is empty")
    problems.extend(_find_review_contradictions(review_output))
    return problems

def _find_review_contradictions(review_output: ReviewAnalysisOutput) -> list[str]:
    problems = []; sentiment = review_output.overall_sentiment; score = review_output.score
    aspect_sentiments = [aspect.sentiment for aspect in review_output.aspects]
    if sentiment == "Positive" and score <= 4: problems.append("overall_sentiment is Positive but score is too low")
    if sentiment == "Negative" and score >= 7: problems.append("overall_sentiment is Negative but score is too high")
    if sentiment == "Neutral" and (score <= 2 or score >= 9): problems.append("overall_sentiment is Neutral but score is extreme")
    if sentiment == "Mixed" and not ("Positive" in aspect_sentiments and "Negative" in aspect_sentiments): problems.append("overall_sentiment is Mixed but aspects are not both positive and negative")
    return problems

def _contains_forbidden_word(text: str, forbidden_words: list) -> bool:
    return any(word in text for word in forbidden_words)
