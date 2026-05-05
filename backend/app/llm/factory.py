from __future__ import annotations

import os

from app.config import load_local_env

from .gemini_provider import GeminiCounselorProvider
from .mock_provider import MockCounselorProvider


def get_counselor_provider():
    load_local_env()
    provider = os.getenv("LLM_PROVIDER", "mock").strip().lower()
    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite").strip()
        if api_key:
            return GeminiCounselorProvider(api_key=api_key, model=model)
    return MockCounselorProvider()
