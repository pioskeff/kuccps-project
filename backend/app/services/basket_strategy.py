from __future__ import annotations

from dataclasses import dataclass


SLOT_ORDER = ("stretch", "competitive", "realistic", "safety")


@dataclass(frozen=True)
class BasketCandidate:
    programme: dict
    score: int


def programme_strategy_score(programme: dict) -> int:
    status = programme.get("status")
    if status == "stretch":
        return 10
    if status == "borderline":
        return 30
    if status == "eligible":
        cluster_score = programme.get("cluster_score")
        cutoff = programme.get("cutoff_2024") or programme.get("cutoff_2023") or programme.get("cutoff_2022")
        if cluster_score is not None and cutoff is not None:
            margin = cluster_score - cutoff
            if margin < 3:
                return 45
            if margin < 7:
                return 65
            return 85
        return 65
    if status == "eligible_requirements_only":
        cutoff = programme.get("cutoff_2024") or programme.get("cutoff_2023") or programme.get("cutoff_2022")
        if cutoff is None:
            return 55
        if cutoff >= 40:
            return 45
        if cutoff >= 32:
            return 65
        return 80
    if status == "unknown":
        return 50
    return 0


def build_basket_strategy(programmes: list[dict]) -> dict:
    unique = {}
    for programme in programmes:
        unique[programme["programme_code"]] = programme

    candidates = [
        BasketCandidate(programme=programme, score=programme_strategy_score(programme))
        for programme in unique.values()
        if programme.get("status") != "not_eligible"
    ]
    candidates.sort(key=lambda item: (item.score, item.programme.get("cutoff_2024") or 0), reverse=True)

    used_codes: set[str] = set()
    slots = [
        _choose_slot("stretch", candidates, used_codes, upper=45),
        _choose_slot("competitive", candidates, used_codes, lower=35, upper=70),
        _choose_slot("realistic", candidates, used_codes, lower=60, upper=86),
        _choose_slot("safety", candidates, used_codes, lower=75),
    ]

    warnings = []
    if len(unique) < 4:
        warnings.append("Add at least 4 programmes for a complete KUCCPS-style basket.")
    if any(slot["programme"] is None for slot in slots):
        warnings.append("The selected programmes do not cover all risk bands yet.")
    if not any(slot["slot"] == "safety" and slot["programme"] for slot in slots):
        warnings.append("Add a safer option with lower cutoffs or stronger eligibility.")

    filled = sum(1 for slot in slots if slot["programme"] is not None)
    risky = sum(1 for slot in slots if slot["programme"] and programme_strategy_score(slot["programme"]) < 50)
    safe = sum(1 for slot in slots if slot["programme"] and programme_strategy_score(slot["programme"]) >= 75)
    if filled < 4:
        risk_level = "incomplete"
    elif risky >= 3:
        risk_level = "high"
    elif safe >= 3:
        risk_level = "low"
    else:
        risk_level = "balanced"

    return {
        "slots": slots,
        "risk_level": risk_level,
        "warnings": warnings,
        "selected_count": len(unique),
    }


def _choose_slot(
    slot: str,
    candidates: list[BasketCandidate],
    used_codes: set[str],
    lower: int | None = None,
    upper: int | None = None,
) -> dict:
    matching = [
        candidate
        for candidate in candidates
        if candidate.programme["programme_code"] not in used_codes
        and (lower is None or candidate.score >= lower)
        and (upper is None or candidate.score < upper)
    ]
    if not matching:
        return {"slot": slot, "programme": None, "rationale": _empty_rationale(slot)}

    if slot in {"stretch", "competitive"}:
        selected = matching[-1]
    else:
        selected = matching[0]
    used_codes.add(selected.programme["programme_code"])
    return {"slot": slot, "programme": selected.programme, "rationale": _rationale(slot, selected.programme)}


def _rationale(slot: str, programme: dict) -> str:
    name = programme["programme_name"]
    status = programme.get("status", "").replace("_", " ")
    trend = (programme.get("cutoff_trend") or {}).get("label", "trend unknown")
    if slot == "stretch":
        return f"{name} is an ambitious pick based on its {status} status and {trend}."
    if slot == "competitive":
        return f"{name} is competitive enough to keep upside without making the whole basket too risky."
    if slot == "realistic":
        return f"{name} looks like a practical middle choice from your selected programmes."
    return f"{name} gives the basket a safer anchor."


def _empty_rationale(slot: str) -> str:
    if slot == "stretch":
        return "Add one ambitious programme to keep your options open."
    if slot == "competitive":
        return "Add a competitive programme that is close to your profile."
    if slot == "realistic":
        return "Add a realistic programme where your profile is comfortably aligned."
    return "Add a safety programme with lower cutoffs or stronger eligibility."
