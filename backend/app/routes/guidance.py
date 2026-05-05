from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.agents.orchestrator import generate_guidance
from app.models.schemas import GuidanceGenerateRequest, GuidanceResponse


router = APIRouter(prefix="/api/guidance", tags=["guidance"])


@router.post("/generate", response_model=GuidanceResponse)
def guidance_report(payload: GuidanceGenerateRequest) -> dict:
    try:
        return generate_guidance(
            payload.grades,
            payload.assessment_answers,
            payload.basket_programme_codes,
            mean_grade=payload.mean_grade,
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
