from __future__ import annotations

import os

from .mock_provider import MockCounselorProvider


def get_counselor_provider():
    provider = os.getenv("LLM_PROVIDER", "mock").strip().lower()
    if provider != "mock":
        # Phase 7 keeps development free. Cloud/local providers can be added behind
        # this factory without changing the agent or API contract.
        return MockCounselorProvider()
    return MockCounselorProvider()
