import unittest

from app.services.assessment import get_assessment_questions, score_assessment


class AssessmentTests(unittest.TestCase):
    def test_questions_have_options_and_traits(self):
        questions = get_assessment_questions()
        self.assertEqual(len(questions), 17)
        self.assertTrue(all(question["options"] for question in questions))
        self.assertTrue(all("traits" in option for question in questions for option in question["options"]))
        self.assertTrue(all("dimension" in question for question in questions))

    def test_score_assessment_returns_career_matches(self):
        answers = {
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
        result = score_assessment(answers)
        self.assertIn("analysis", result["traits"])
        self.assertIn("natural_strengths", result["structured_profile"])
        self.assertGreater(len(result["career_matches"]), 0)
        self.assertGreater(len(result["recommended_programmes"]), 0)
        self.assertEqual(result["career_matches"][0]["career"]["id"], "software-engineering")

    def test_healthcare_profile_can_win(self):
        answers = {
            "thinking_style": "people",
            "proud_task": "supported",
            "school_pull": "lab",
            "workday": "variety",
            "autonomy": "clear_rules",
            "feedback": "quick_impact",
            "meaning": "community_problem",
            "success": "community_change",
            "waste": "disconnected",
            "people_context": "clients",
            "place": "hands_on_site",
            "income_priority": "balanced",
            "risk_tolerance": "safer",
            "kenya_problem": "health",
            "contribution_mode": "frontline",
            "life_design": "settled",
            "core_fear": "meaningless",
        }
        result = score_assessment(answers)
        self.assertEqual(result["career_matches"][0]["career"]["id"], "healthcare")


if __name__ == "__main__":
    unittest.main()
