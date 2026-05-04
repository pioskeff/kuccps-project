import unittest

from app.services.api_facade import (
    build_academic_profile,
    evaluate_degree_programmes,
    get_subject_catalog,
    list_degree_programmes,
    list_diploma_blocks,
)


SAMPLE_GRADES = {
    "101": "A-",
    "102": "B+",
    "121": "A",
    "231": "B",
    "232": "A-",
    "233": "B+",
    "312": "C+",
    "451": "B",
}


class ApiFacadeTests(unittest.TestCase):
    def test_subject_catalog_contains_kcse_subjects(self):
        subjects = get_subject_catalog()
        self.assertGreaterEqual(len(subjects), 31)
        math = next(subject for subject in subjects if subject["code"] == "121")
        self.assertEqual(math["name"], "Mathematics Alternative A")
        self.assertIn("MAT A", math["aliases"])

    def test_academic_profile_response_shape(self):
        profile = build_academic_profile(SAMPLE_GRADES)
        self.assertEqual(profile["aggregate_points"], 72)
        self.assertEqual(profile["mean_grade_band"], "B+")
        self.assertEqual(len(profile["best_7_subjects"]), 7)
        self.assertEqual(profile["best_7_subjects"][0]["code"], "121")

    def test_list_degree_programmes_supports_query(self):
        programmes = list_degree_programmes(limit=5, query="architecture")
        self.assertGreater(len(programmes), 0)
        self.assertLessEqual(len(programmes), 5)
        self.assertTrue(all(programme["level"] == "degree" for programme in programmes))
        self.assertTrue(any("ARCHITECT" in programme["programme_name"] for programme in programmes))

    def test_list_diploma_programmes_supports_query(self):
        programmes = list_diploma_blocks(limit=10, query="computer")
        self.assertGreater(len(programmes), 0)
        self.assertLessEqual(len(programmes), 10)
        self.assertTrue(all(programme["level"] == "diploma" for programme in programmes))
        self.assertTrue(any("COMPUTER" in programme["programme_name"] for programme in programmes))

    def test_evaluate_degree_programmes_returns_academic_profile_and_results(self):
        response = evaluate_degree_programmes(SAMPLE_GRADES, limit=10, query="architecture")
        self.assertEqual(response["academic_profile"]["aggregate_points"], 72)
        self.assertGreater(response["total_considered"], 0)
        self.assertGreater(response["total_returned"], 0)
        first = response["results"][0]
        self.assertIn("status", first)
        self.assertIn("requirements", first)
        self.assertIn(first["status"], {"eligible", "borderline", "stretch", "not_eligible", "unknown", "eligible_requirements_only"})

    def test_evaluate_degree_programmes_can_include_not_eligible(self):
        weak_grades = {
            "101": "D",
            "102": "D",
            "121": "D",
            "231": "D",
            "232": "D",
            "233": "D",
            "312": "D",
        }
        response = evaluate_degree_programmes(
            weak_grades,
            limit=5,
            query="medicine",
            include_not_eligible=True,
            mean_grade="D",
        )
        self.assertGreater(response["total_returned"], 0)
        self.assertTrue(any(result["status"] == "not_eligible" for result in response["results"]))


if __name__ == "__main__":
    unittest.main()
