from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_ALLOWED_ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173")


@dataclass(frozen=True)
class Settings:
    app_version: str
    allowed_origins: list[str]
    llm_provider: str
    gemini_model: str
    gemini_configured: bool


def load_local_env() -> None:
    if os.getenv("NJIA_SKIP_DOTENV") == "1":
        return
    root = Path(__file__).resolve().parents[2]
    for env_path in (root / ".env", root / "backend" / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_settings() -> Settings:
    load_local_env()
    return Settings(
        app_version=os.getenv("NJIA_VERSION", "0.3.0"),
        allowed_origins=_csv_env("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS),
        llm_provider=os.getenv("LLM_PROVIDER", "mock").strip().lower(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite").strip(),
        gemini_configured=bool(os.getenv("GEMINI_API_KEY", "").strip()),
    )


def _csv_env(name: str, default: tuple[str, ...]) -> list[str]:
    raw = os.getenv(name)
    if not raw:
        return list(default)
    values = [value.strip() for value in raw.split(",") if value.strip()]
    return values or list(default)
