from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import (
    EligibleProgrammesRequest,
    EligibleProgrammesResponse,
    ProgrammeDetailResponse,
    ProgrammeSummaryResponse,
)
from app.services.api_facade import (
    evaluate_degree_programmes,
    get_degree_programme_detail,
    list_degree_programmes,
    list_diploma_blocks,
)


router = APIRouter(prefix="/api/programmes", tags=["programmes"])


@router.get("/degree", response_model=list[ProgrammeSummaryResponse])
def degree_programmes(
    limit: int = Query(100, ge=1, le=500),
    query: str | None = None,
) -> list[dict]:
    return list_degree_programmes(limit=limit, query=query)


@router.get("/diploma", response_model=list[ProgrammeSummaryResponse])
def diploma_programmes(
    limit: int = Query(100, ge=1, le=500),
    query: str | None = None,
) -> list[dict]:
    return list_diploma_blocks(limit=limit, query=query)


@router.get("/degree/{programme_code}", response_model=ProgrammeDetailResponse)
def degree_programme_detail(programme_code: str) -> dict:
    detail = get_degree_programme_detail(programme_code)
    if detail is None:
        raise HTTPException(status_code=404, detail="Programme not found")
    return detail


@router.post("/eligible", response_model=EligibleProgrammesResponse)
def eligible_programmes(payload: EligibleProgrammesRequest) -> dict:
    if payload.level == "diploma":
        raise HTTPException(
            status_code=501,
            detail="Diploma eligibility needs parsed diploma requirement rules; listing is available at /api/programmes/diploma.",
        )
    if payload.level == "all":
        raise HTTPException(
            status_code=501,
            detail="Combined degree/diploma eligibility will be added after diploma rules are normalized.",
        )
    try:
        return evaluate_degree_programmes(
            payload.grades,
            limit=payload.limit,
            include_not_eligible=payload.include_not_eligible,
            mean_grade=payload.mean_grade,
            query=payload.query,
            status=payload.status,
            institution=payload.institution,
            trend=payload.trend,
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
