import unittest

from app.services.api_facade import (
    evaluate_degree_programmes,
    get_degree_programme_detail,
    list_degree_programmes,
)
from app.services.cutoffs import cutoff_trend


SAMPLE_GRADES = {
    "101": "A-",
    "102": "B+",
    "121": "A",
    "231": "B",
    "232": "A",
    "233": "B+",
    "312": "C+",
}


class CutoffTrendTests(unittest.TestCase):
    def test_cutoff_trend_labels(self):
        self.assertEqual(cutoff_trend(43.5, 41.0)["direction"], "rising")
        self.assertEqual(cutoff_trend(38.0, 40.0)["direction"], "falling")
        self.assertEqual(cutoff_trend(39.2, 39.8)["direction"], "stable")
        self.assertEqual(cutoff_trend(None, 39.8)["direction"], "unknown")


class ProgrammeIntelligenceTests(unittest.TestCase):
    def test_degree_summary_includes_cutoff_trend(self):
        rows = list_degree_programmes(limit=10, query="architecture")
        self.assertGreater(len(rows), 0)
        self.assertIn("cutoff_trend", rows[0])
        self.assertIn(rows[0]["cutoff_trend"]["direction"], {"rising", "falling", "stable", "unknown"})

    def test_degree_detail_exposes_raw_source_context(self):
        detail = get_degree_programme_detail("1263102")
        self.assertIsNotNone(detail)
        self.assertEqual(detail["programme_code"], "1263102")
        self.assertIn("UNIVERSITY OF NAIROBI", detail["institution_name"])
        self.assertIn("raw_text", detail)
        self.assertIn("warnings", detail)

    def test_eligibility_filters_by_institution_and_trend(self):
        response = evaluate_degree_programmes(
            SAMPLE_GRADES,
            limit=20,
            query="architecture",
            institution="Nairobi",
            trend="stable",
        )
        self.assertGreater(response["total_considered"], 0)
        self.assertGreater(response["total_returned"], 0)
        self.assertTrue(all("NAIROBI" in item["institution_name"] for item in response["results"]))
        self.assertTrue(all(item["cutoff_trend"]["direction"] == "stable" for item in response["results"]))

    def test_eligibility_status_filter(self):
        response = evaluate_degree_programmes(
            SAMPLE_GRADES,
            limit=20,
            query="architecture",
            status="eligible_requirements_only",
        )
        self.assertGreater(response["total_returned"], 0)
        self.assertTrue(all(item["status"] == "eligible_requirements_only" for item in response["results"]))
        self.assertTrue(all(item["explanation"] for item in response["results"]))


if __name__ == "__main__":
    unittest.main()
