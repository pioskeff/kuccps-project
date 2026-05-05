from __future__ import annotations

from typing import Protocol


class CounselorProvider(Protocol):
    name: str

    def generate_guidance(self, context: dict) -> dict:
        """Return a structured counselor report from verified Njia facts."""
