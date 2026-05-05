from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routes.academic import router as academic_router
from app.routes.assessment import router as assessment_router
from app.routes.basket import router as basket_router
from app.routes.guidance import router as guidance_router
from app.routes.programmes import router as programmes_router
from app.routes.subjects import router as subjects_router


settings = get_settings()

app = FastAPI(
    title="Njia API",
    description="KUCCPS-style eligibility and guidance API for Kenyan KCSE students.",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    current = get_settings()
    return {
        "status": "ok",
        "service": "njia-api",
        "version": current.app_version,
        "llm_provider": current.llm_provider,
        "gemini_configured": current.gemini_configured,
    }


@app.get("/api/config/public")
def public_config() -> dict:
    current = get_settings()
    return {
        "service": "njia-api",
        "version": current.app_version,
        "llm_provider": current.llm_provider,
        "gemini_model": current.gemini_model if current.llm_provider == "gemini" else None,
        "gemini_configured": current.gemini_configured,
    }


app.include_router(subjects_router)
app.include_router(academic_router)
app.include_router(programmes_router)
app.include_router(basket_router)
app.include_router(assessment_router)
app.include_router(guidance_router)
