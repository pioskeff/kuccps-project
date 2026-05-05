import unittest

from app.services.api_facade import evaluate_degree_programmes, recommend_basket
from app.services.basket_strategy import build_basket_strategy, programme_strategy_score


SAMPLE_GRADES = {
    "101": "A-",
    "102": "B+",
    "121": "A",
    "231": "B",
    "232": "A",
    "233": "B+",
    "312": "C+",
}


class BasketStrategyTests(unittest.TestCase):
    def test_strategy_score_orders_eligible_programmes(self):
        safety = {"programme_code": "A", "status": "eligible_requirements_only", "cutoff_2024": 24}
        stretch = {"programme_code": "B", "status": "stretch", "cutoff_2024": 43}
        self.assertGreater(programme_strategy_score(safety), programme_strategy_score(stretch))

    def test_build_basket_strategy_returns_four_slots(self):
        programmes = [
            {"programme_code": "A", "programme_name": "A", "status": "stretch", "cutoff_trend": {"label": "stable"}},
            {"programme_code": "B", "programme_name": "B", "status": "borderline", "cutoff_trend": {"label": "stable"}},
            {"programme_code": "C", "programme_name": "C", "status": "eligible_requirements_only", "cutoff_2024": 35, "cutoff_trend": {"label": "stable"}},
            {"programme_code": "D", "programme_name": "D", "status": "eligible_requirements_only", "cutoff_2024": 22, "cutoff_trend": {"label": "falling"}},
        ]
        strategy = build_basket_strategy(programmes)
        self.assertEqual([slot["slot"] for slot in strategy["slots"]], ["stretch", "competitive", "realistic", "safety"])
        self.assertEqual(strategy["selected_count"], 4)
        self.assertIn(strategy["risk_level"], {"low", "balanced", "high", "incomplete"})

    def test_recommend_basket_uses_real_programme_codes(self):
        response = evaluate_degree_programmes(SAMPLE_GRADES, limit=8, query="architecture")
        codes = [programme["programme_code"] for programme in response["results"][:4]]
        recommendation = recommend_basket(SAMPLE_GRADES, codes)
        self.assertEqual(recommendation["selected_count"], len(set(codes)))
        self.assertEqual(len(recommendation["slots"]), 4)
        self.assertIn("academic_profile", recommendation)

    def test_recommend_basket_reports_missing_codes(self):
        recommendation = recommend_basket(SAMPLE_GRADES, ["1263102", "NOPE999"])
        self.assertTrue(any("NOPE999" in warning for warning in recommendation["warnings"]))


if __name__ == "__main__":
    unittest.main()
