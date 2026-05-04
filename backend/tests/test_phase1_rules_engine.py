import unittest
import json
from pathlib import Path

from app.services.cluster import (
    best_cluster_score_for_requirements,
    calculate_fixed_cluster_score,
    weighted_cluster_score,
)
from app.services.eligibility import classify_by_cutoff, evaluate_degree_programme
from app.services.grades import (
    best_7_aggregate_points,
    best_subjects_by_points,
    grade_meets_minimum,
    grade_points,
    mean_grade_band,
)
from app.services.requirements import (
    from_extracted_subject_requirements,
    parse_pdf_requirement_text,
    requirements_are_met,
)
from app.services.subjects import normalize_subject_code, subject_name


class GradeTests(unittest.TestCase):
    def test_grade_points(self):
        self.assertEqual(grade_points("A"), 12)
        self.assertEqual(grade_points("c+"), 7)
        self.assertTrue(grade_meets_minimum("B-", "C+"))
        self.assertFalse(grade_meets_minimum("C", "C+"))

    def test_best_7_aggregate_ignores_extra_subjects(self):
        grades = {
            "101": "B+",
            "102": "B",
            "121": "A",
            "231": "C+",
            "232": "B-",
            "233": "A-",
            "312": "C",
            "451": "D",
            "565": "A",
        }
        self.assertEqual(best_7_aggregate_points(grades), 69)
        best_codes = [code for code, _grade, _points in best_subjects_by_points(grades)]
        self.assertNotIn("451", best_codes)
        self.assertNotIn("312", best_codes)
        self.assertEqual(mean_grade_band(grades), "B+")


class SubjectTests(unittest.TestCase):
    def test_subject_aliases(self):
        self.assertEqual(normalize_subject_code("MAT A"), "121")
        self.assertEqual(normalize_subject_code("CMP"), "451")
        self.assertEqual(subject_name("565"), "Business Studies")


class RequirementTests(unittest.TestCase):
    def test_parse_pdf_requirement_text(self):
        requirements = parse_pdf_requirement_text(
            "MAT A(121):C+ PHY(232):C+ ENG(101)/KIS(102):C+ CHE(233):C"
        )
        self.assertEqual(len(requirements), 4)
        self.assertEqual(requirements[2].alternatives[0].code, "101")
        self.assertEqual(requirements[2].alternatives[1].code, "102")
        self.assertEqual(requirements[2].alternatives[0].minimum_grade, "C+")

    def test_requirement_matching_with_alternatives(self):
        requirements = parse_pdf_requirement_text("ENG(101)/KIS(102):C+ MAT A(121):C+")
        self.assertTrue(requirements_are_met({"101": "B", "121": "A-"}, requirements))
        self.assertFalse(requirements_are_met({"101": "C", "121": "A-"}, requirements))


class ClusterTests(unittest.TestCase):
    def test_weighted_formula_known_example(self):
        self.assertEqual(weighted_cluster_score(45, 60), 39.279)

    def test_fixed_cluster_score_uses_best_7_aggregate(self):
        grades = {
            "101": "A",
            "102": "B",
            "121": "A",
            "231": "B+",
            "232": "A-",
            "233": "A",
            "312": "C",
            "451": "D",
        }
        score = calculate_fixed_cluster_score(grades, ["121", "232", "233", "101"])
        self.assertEqual(score.raw_cluster_points, 47)
        self.assertEqual(score.aggregate_points, 72)
        self.assertEqual(score.subjects_used, ("121", "232", "233", "101"))

    def test_best_cluster_score_for_four_requirement_groups(self):
        requirements = parse_pdf_requirement_text(
            "BIO(231)/AGR(443):C+ CHE(233):C MAT A(121)/PHY(232):C ENG(101)/KIS(102):C"
        )
        grades = {
            "101": "B",
            "102": "A",
            "121": "B+",
            "231": "B",
            "232": "A",
            "233": "C+",
            "443": "A-",
            "312": "C",
        }
        score = best_cluster_score_for_requirements(grades, requirements)
        self.assertIsNotNone(score)
        self.assertEqual(score.subjects_used, ("443", "233", "232", "102"))

    def test_no_cluster_score_for_incomplete_cluster_requirements(self):
        requirements = parse_pdf_requirement_text("MAT A(121):C+")
        score = best_cluster_score_for_requirements({"121": "A", "101": "A", "102": "A", "231": "A", "232": "A", "233": "A", "312": "A"}, requirements)
        self.assertIsNone(score)


class EligibilityTests(unittest.TestCase):
    def test_cutoff_classification(self):
        self.assertEqual(classify_by_cutoff(40.0, 39.5), "eligible")
        self.assertEqual(classify_by_cutoff(37.0, 39.5), "borderline")
        self.assertEqual(classify_by_cutoff(34.0, 39.5), "stretch")
        self.assertEqual(classify_by_cutoff(30.0, 39.5), "not_eligible")

    def test_degree_eligibility(self):
        requirements = parse_pdf_requirement_text(
            "MAT A(121):C+ PHY(232):C+ CHE(233):C+ ENG(101)/KIS(102):C+"
        )
        grades = {
            "101": "B+",
            "102": "B",
            "121": "A",
            "231": "B",
            "232": "A-",
            "233": "B+",
            "312": "C+",
        }
        result = evaluate_degree_programme(grades, requirements, cutoff=38.0, mean_grade="B+")
        self.assertEqual(result.status, "eligible")
        self.assertEqual(result.reasons, ())
        self.assertIsNotNone(result.cluster_score)

    def test_degree_eligibility_blocks_low_mean_grade(self):
        requirements = parse_pdf_requirement_text("MAT A(121):C+")
        grades = {"101": "B", "102": "B", "121": "A", "231": "B", "232": "B", "233": "B", "312": "B"}
        result = evaluate_degree_programme(grades, requirements, cutoff=None, mean_grade="C")
        self.assertEqual(result.status, "not_eligible")
        self.assertIn("Mean grade below C+", result.reasons)


class Phase0DataIntegrationTests(unittest.TestCase):
    def test_rules_engine_consumes_extracted_degree_requirements(self):
        root = Path(__file__).resolve().parents[2]
        rows = json.loads((root / "data" / "extracted" / "degree_programmes_2025.json").read_text(encoding="utf-8"))
        architecture = next(row for row in rows if row["programme_code"] == "1263102")
        requirements = from_extracted_subject_requirements(architecture["subject_requirements"])

        grades = {
            "101": "A-",
            "102": "B",
            "121": "A",
            "231": "B",
            "232": "A-",
            "233": "B+",
            "312": "C+",
        }
        self.assertTrue(requirements_are_met(grades, requirements))
        result = evaluate_degree_programme(
            grades,
            requirements,
            cutoff=architecture["cutoff_2023"],
            mean_grade="B+",
        )
        self.assertIn(result.status, {"eligible_requirements_only", "unknown"})
        self.assertIsNone(result.cluster_score)


if __name__ == "__main__":
    unittest.main()
