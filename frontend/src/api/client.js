const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // Keep the generic message when the response is not JSON.
    }
    throw new Error(detail);
  }

  return response.json();
}

export function getSubjects() {
  return request("/api/subjects");
}

export function getAcademicProfile(grades) {
  return request("/api/academic/profile", {
    method: "POST",
    body: JSON.stringify({ grades }),
  });
}

export function getEligibleProgrammes({
  grades,
  limit = 60,
  query = "",
  includeNotEligible = false,
  status = "all",
  institution = "",
  trend = "all",
}) {
  return request("/api/programmes/eligible", {
    method: "POST",
    body: JSON.stringify({
      grades,
      limit,
      query: query || null,
      include_not_eligible: includeNotEligible,
      level: "degree",
      status,
      institution: institution || null,
      trend,
    }),
  });
}

export function getProgrammeDetail(programmeCode) {
  return request(`/api/programmes/degree/${encodeURIComponent(programmeCode)}`);
}

export function getBasketRecommendation({ grades, programmeCodes }) {
  return request("/api/basket/recommend", {
    method: "POST",
    body: JSON.stringify({
      grades,
      programme_codes: programmeCodes,
    }),
  });
}

export function generateGuidance({ grades, assessmentAnswers, basketProgrammeCodes }) {
  return request("/api/guidance/generate", {
    method: "POST",
    body: JSON.stringify({
      grades,
      assessment_answers: assessmentAnswers,
      basket_programme_codes: basketProgrammeCodes,
    }),
  });
}

export function getAssessmentQuestions() {
  return request("/api/assessment/questions");
}

export function scoreAssessment(answers) {
  return request("/api/assessment/score", {
    method: "POST",
    body: JSON.stringify({ answers }),
  });
}

export function getDiplomaProgrammes({ limit = 80, query = "" }) {
  const params = new URLSearchParams({ limit: String(limit) });
  if (query) params.set("query", query);
  return request(`/api/programmes/diploma?${params.toString()}`);
}
