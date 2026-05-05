from __future__ import annotations

from fastapi import APIRouter

from app.models.schemas import AssessmentScoreRequest, AssessmentScoreResponse
from app.services.assessment import get_assessment_questions, score_assessment


router = APIRouter(prefix="/api/assessment", tags=["assessment"])


@router.get("/questions")
def assessment_questions() -> list[dict]:
    return get_assessment_questions()


@router.post("/score", response_model=AssessmentScoreResponse)
def assessment_score(payload: AssessmentScoreRequest) -> dict:
    return score_assessment(payload.answers)
