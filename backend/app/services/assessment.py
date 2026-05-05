from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .api_facade import degree_programme_summary
from .data_loader import load_degree_programmes


ROOT = Path(__file__).resolve().parents[1]
CAREERS_PATH = ROOT / "data" / "careers.json"


QUESTIONS = [
    {
        "id": "thinking_style",
        "dimension": "Natural Strengths",
        "title": "Your best subject is not always your favourite",
        "prompt": "What kind of thinking do you enjoy most?",
        "options": [
            {"id": "logic", "label": "Numbers or logic", "traits": {"analysis": 3, "math": 3}, "signals": ["analytical", "mathematical"]},
            {"id": "words", "label": "Reading or debating", "traits": {"communication": 3, "creative": 1}, "signals": ["law", "communication", "teaching"]},
            {"id": "why", "label": "How things work", "traits": {"science": 3, "building": 2}, "signals": ["science", "medicine", "engineering"]},
            {"id": "people", "label": "Helping people understand", "traits": {"people": 3, "service": 2}, "signals": ["counselling", "education", "public health"]},
        ],
    },
    {
        "id": "proud_task",
        "dimension": "Natural Strengths",
        "title": "Look at your track record",
        "prompt": "When you have done something well and felt proud, what kind of task was it?",
        "options": [
            {"id": "built", "label": "Built something that worked", "traits": {"building": 3, "technology": 2}, "signals": ["engineering", "ICT", "design"]},
            {"id": "insight", "label": "Found an insight", "traits": {"analysis": 3, "science": 1}, "signals": ["research", "data", "medicine"]},
            {"id": "supported", "label": "Helped someone through difficulty", "traits": {"service": 3, "people": 2}, "signals": ["nursing", "social work", "teaching"]},
            {"id": "organized", "label": "Organised something complex", "traits": {"leadership": 3, "business": 2}, "signals": ["management", "logistics", "law"]},
        ],
    },
    {
        "id": "school_pull",
        "dimension": "Natural Strengths",
        "title": "Your natural pull",
        "prompt": "Which school activity felt most like you, even if you did not do it?",
        "options": [
            {"id": "lab", "label": "Science experiments", "traits": {"science": 3}, "signals": ["STEM", "medicine", "research"]},
            {"id": "speaking", "label": "Debate or public speaking", "traits": {"communication": 3, "people": 1}, "signals": ["law", "policy", "education"]},
            {"id": "tech", "label": "Computers or coding", "traits": {"technology": 3, "analysis": 2}, "signals": ["software", "cybersecurity", "data"]},
            {"id": "society", "label": "Community or politics", "traits": {"impact": 3, "service": 1}, "signals": ["public health", "government", "NGO"]},
        ],
    },
    {
        "id": "workday",
        "dimension": "Engagement Style",
        "title": "A workday you would look forward to",
        "prompt": "Which sounds most like you?",
        "options": [
            {"id": "variety", "label": "New people, new problems", "traits": {"variety": 3, "people": 2}, "signals": ["medicine", "journalism", "consulting"]},
            {"id": "deep_focus", "label": "Deep focus on one problem", "traits": {"deep_focus": 3, "analysis": 2}, "signals": ["software", "research", "finance"]},
            {"id": "team", "label": "Team toward a shared goal", "traits": {"people": 2, "leadership": 2}, "signals": ["management", "nursing", "teaching"]},
            {"id": "hands_outdoors", "label": "Hands-on or outdoors", "traits": {"fieldwork": 3, "building": 1}, "signals": ["agriculture", "civil engineering", "environment"]},
        ],
    },
    {
        "id": "autonomy",
        "dimension": "Engagement Style",
        "title": "Autonomy versus structure",
        "prompt": "How do you feel about taking charge versus following a clear structure?",
        "options": [
            {"id": "run", "label": "I want to run something", "traits": {"autonomy": 3, "leadership": 2}, "signals": ["entrepreneurship", "management", "law"]},
            {"id": "clear_rules", "label": "Clear role, excellent execution", "traits": {"structure": 3, "stability": 2}, "signals": ["nursing", "accounting", "civil service"]},
            {"id": "specialist", "label": "Autonomy without managing", "traits": {"autonomy": 2, "deep_focus": 2}, "signals": ["research", "software", "creative specialist"]},
            {"id": "apprentice", "label": "Learn from experienced people first", "traits": {"career_capital": 3, "structure": 1}, "signals": ["internships", "graduate programmes"]},
        ],
    },
    {
        "id": "feedback",
        "dimension": "Engagement Style",
        "title": "Seeing results",
        "prompt": "How important is it that you see the direct result of your work?",
        "options": [
            {"id": "quick_impact", "label": "Very important", "traits": {"feedback": 3, "service": 2}, "signals": ["medicine", "teaching", "social work"]},
            {"id": "delayed_mission", "label": "Delayed results are okay", "traits": {"impact": 2, "patience": 2}, "signals": ["research", "policy", "environment"]},
            {"id": "thinking_quality", "label": "Quality of thinking matters most", "traits": {"analysis": 3, "deep_focus": 1}, "signals": ["academia", "law", "finance"]},
            {"id": "constant_feedback", "label": "I want constant feedback", "traits": {"feedback": 3, "technology": 1}, "signals": ["software", "clinical careers", "sports medicine"]},
        ],
    },
    {
        "id": "meaning",
        "dimension": "Values & Meaning",
        "title": "What makes work worth doing",
        "prompt": "Work is most worth doing when...",
        "options": [
            {"id": "family_income", "label": "It provides well for family", "traits": {"income": 3, "family_security": 2}, "signals": ["medicine", "engineering", "finance", "law"]},
            {"id": "community_problem", "label": "It solves a real problem", "traits": {"impact": 3, "service": 2}, "signals": ["public health", "education", "government"]},
            {"id": "knowledge", "label": "It expands knowledge", "traits": {"science": 2, "research": 3}, "signals": ["academia", "medicine", "data science"]},
            {"id": "expression", "label": "It expresses something mine", "traits": {"creative": 3, "autonomy": 1}, "signals": ["architecture", "design", "communications"]},
        ],
    },
    {
        "id": "success",
        "dimension": "Values & Meaning",
        "title": "Your definition of success",
        "prompt": "In 10 years, what would make you feel you succeeded?",
        "options": [
            {"id": "best", "label": "Being one of the best", "traits": {"mastery": 3, "career_capital": 2}, "signals": ["specialist careers"]},
            {"id": "stable_family", "label": "Stable life and family support", "traits": {"stability": 3, "family_security": 3}, "signals": ["nursing", "engineering", "accounting", "teaching"]},
            {"id": "community_change", "label": "Changed my community", "traits": {"impact": 3, "service": 2}, "signals": ["public health", "education", "NGO"]},
            {"id": "global_problems", "label": "Worked beyond Kenya", "traits": {"impact": 2, "mobility": 3}, "signals": ["tech", "research", "diplomacy"]},
        ],
    },
    {
        "id": "waste",
        "dimension": "Values & Meaning",
        "title": "What you want to avoid",
        "prompt": "What would make your work feel like a waste?",
        "options": [
            {"id": "routine", "label": "Routine with no growth", "traits": {"variety": 3, "career_capital": 1}, "signals": ["needs progression"]},
            {"id": "low_income", "label": "Hard work, low comfort", "traits": {"income": 3}, "signals": ["economic security priority"]},
            {"id": "disconnected", "label": "Disconnected from real people", "traits": {"people": 3, "service": 1}, "signals": ["direct human contact"]},
            {"id": "no_voice", "label": "No voice in decisions", "traits": {"autonomy": 3}, "signals": ["entrepreneurship", "specialist track"]},
        ],
    },
    {
        "id": "people_context",
        "dimension": "People & Environment",
        "title": "Your working people",
        "prompt": "Who do you want to spend most of your working life with?",
        "options": [
            {"id": "clients", "label": "People who need help", "traits": {"people": 3, "service": 2}, "signals": ["health", "social work", "law"]},
            {"id": "experts", "label": "Focused experts", "traits": {"career_capital": 2, "analysis": 2}, "signals": ["research", "engineering", "finance"]},
            {"id": "students", "label": "Students or communities", "traits": {"communication": 2, "impact": 2}, "signals": ["teaching", "youth work", "NGO"]},
            {"id": "systems", "label": "Systems, data, machines", "traits": {"technology": 3, "deep_focus": 2}, "signals": ["software", "data", "engineering"]},
        ],
    },
    {
        "id": "place",
        "dimension": "People & Environment",
        "title": "Your physical environment",
        "prompt": "Where do you picture yourself working most days?",
        "options": [
            {"id": "city_lab", "label": "Office or lab in a city", "traits": {"structure": 2, "analysis": 1}, "signals": ["professional careers"]},
            {"id": "field_community", "label": "Field, clinics, schools", "traits": {"fieldwork": 3, "service": 1}, "signals": ["public health", "civil engineering", "education"]},
            {"id": "remote", "label": "Anywhere from a laptop", "traits": {"autonomy": 2, "technology": 2}, "signals": ["software", "design", "consulting"]},
            {"id": "hands_on_site", "label": "Hospital, factory, or site", "traits": {"building": 2, "science": 1}, "signals": ["medicine", "mechanical engineering", "nursing"]},
        ],
    },
    {
        "id": "income_priority",
        "dimension": "Economic Reality",
        "title": "Income honesty",
        "prompt": "How important is earning a high income early?",
        "options": [
            {"id": "extreme", "label": "Extremely important", "traits": {"income": 4, "family_security": 3}, "signals": ["prioritize high-earning paths"]},
            {"id": "balanced", "label": "Important, with balance", "traits": {"income": 2, "stability": 2}, "signals": ["stable careers with growth"]},
            {"id": "meaning_growth", "label": "Okay starting low for growth", "traits": {"impact": 2, "career_capital": 2}, "signals": ["NGO", "research", "social enterprise"]},
            {"id": "parallel", "label": "Earn through other means", "traits": {"creative": 1, "autonomy": 2}, "signals": ["entrepreneurial or creative paths"]},
        ],
    },
    {
        "id": "risk_tolerance",
        "dimension": "Economic Reality",
        "title": "Competition and risk",
        "prompt": "How do you feel about a career that is hard to get into?",
        "options": [
            {"id": "compete", "label": "I will compete hard", "traits": {"risk_tolerance": 3, "mastery": 2}, "signals": ["medicine", "law", "competitive engineering"]},
            {"id": "strategic", "label": "I will apply strategically", "traits": {"analysis": 2, "structure": 2}, "signals": ["structured professional paths"]},
            {"id": "safer", "label": "I prefer reliable demand", "traits": {"stability": 3}, "signals": ["nursing", "teaching", "accounting"]},
            {"id": "clear_path", "label": "I want a clear path", "traits": {"stability": 2, "career_capital": 1}, "signals": ["diploma-to-degree pathways"]},
        ],
    },
    {
        "id": "kenya_problem",
        "dimension": "Community Impact",
        "title": "The problem that bothers you",
        "prompt": "Which problem in Kenya bothers you most?",
        "options": [
            {"id": "health", "label": "Healthcare access", "traits": {"health_impact": 3, "service": 1}, "signals": ["medicine", "nursing", "public health"]},
            {"id": "education", "label": "Education quality", "traits": {"education_impact": 3, "communication": 1}, "signals": ["teaching", "EdTech", "psychology"]},
            {"id": "infrastructure", "label": "Water, roads, power, housing", "traits": {"infrastructure_impact": 3, "building": 2}, "signals": ["civil", "electrical", "urban planning"]},
            {"id": "livelihoods", "label": "Food and livelihoods", "traits": {"business": 2, "impact": 2}, "signals": ["agriculture", "economics", "entrepreneurship"]},
        ],
    },
    {
        "id": "contribution_mode",
        "dimension": "Community Impact",
        "title": "How you want to help",
        "prompt": "How do you most want to contribute to solving that problem?",
        "options": [
            {"id": "research", "label": "Research new solutions", "traits": {"research": 3, "analysis": 1}, "signals": ["academia", "R&D", "data science"]},
            {"id": "frontline", "label": "Work directly with people", "traits": {"service": 3, "people": 2}, "signals": ["nurse", "teacher", "field officer"]},
            {"id": "policy", "label": "Shape policy and systems", "traits": {"leadership": 2, "impact": 2}, "signals": ["law", "public administration", "economics"]},
            {"id": "enterprise", "label": "Build an organisation", "traits": {"business": 3, "autonomy": 2}, "signals": ["entrepreneurship", "social enterprise", "startup"]},
        ],
    },
    {
        "id": "life_design",
        "dimension": "Life Design",
        "title": "Your life outside work",
        "prompt": "What does your ideal life look like in 10 years?",
        "options": [
            {"id": "settled", "label": "Settled in Kenya", "traits": {"stability": 3, "family_security": 2}, "signals": ["clear promotion paths", "TSC", "civil service"]},
            {"id": "mobile", "label": "Open to working anywhere", "traits": {"mobility": 3, "career_capital": 1}, "signals": ["tech", "research", "medicine", "aviation"]},
            {"id": "entrepreneurial", "label": "Running something of my own", "traits": {"business": 3, "autonomy": 2}, "signals": ["business", "engineering", "tech"]},
            {"id": "mastery", "label": "World-class at one thing", "traits": {"mastery": 3, "deep_focus": 2}, "signals": ["specialist medicine", "software", "law", "academia"]},
        ],
    },
    {
        "id": "core_fear",
        "dimension": "Life Design",
        "title": "The downside you most want to avoid",
        "prompt": "What is your honest biggest fear about choosing wrong?",
        "options": [
            {"id": "unemployment", "label": "Studying and not finding work", "traits": {"stability": 3, "income": 1}, "signals": ["prioritize high-demand careers"]},
            {"id": "meaningless", "label": "A meaningless career", "traits": {"impact": 3, "engagement": 2}, "signals": ["weight meaning heavily"]},
            {"id": "financial_struggle", "label": "Still struggling financially", "traits": {"income": 3, "family_security": 2}, "signals": ["earning potential matters"]},
            {"id": "expectations", "label": "Letting family or myself down", "traits": {"family_security": 2, "stability": 1}, "signals": ["family pressure matters"]},
        ],
    },
]


@lru_cache(maxsize=1)
def load_careers() -> list[dict]:
    return json.loads(CAREERS_PATH.read_text(encoding="utf-8"))


def get_assessment_questions() -> list[dict]:
    return QUESTIONS


def score_assessment(answers: dict[str, str]) -> dict:
    traits: dict[str, int] = {}
    answer_labels = {}
    structured_profile: dict[str, list[str]] = {}
    for question in QUESTIONS:
        selected = answers.get(question["id"])
        option = next((item for item in question["options"] if item["id"] == selected), None)
        if option is None:
            continue
        answer_labels[question["id"]] = option["label"]
        dimension_key = question["dimension"].lower().replace(" & ", "_").replace(" ", "_")
        structured_profile.setdefault(dimension_key, []).extend(option.get("signals", []))
        for trait, value in option["traits"].items():
            traits[trait] = traits.get(trait, 0) + value

    ranked_traits = sorted(traits.items(), key=lambda item: (-item[1], item[0]))
    career_matches = [_career_match(career, traits) for career in load_careers()]
    career_matches.sort(key=lambda item: (-item["score"], item["career"]["title"]))
    top_careers = career_matches[:3]
    recommended_programmes = _recommended_programmes(top_careers)

    return {
        "traits": traits,
        "top_traits": [{"trait": trait, "score": score} for trait, score in ranked_traits[:7]],
        "answer_labels": answer_labels,
        "structured_profile": structured_profile,
        "career_matches": top_careers,
        "recommended_programmes": recommended_programmes,
    }


def _career_match(career: dict, traits: dict[str, int]) -> dict:
    score = 0
    for trait, weight in career["fit"].items():
        score += traits.get(trait, 0) * weight
    return {
        "career": career,
        "score": score,
        "fit_reasons": _fit_reasons(career, traits),
    }


def _fit_reasons(career: dict, traits: dict[str, int]) -> list[str]:
    reasons = []
    for trait, weight in sorted(career["fit"].items(), key=lambda item: -item[1]):
        if traits.get(trait, 0) > 0:
            reasons.append(f"Your {trait.replace('_', ' ')} signal matches this path.")
        if len(reasons) == 3:
            break
    return reasons


def _recommended_programmes(career_matches: list[dict], limit: int = 8) -> list[dict]:
    keywords = []
    for match in career_matches:
        keywords.extend(match["career"].get("related_keywords", []))
    lowered_keywords = [keyword.casefold() for keyword in keywords]

    programmes = []
    seen = set()
    for row in load_degree_programmes():
        haystack = f"{row.get('programme_name', '')} {row.get('institution_name', '')}".casefold()
        if not any(keyword in haystack for keyword in lowered_keywords):
            continue
        code = row["programme_code"]
        if code in seen:
            continue
        seen.add(code)
        programmes.append(degree_programme_summary(row))
        if len(programmes) >= limit:
            break
    return programmes
