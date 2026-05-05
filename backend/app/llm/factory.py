from __future__ import annotations

import os
from pathlib import Path

from .gemini_provider import GeminiCounselorProvider
from .mock_provider import MockCounselorProvider


def get_counselor_provider():
    _load_local_env()
    provider = os.getenv("LLM_PROVIDER", "mock").strip().lower()
    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite").strip()
        if api_key:
            return GeminiCounselorProvider(api_key=api_key, model=model)
    return MockCounselorProvider()


def _load_local_env() -> None:
    root = Path(__file__).resolve().parents[3]
    for env_path in (root / ".env", root / "backend" / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
