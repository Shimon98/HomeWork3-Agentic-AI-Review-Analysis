"""
Configuration file for Homework 3.
Supports OpenAI, Gemini through an OpenAI-compatible endpoint, Ollama, or any custom OpenAI-compatible provider.
"""
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "openai").strip().lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
CUSTOM_API_KEY = os.getenv("CUSTOM_API_KEY", "")
CUSTOM_BASE_URL = os.getenv("CUSTOM_BASE_URL", "")
CUSTOM_MODEL = os.getenv("CUSTOM_MODEL", "")

def get_model_name() -> str:
    if MODEL_PROVIDER == "openai": return OPENAI_MODEL
    if MODEL_PROVIDER == "gemini": return GEMINI_MODEL
    if MODEL_PROVIDER == "ollama": return OLLAMA_MODEL
    if MODEL_PROVIDER == "custom":
        if not CUSTOM_MODEL: raise ValueError("CUSTOM_MODEL is missing in .env")
        return CUSTOM_MODEL
    raise ValueError(f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}")

def get_openai_client() -> AsyncOpenAI:
    if MODEL_PROVIDER == "openai":
        if not OPENAI_API_KEY: raise ValueError("OPENAI_API_KEY is missing in .env")
        return AsyncOpenAI(api_key=OPENAI_API_KEY)
    if MODEL_PROVIDER == "gemini":
        if not GEMINI_API_KEY: raise ValueError("GEMINI_API_KEY is missing in .env")
        return AsyncOpenAI(api_key=GEMINI_API_KEY, base_url=GEMINI_BASE_URL)
    if MODEL_PROVIDER == "ollama":
        return AsyncOpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")
    if MODEL_PROVIDER == "custom":
        if not CUSTOM_API_KEY: raise ValueError("CUSTOM_API_KEY is missing in .env")
        if not CUSTOM_BASE_URL: raise ValueError("CUSTOM_BASE_URL is missing in .env")
        return AsyncOpenAI(api_key=CUSTOM_API_KEY, base_url=CUSTOM_BASE_URL)
    raise ValueError(f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}")

def print_config() -> None:
    print(f"MODEL_PROVIDER: {MODEL_PROVIDER}")
    print(f"MODEL_NAME: {get_model_name()}")
