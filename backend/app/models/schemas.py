from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class GradeInput(BaseModel):
    grades: dict[str, str] = Field(..., description="KCSE subject code or alias mapped to grade")


class SubjectResponse(BaseModel):
    code: str
    name: str
    group: str
    aliases: list[str]


class BestSubjectResponse(BaseModel):
    code: str
    grade: str
    points: int


class AcademicProfileResponse(BaseModel):
    aggregate_points: int
    mean_grade_band: str
    best_7_subjects: list[BestSubjectResponse]


class RequirementAlternativeResponse(BaseModel):
    code: str
    name: str
    minimum_grade: str


class RequirementGroupResponse(BaseModel):
    alternatives: list[RequirementAlternativeResponse]


class ProgrammeSummaryResponse(BaseModel):
    programme_code: str
    institution_name: str
    programme_name: str
    level: Literal["degree", "diploma"]
    category: str | None = None
    cutoff_2024: float | None = None
    cutoff_2023: float | None = None
    cutoff_2022: float | None = None
    cutoffs: dict[str, float | None] | None = None
    cutoff_trend: dict | None = None
    requirements: list[RequirementGroupResponse] = Field(default_factory=list)
    source_page: int | None = None
    confidence: str


class ProgrammeEligibilityResponse(ProgrammeSummaryResponse):
    status: str
    reasons: list[str]
    explanation: str
    cluster_score: float | None = None
    raw_cluster_points: int | None = None
    aggregate_points: int | None = None
    subjects_used: list[str] = Field(default_factory=list)


class EligibleProgrammesRequest(GradeInput):
    level: Literal["degree", "diploma", "all"] = "degree"
    limit: int = Field(50, ge=1, le=500)
    include_not_eligible: bool = False
    mean_grade: str | None = None
    query: str | None = None
    status: Literal["all", "eligible", "borderline", "stretch", "not_eligible", "unknown", "eligible_requirements_only"] = "all"
    institution: str | None = None
    trend: Literal["all", "rising", "falling", "stable", "unknown"] = "all"


class ProgrammeDetailResponse(ProgrammeSummaryResponse):
    raw_requirement_text: str | None = None
    raw_text: str | None = None
    warnings: list[str] = Field(default_factory=list)


class EligibleProgrammesResponse(BaseModel):
    academic_profile: AcademicProfileResponse
    results: list[ProgrammeEligibilityResponse]
    total_considered: int
    total_returned: int


class BasketRecommendRequest(GradeInput):
    programme_codes: list[str] = Field(..., min_length=1, max_length=20)
    mean_grade: str | None = None


class BasketSlotResponse(BaseModel):
    slot: Literal["stretch", "competitive", "realistic", "safety"]
    programme: ProgrammeEligibilityResponse | None = None
    rationale: str


class BasketRecommendationResponse(BaseModel):
    academic_profile: AcademicProfileResponse
    slots: list[BasketSlotResponse]
    risk_level: Literal["low", "balanced", "high", "incomplete"]
    warnings: list[str] = Field(default_factory=list)
    selected_count: int


class AssessmentScoreRequest(BaseModel):
    answers: dict[str, str]


class TraitScoreResponse(BaseModel):
    trait: str
    score: int


class CareerProfileResponse(BaseModel):
    id: str
    title: str
    description: str
    market_signal: str
    related_keywords: list[str]
    fit: dict[str, int]


class CareerMatchResponse(BaseModel):
    career: CareerProfileResponse
    score: int
    fit_reasons: list[str]


class AssessmentScoreResponse(BaseModel):
    traits: dict[str, int]
    top_traits: list[TraitScoreResponse]
    answer_labels: dict[str, str]
    structured_profile: dict[str, list[str]]
    career_matches: list[CareerMatchResponse]
    recommended_programmes: list[ProgrammeSummaryResponse]


class GuidanceGenerateRequest(GradeInput):
    assessment_answers: dict[str, str] = Field(default_factory=dict)
    basket_programme_codes: list[str] = Field(default_factory=list, max_length=20)
    mean_grade: str | None = None


class GuidanceRecommendationResponse(BaseModel):
    title: str
    programme_code: str | None = None
    institution_name: str | None = None
    fit: str
    risk: str
    action: str


class GuidanceCareerPathResponse(BaseModel):
    title: str
    why_it_fits: str
    market_signal: str
    related_programmes: list[str] = Field(default_factory=list)


class GuidanceResponse(BaseModel):
    provider: str
    academic_profile: AcademicProfileResponse
    career_profile: AssessmentScoreResponse
    basket_strategy: BasketRecommendationResponse | None = None
    summary: str
    top_recommendations: list[GuidanceRecommendationResponse]
    career_paths: list[GuidanceCareerPathResponse]
    basket_advice: list[str]
    warnings: list[str] = Field(default_factory=list)
    next_steps: list[str]
