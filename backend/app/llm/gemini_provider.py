from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

from .mock_provider import MockCounselorProvider


class GeminiCounselorProvider:
    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key
        self.model = model
        self.name = f"gemini:{model}"
        self._fallback = MockCounselorProvider()

    def generate_guidance(self, context: dict) -> dict:
        fallback = self._fallback.generate_guidance(context)
        try:
            prompt = _build_prompt(context, fallback)
            response = self._call_gemini(prompt)
            guidance = _parse_guidance(response)
            return _merge_with_fallback(guidance, fallback)
        except Exception as exc:
            fallback["warnings"] = [
                *fallback.get("warnings", []),
                f"Gemini provider was unavailable, so Njia used the local mock counselor instead. Reason: {exc}",
            ]
            return fallback

    def _call_gemini(self, prompt: str) -> str:
        params = urllib.parse.urlencode({"key": self.api_key})
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?{params}"
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.35,
                "topP": 0.9,
                "responseMimeType": "application/json",
            },
        }
        request = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Gemini HTTP {exc.code}: {detail[:220]}") from exc
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(part.get("text", "") for part in parts)


def _build_prompt(context: dict, fallback: dict) -> str:
    facts = {
        "academic_profile": context["academic_profile"],
        "career_profile": {
            "top_traits": context["career_profile"].get("top_traits", []),
            "structured_profile": context["career_profile"].get("structured_profile", {}),
            "career_matches": context["career_profile"].get("career_matches", [])[:3],
        },
        "basket_strategy": context.get("basket_strategy"),
        "eligible_programmes": context.get("eligible_programmes", [])[:8],
        "baseline_report": fallback,
    }
    return (
        "You are Njia, a warm but honest KUCCPS career counselor for Kenyan KCSE students. "
        "Use only the verified facts in the JSON below. Do not invent cutoffs, institutions, salaries, or eligibility. "
        "Return strict JSON with these keys: summary, top_recommendations, career_paths, basket_advice, warnings, next_steps. "
        "top_recommendations must be a list of objects with title, programme_code, institution_name, fit, risk, action. "
        "career_paths must be a list of objects with title, why_it_fits, market_signal, related_programmes. "
        "basket_advice, warnings, and next_steps must be lists of short strings. "
        "Keep the tone encouraging, practical, and Kenya-grounded for a Form 4 leaver.\n\n"
        f"VERIFIED_FACTS={json.dumps(facts, ensure_ascii=True)}"
    )


def _parse_guidance(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


def _merge_with_fallback(guidance: dict, fallback: dict) -> dict:
    merged = dict(fallback)
    for key in ("summary", "top_recommendations", "career_paths", "basket_advice", "warnings", "next_steps"):
        value = guidance.get(key)
        if value:
            merged[key] = value
    return merged
