from __future__ import annotations

from app.llm.factory import get_counselor_provider
from app.services.api_facade import build_academic_profile, evaluate_degree_programmes, recommend_basket
from app.services.assessment import score_assessment


def generate_guidance(
    grades: dict[str, str],
    assessment_answers: dict[str, str],
    basket_programme_codes: list[str],
    *,
    mean_grade: str | None = None,
) -> dict:
    academic_profile = build_academic_profile(grades)
    career_profile = score_assessment(assessment_answers)
    basket_strategy = None
    warnings = []

    if basket_programme_codes:
        basket_strategy = recommend_basket(grades, basket_programme_codes, mean_grade=mean_grade)
    else:
        warnings.append("No basket programmes were provided; advice is based on eligible options and career fit only.")

    eligible = evaluate_degree_programmes(
        grades,
        limit=12,
        include_not_eligible=False,
        mean_grade=mean_grade or academic_profile["mean_grade_band"],
        status="all",
    )["results"]

    context = {
        "academic_profile": academic_profile,
        "career_profile": career_profile,
        "basket_strategy": basket_strategy,
        "eligible_programmes": eligible,
        "warnings": warnings,
    }
    provider = get_counselor_provider()
    guidance = provider.generate_guidance(context)
    return {
        "provider": provider.name,
        "academic_profile": academic_profile,
        "career_profile": career_profile,
        "basket_strategy": basket_strategy,
        **guidance,
    }
