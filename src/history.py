import json
from pathlib import Path
HISTORY_FILE = Path("data/memory.json")

def load_history() -> list[dict]:
    if not HISTORY_FILE.exists(): return []
    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file: data = json.load(file)
        if isinstance(data, list):
            print("Welcome back. Previous conversation history was loaded.")
            return data
        return []
    except (json.JSONDecodeError, OSError):
        return []

def save_history(history: list[dict]) -> None:
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY_FILE.open("w", encoding="utf-8") as file: json.dump(history, file, ensure_ascii=False, indent=2)

def add_message(history: list[dict], role: str, content: str) -> None:
    history.append({"role": role, "content": content})

def reset_history() -> list[dict]:
    if HISTORY_FILE.exists(): HISTORY_FILE.unlink()
    return []

def get_llm_context(history: list[dict], max_messages: int = 8) -> list[dict]:
    if len(history) <= max_messages: return history
    return history[-max_messages:]
