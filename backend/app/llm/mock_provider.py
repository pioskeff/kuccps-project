from __future__ import annotations


class MockCounselorProvider:
    name = "mock"

    def generate_guidance(self, context: dict) -> dict:
        academic = context["academic_profile"]
        career_profile = context["career_profile"]
        basket_strategy = context.get("basket_strategy")
        eligible_programmes = context.get("eligible_programmes", [])

        mean_grade = academic["mean_grade_band"]
        aggregate = academic["aggregate_points"]
        top_traits = [item["trait"].replace("_", " ") for item in career_profile["top_traits"][:3]]
        trait_text = ", ".join(top_traits) if top_traits else "your current assessment pattern"

        recommendations = []
        for programme in _rank_programmes(basket_strategy, eligible_programmes)[:5]:
            recommendations.append(
                {
                    "title": programme["programme_name"],
                    "programme_code": programme["programme_code"],
                    "institution_name": programme["institution_name"],
                    "fit": _fit_line(programme, career_profile),
                    "risk": _risk_line(programme),
                    "action": _action_line(programme),
                }
            )

        career_paths = []
        for match in career_profile["career_matches"][:3]:
            career = match["career"]
            career_paths.append(
                {
                    "title": career["title"],
                    "why_it_fits": _career_fit_line(match),
                    "market_signal": career["market_signal"],
                    "related_programmes": career.get("related_keywords", [])[:5],
                }
            )

        basket_advice = _basket_advice(basket_strategy)
        warnings = _warnings(context, recommendations, basket_strategy)

        return {
            "summary": (
                f"Your current profile is {mean_grade} with {aggregate} best-7 points. "
                f"The strongest career signals showing up are {trait_text}. "
                "I would treat the guidance below as a KUCCPS strategy conversation: combine academic eligibility, fit, and risk."
            ),
            "top_recommendations": recommendations,
            "career_paths": career_paths,
            "basket_advice": basket_advice,
            "warnings": warnings,
            "next_steps": _next_steps(recommendations, basket_strategy),
        }


def _rank_programmes(basket_strategy: dict | None, eligible_programmes: list[dict]) -> list[dict]:
    ranked = []
    seen = set()
    if basket_strategy:
        slot_order = {"realistic": 0, "competitive": 1, "safety": 2, "stretch": 3}
        slots = sorted(basket_strategy["slots"], key=lambda slot: slot_order.get(slot["slot"], 99))
        for slot in slots:
            programme = slot.get("programme")
            if programme and programme["programme_code"] not in seen:
                ranked.append(programme)
                seen.add(programme["programme_code"])

    for programme in eligible_programmes:
        if programme["programme_code"] not in seen:
            ranked.append(programme)
            seen.add(programme["programme_code"])
    return ranked


def _fit_line(programme: dict, career_profile: dict) -> str:
    programme_name = programme["programme_name"].title()
    top_career = career_profile["career_matches"][0]["career"]["title"] if career_profile["career_matches"] else "your career profile"
    return f"{programme_name} connects reasonably with your {top_career} direction and your assessment signals."


def _risk_line(programme: dict) -> str:
    status = programme.get("status", "unknown")
    cutoff = programme.get("cutoff_2024") or programme.get("cutoff_2023")
    score = programme.get("cluster_score")
    if status == "eligible":
        return f"Solid option: your cluster score {score:.3f} is above the latest cutoff {cutoff}." if score and cutoff else "Solid option based on the available requirements."
    if status == "borderline":
        return "Borderline: keep it, but pair it with safer choices."
    if status == "stretch":
        return "Stretch: ambitious, useful only if the rest of the basket is balanced."
    if status == "eligible_requirements_only":
        return "Requirements match, but cutoff comparison is incomplete for this row."
    return "Risk is unclear because the programme data is incomplete."


def _action_line(programme: dict) -> str:
    status = programme.get("status")
    if status == "stretch":
        return "Use it as slot 1 only, then protect yourself with realistic and safety choices."
    if status == "borderline":
        return "Use it as a competitive option and compare it against similar institutions."
    if status == "eligible":
        return "Shortlist it seriously and inspect the subject requirements before final submission."
    return "Verify the KUCCPS row manually before making it one of your final four choices."


def _career_fit_line(match: dict) -> str:
    reasons = match.get("fit_reasons", [])
    if reasons:
        return " ".join(reasons[:2])
    return "This path matches the strongest signals in your assessment profile."


def _basket_advice(basket_strategy: dict | None) -> list[str]:
    if not basket_strategy:
        return ["Save at least four programmes so Njia can separate stretch, competitive, realistic, and safety options."]
    advice = [f"Overall basket risk is {basket_strategy['risk_level']}."]
    for slot in basket_strategy["slots"]:
        programme = slot.get("programme")
        if programme:
            advice.append(f"{slot['slot'].title()}: {programme['programme_name']} at {programme['institution_name']}. {slot['rationale']}")
        else:
            advice.append(f"{slot['slot'].title()}: add a programme here before final KUCCPS selection.")
    return advice


def _warnings(context: dict, recommendations: list[dict], basket_strategy: dict | None) -> list[str]:
    warnings = list(context.get("warnings", []))
    if not context["career_profile"]["career_matches"]:
        warnings.append("Complete the full career assessment to improve the counselor's fit reasoning.")
    if not recommendations:
        warnings.append("No eligible degree recommendation was found from the current grade and basket data.")
    if basket_strategy:
        warnings.extend(basket_strategy.get("warnings", []))
    return list(dict.fromkeys(warnings))


def _next_steps(recommendations: list[dict], basket_strategy: dict | None) -> list[str]:
    steps = [
        "Confirm that every saved programme still matches your exact KCSE subject combination.",
        "Compare the 2024 cutoff against your cluster score, not only the mean grade.",
        "Write down why each of the four KUCCPS choices is stretch, competitive, realistic, or safety.",
    ]
    if recommendations:
        steps.insert(0, f"Open the KUCCPS details for {recommendations[0]['title']} and verify the latest institution row.")
    if not basket_strategy:
        steps.append("Build a basket of four to eight programmes, then generate the counselor report again.")
    return steps
