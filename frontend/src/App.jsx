import { useEffect, useMemo, useState } from "react";
import { ArrowRight, GraduationCap, RefreshCcw } from "lucide-react";
import { generateGuidance, getAcademicProfile, getAssessmentQuestions, getBasketRecommendation, getDiplomaProgrammes, getEligibleProgrammes, getProgrammeDetail, getSubjects, scoreAssessment } from "./api/client";
import AcademicProfile from "./components/AcademicProfile.jsx";
import BasketStrategy from "./components/BasketStrategy.jsx";
import CareerAssessment from "./components/CareerAssessment.jsx";
import GradeGrid from "./components/GradeGrid.jsx";
import GuidanceReport from "./components/GuidanceReport.jsx";
import ProgrammeExplorer from "./components/ProgrammeExplorer.jsx";

const DEFAULT_GRADES = {
  101: "B+",
  102: "B",
  121: "A-",
  231: "B",
  232: "B+",
  233: "B+",
  312: "C+",
};

export default function App() {
  const [subjects, setSubjects] = useState([]);
  const [grades, setGrades] = useState(DEFAULT_GRADES);
  const [profile, setProfile] = useState(null);
  const [programmes, setProgrammes] = useState(null);
  const [diplomas, setDiplomas] = useState([]);
  const [query, setQuery] = useState("");
  const [filters, setFilters] = useState({ status: "all", trend: "all", institution: "" });
  const [selectedProgramme, setSelectedProgramme] = useState(null);
  const [basket, setBasket] = useState([]);
  const [basketRecommendation, setBasketRecommendation] = useState(null);
  const [basketLoading, setBasketLoading] = useState(false);
  const [basketError, setBasketError] = useState("");
  const [assessmentQuestions, setAssessmentQuestions] = useState([]);
  const [assessmentAnswers, setAssessmentAnswers] = useState({});
  const [assessmentResult, setAssessmentResult] = useState(null);
  const [assessmentLoading, setAssessmentLoading] = useState(false);
  const [assessmentError, setAssessmentError] = useState("");
  const [guidanceReport, setGuidanceReport] = useState(null);
  const [guidanceLoading, setGuidanceLoading] = useState(false);
  const [guidanceError, setGuidanceError] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const requiredCount = useMemo(() => Object.values(grades).filter(Boolean).length, [grades]);
  const canCheck = requiredCount >= 7;
  const canGenerateGuidance = canCheck && assessmentQuestions.length > 0 && Object.keys(assessmentAnswers).length === assessmentQuestions.length;

  useEffect(() => {
    getSubjects()
      .then(setSubjects)
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    getDiplomaProgrammes({ limit: 20, query: "computer" })
      .then(setDiplomas)
      .catch(() => setDiplomas([]));
  }, []);

  useEffect(() => {
    getAssessmentQuestions()
      .then(setAssessmentQuestions)
      .catch((err) => setAssessmentError(err.message));
  }, []);

  function updateGrade(code, grade) {
    setGrades((current) => {
      const next = { ...current };
      if (grade) next[code] = grade;
      else delete next[code];
      return next;
    });
  }

  async function checkProgrammes() {
    if (!canCheck) {
      setError("Enter at least 7 subjects before checking programmes.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const [nextProfile, nextProgrammes] = await Promise.all([
        getAcademicProfile(grades),
        getEligibleProgrammes({ grades, limit: 80, query, ...filters }),
      ]);
      setProfile(nextProfile);
      setProgrammes(nextProgrammes);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function updateFilter(key, value) {
    setFilters((current) => ({ ...current, [key]: value }));
  }

  async function selectProgramme(programmeCode) {
    setError("");
    try {
      setSelectedProgramme(await getProgrammeDetail(programmeCode));
    } catch (err) {
      setError(err.message);
    }
  }

  function toggleBasket(programme) {
    setBasket((current) => {
      if (current.some((item) => item.programme_code === programme.programme_code)) {
        return current.filter((item) => item.programme_code !== programme.programme_code);
      }
      return [...current, programme].slice(0, 8);
    });
    setBasketRecommendation(null);
    setGuidanceReport(null);
  }

  function removeFromBasket(programmeCode) {
    setBasket((current) => current.filter((item) => item.programme_code !== programmeCode));
    setBasketRecommendation(null);
    setGuidanceReport(null);
  }

  async function recommendBasket() {
    if (basket.length === 0) {
      setBasketError("Save at least one programme first.");
      return;
    }
    setBasketLoading(true);
    setBasketError("");
    try {
      setBasketRecommendation(
        await getBasketRecommendation({
          grades,
          programmeCodes: basket.map((programme) => programme.programme_code),
        }),
      );
    } catch (err) {
      setBasketError(err.message);
    } finally {
      setBasketLoading(false);
    }
  }

  function answerAssessment(questionId, optionId) {
    setAssessmentAnswers((current) => ({ ...current, [questionId]: optionId }));
    setAssessmentResult(null);
    setGuidanceReport(null);
  }

  async function scoreCareerAssessment() {
    setAssessmentLoading(true);
    setAssessmentError("");
    try {
      setAssessmentResult(await scoreAssessment(assessmentAnswers));
    } catch (err) {
      setAssessmentError(err.message);
    } finally {
      setAssessmentLoading(false);
    }
  }

  async function buildGuidanceReport() {
    if (!canGenerateGuidance) {
      setGuidanceError("Complete grades and the full career assessment first.");
      return;
    }
    setGuidanceLoading(true);
    setGuidanceError("");
    try {
      const report = await generateGuidance({
        grades,
        assessmentAnswers,
        basketProgrammeCodes: basket.map((programme) => programme.programme_code),
      });
      setGuidanceReport(report);
      setAssessmentResult(report.career_profile);
      if (report.basket_strategy) setBasketRecommendation(report.basket_strategy);
      if (!profile) setProfile(report.academic_profile);
    } catch (err) {
      setGuidanceError(err.message);
    } finally {
      setGuidanceLoading(false);
    }
  }

  useEffect(() => {
    checkProgrammes();
    // Run the initial calculation once the subject catalog arrives.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [subjects.length]);

  return (
    <main className="appShell">
      <header className="topBar">
        <div className="brand">
          <GraduationCap size={28} />
          <div>
            <strong>Njia</strong>
            <span>KCSE course guidance</span>
          </div>
        </div>
        <button className="ghostButton" type="button" onClick={() => setGrades(DEFAULT_GRADES)}>
          <RefreshCcw size={17} />
          Sample
        </button>
      </header>

      <section className="hero">
        <div>
          <p className="eyebrow">Phase 3 MVP</p>
          <h1>Turn KCSE grades into a practical KUCCPS starting point.</h1>
          <p>
            Enter grades, calculate the academic profile, and explore eligible degree options from the extracted programme data.
          </p>
        </div>
        <button className="primaryButton heroButton" type="button" onClick={checkProgrammes} disabled={loading}>
          Check my options
          <ArrowRight size={18} />
        </button>
      </section>

      <div className="workspace">
        <div className="leftColumn">
          <GradeGrid subjects={subjects} grades={grades} onChange={updateGrade} />
        </div>
        <div className="rightColumn">
          <AcademicProfile profile={profile} />
          <BasketStrategy
            basket={basket}
            recommendation={basketRecommendation}
            loading={basketLoading}
            error={basketError}
            onRecommend={recommendBasket}
            onRemove={removeFromBasket}
          />
          <CareerAssessment
            questions={assessmentQuestions}
            answers={assessmentAnswers}
            result={assessmentResult}
            loading={assessmentLoading}
            error={assessmentError}
            onAnswer={answerAssessment}
            onScore={scoreCareerAssessment}
          />
          <GuidanceReport
            report={guidanceReport}
            loading={guidanceLoading}
            error={guidanceError}
            canGenerate={canGenerateGuidance}
            onGenerate={buildGuidanceReport}
          />
          <ProgrammeExplorer
            query={query}
            onQueryChange={setQuery}
            filters={filters}
            onFilterChange={updateFilter}
            results={programmes}
            diplomas={diplomas}
            loading={loading}
            error={error}
            onRefresh={checkProgrammes}
            selectedProgramme={selectedProgramme}
            onSelectProgramme={selectProgramme}
            onCloseDetail={() => setSelectedProgramme(null)}
            basketCodes={basket.map((programme) => programme.programme_code)}
            onToggleBasket={toggleBasket}
          />
        </div>
      </div>
    </main>
  );
}
