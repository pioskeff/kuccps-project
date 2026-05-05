import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.llm.factory import get_counselor_provider
from app.llm.gemini_provider import GeminiCounselorProvider


class GeminiProviderTests(unittest.TestCase):
    def test_factory_uses_gemini_when_env_key_exists(self):
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "gemini",
                "GEMINI_API_KEY": "test-key",
                "GEMINI_MODEL": "gemini-2.5-flash-lite",
            },
            clear=False,
        ):
            provider = get_counselor_provider()
        self.assertIsInstance(provider, GeminiCounselorProvider)
        self.assertEqual(provider.model, "gemini-2.5-flash-lite")

    def test_gemini_merges_json_response_with_fallback_shape(self):
        provider = GeminiCounselorProvider(api_key="test-key", model="gemini-test")
        context = {
            "academic_profile": {"mean_grade_band": "B+", "aggregate_points": 72, "best_7_subjects": []},
            "career_profile": {
                "top_traits": [{"trait": "analysis", "score": 10}],
                "structured_profile": {},
                "career_matches": [
                    {
                        "career": {
                            "id": "software",
                            "title": "Software Engineering",
                            "description": "Builds systems.",
                            "market_signal": "Demand is rising.",
                            "related_keywords": ["computer"],
                            "fit": {},
                        },
                        "score": 10,
                        "fit_reasons": ["Your analysis signal matches this path."],
                    }
                ],
                "traits": {},
                "answer_labels": {},
                "recommended_programmes": [],
            },
            "basket_strategy": None,
            "eligible_programmes": [],
            "warnings": [],
        }
        fake_response = {
            "summary": "Gemini summary",
            "warnings": ["Use verified KUCCPS data."],
        }
        with patch.object(provider, "_call_gemini", return_value=json.dumps(fake_response)):
            guidance = provider.generate_guidance(context)
        self.assertEqual(guidance["summary"], "Gemini summary")
        self.assertIn("top_recommendations", guidance)
        self.assertEqual(guidance["warnings"], ["Use verified KUCCPS data."])


if __name__ == "__main__":
    unittest.main()
