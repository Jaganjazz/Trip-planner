"""
Google Gemini LLM Client & Service Configuration.
Powered by the official google-genai SDK.
"""

import os
import logging
from typing import Tuple, Optional
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger("triviva.gemini")

# Default stable Gemini model
DEFAULT_MODEL = "gemini-2.5-flash"


def get_gemini_model() -> str:
    """Retrieve the configured Gemini model name from environment variables."""
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def get_gemini_api_key() -> Optional[str]:
    """
    Safely retrieve the Gemini API key from environment variables.
    Filters out empty strings and template placeholders.
    """
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key.startswith("PASTE_") or key.startswith("YOUR_") or key.startswith("your_"):
        return None
    return key


def get_gemini_client() -> genai.Client:
    """
    Instantiates and returns the official Google GenAI Client.
    Raises RuntimeError if GEMINI_API_KEY is missing or invalid.
    """
    api_key = get_gemini_api_key()
    if not api_key:
        logger.error("Attempted to initialize Gemini client without GEMINI_API_KEY.")
        raise RuntimeError(
            "Gemini API configuration is missing. Please set GEMINI_API_KEY in your .env file."
        )

    return genai.Client(api_key=api_key)


def check_gemini_configuration() -> Tuple[bool, str]:
    """
    Verifies the Gemini environment setup without exposing the API key:
    1. Checks if GEMINI_API_KEY is configured.
    2. Verifies the client can initialize.
    3. Confirms the configured model name.
    """
    api_key = get_gemini_api_key()
    if not api_key:
        return (
            False,
            "GEMINI_API_KEY is missing. Please paste your key into the .env file (or Vercel Environment Variables).",
        )

    model = get_gemini_model()
    try:
        client = genai.Client(api_key=api_key)
        if not hasattr(client, "models"):
            return False, "Google GenAI client failed to initialize properly."
        return True, f"Google Gemini configured successfully with model '{model}'."
    except Exception as e:
        logger.error(f"Gemini configuration diagnostic error: {type(e).__name__}")
        return False, f"Failed to initialize Gemini client: {type(e).__name__}"
