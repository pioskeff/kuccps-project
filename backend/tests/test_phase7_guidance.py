import unittest
from unittest.mock import patch

from app.agents.orchestrator import generate_guidance
from app.services.api_facade import evaluate_degree_programmes


SAMPLE_GRADES = {
    "101": "A-",
    "102": "B+",
    "121": "A",
    "231": "B",
    "232": "A",
    "233": "B+",
    "312": "C+",
    "451": "B",
}

SAMPLE_ANSWERS = {
    "thinking_style": "logic",
    "proud_task": "built",
    "school_pull": "tech",
    "workday": "deep_focus",
    "autonomy": "specialist",
    "feedback": "constant_feedback",
    "meaning": "family_income",
    "success": "best",
    "waste": "routine",
    "people_context": "systems",
    "place": "remote",
    "income_priority": "extreme",
    "risk_tolerance": "strategic",
    "kenya_problem": "infrastructure",
    "contribution_mode": "research",
    "life_design": "mobile",
    "core_fear": "unemployment",
}


class GuidanceAgentTests(unittest.TestCase):
    def test_guidance_generates_structured_report_without_paid_llm(self):
        programmes = evaluate_degree_programmes(SAMPLE_GRADES, limit=4, query="computer")["results"]
        codes = [programme["programme_code"] for programme in programmes[:4]]
        with patch.dict("os.environ", {"LLM_PROVIDER": "mock"}, clear=False):
            report = generate_guidance(SAMPLE_GRADES, SAMPLE_ANSWERS, codes)

        self.assertEqual(report["provider"], "mock")
        self.assertIn("academic_profile", report)
        self.assertIn("career_profile", report)
        self.assertGreater(len(report["top_recommendations"]), 0)
        self.assertGreater(len(report["career_paths"]), 0)
        self.assertGreater(len(report["next_steps"]), 0)
        self.assertIsNotNone(report["basket_strategy"])

    def test_guidance_handles_missing_basket(self):
        with patch.dict("os.environ", {"LLM_PROVIDER": "mock"}, clear=False):
            report = generate_guidance(SAMPLE_GRADES, SAMPLE_ANSWERS, [])
        self.assertEqual(report["provider"], "mock")
        self.assertIsNone(report["basket_strategy"])
        self.assertTrue(any("No basket" in warning for warning in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
