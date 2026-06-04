"""
Configuration file for the AI Agents project.

This file is responsible for reading environment variables
and deciding which model provider the project should use.

During development we use Ollama locally.
Later, we can switch to OpenAI by changing only the .env file.
"""

import os

from dotenv import load_dotenv
from openai import AsyncOpenAI


load_dotenv()


MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama").strip().lower()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def get_model_name() -> str:

    if MODEL_PROVIDER == "openai":
        return OPENAI_MODEL

    return OLLAMA_MODEL


def get_openai_client() -> AsyncOpenAI:
    if MODEL_PROVIDER == "openai":
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is missing in .env")

        return AsyncOpenAI(api_key=OPENAI_API_KEY)

    if MODEL_PROVIDER == "ollama":
        return AsyncOpenAI(
            base_url=OLLAMA_BASE_URL,
            api_key="ollama"
        )

    raise ValueError(f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}")


def print_config() -> None:
    print(f"MODEL_PROVIDER: {MODEL_PROVIDER}")
    print(f"MODEL_NAME: {get_model_name()}")

    if MODEL_PROVIDER == "ollama":
        print(f"OLLAMA_BASE_URL: {OLLAMA_BASE_URL}")