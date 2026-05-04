from __future__ import annotations

from .subjects import normalize_subject_code


GRADE_POINTS: dict[str, int] = {
    "A": 12,
    "A-": 11,
    "B+": 10,
    "B": 9,
    "B-": 8,
    "C+": 7,
    "C": 6,
    "C-": 5,
    "D+": 4,
    "D": 3,
    "D-": 2,
    "E": 1,
}

POINTS_GRADE_DESC = tuple(GRADE_POINTS.keys())
GRADE_RANK = {grade: points for grade, points in GRADE_POINTS.items()}


def normalize_grade(grade: str) -> str:
    normalized = grade.upper().strip().replace("MINUS", "-").replace("PLUS", "+")
    normalized = normalized.replace(" ", "")
    if normalized not in GRADE_POINTS:
        raise KeyError(f"Unknown KCSE grade: {grade}")
    return normalized


def grade_points(grade: str) -> int:
    return GRADE_POINTS[normalize_grade(grade)]


def grade_meets_minimum(actual_grade: str, minimum_grade: str) -> bool:
    return grade_points(actual_grade) >= grade_points(minimum_grade)


def normalize_grades(grades: dict[str, str]) -> dict[str, str]:
    normalized = {}
    for subject, grade in grades.items():
        normalized[normalize_subject_code(subject)] = normalize_grade(grade)
    return normalized


def best_subjects_by_points(grades: dict[str, str], limit: int = 7) -> list[tuple[str, str, int]]:
    normalized = normalize_grades(grades)
    ranked = sorted(
        ((code, grade, grade_points(grade)) for code, grade in normalized.items()),
        key=lambda item: (-item[2], item[0]),
    )
    return ranked[:limit]


def best_7_aggregate_points(grades: dict[str, str]) -> int:
    best = best_subjects_by_points(grades, 7)
    if len(best) < 7:
        raise ValueError("At least 7 subjects are required to calculate aggregate points")
    return sum(points for _code, _grade, points in best)


def mean_grade_band(grades: dict[str, str]) -> str:
    points = best_7_aggregate_points(grades)
    if points >= 81:
        return "A"
    if points >= 74:
        return "A-"
    if points >= 67:
        return "B+"
    if points >= 60:
        return "B"
    if points >= 53:
        return "B-"
    if points >= 46:
        return "C+"
    if points >= 39:
        return "C"
    if points >= 32:
        return "C-"
    if points >= 25:
        return "D+"
    if points >= 18:
        return "D"
    if points >= 11:
        return "D-"
    return "E"
