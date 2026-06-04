import json
import os


MEMORY_FILE_PATH = os.path.join("data", "memory.json")


def load_history() -> list:
    if not os.path.exists(MEMORY_FILE_PATH):
        print("Starting a new conversation.")
        return []

    try:
        with open(MEMORY_FILE_PATH, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            print("Starting a new conversation.")
            return []

        print("Welcome back! Previous conversation history was loaded.")
        return history
    except (json.JSONDecodeError, OSError):
        print("Starting a new conversation.")
        return []


def save_history(history: list) -> None:
    os.makedirs("data", exist_ok=True)

    with open(MEMORY_FILE_PATH, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)


def reset_history() -> list:
    if os.path.exists(MEMORY_FILE_PATH):
        try:
            os.remove(MEMORY_FILE_PATH)
        except OSError:
            save_history([])

    return []


def add_message(history: list, role: str, content: str) -> None:
    message = {
        "role": role,
        "content": content,
    }

    history.append(message)


def get_recent_history(history: list, limit: int = 10) -> list:
    if limit <= 0:
        return []

    return history[-limit:]


def get_llm_context(history: list, limit: int = 10) -> list:
    recent_history = get_recent_history(history, limit)
    llm_context = []

    for message in recent_history:
        role = message.get("role", "")
        content = message.get("content", "")

        if role in ["user", "assistant"] and content != "":
            llm_context.append(
                {
                    "role": role,
                    "content": content,
                }
            )

    return llm_context
