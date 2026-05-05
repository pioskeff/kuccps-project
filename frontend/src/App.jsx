import { useEffect, useMemo, useState } from "react";
import { ArrowRight, BookOpen, Bot, Brain, BriefcaseBusiness, ClipboardCheck, Compass, GraduationCap, RefreshCcw } from "lucide-react";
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

const JOURNEY_STEPS = [
  {
    id: "grades",
    eyebrow: "Step 1",
    title: "KCSE Grades",
    description: "Enter at least seven subjects so Njia can calculate your academic profile.",
    icon: ClipboardCheck,
  },
  {
    id: "programmes",
    eyebrow: "Step 2",
    title: "Programme Fit",
    description: "Search eligible courses, compare cutoffs, and inspect requirements.",
    icon: BookOpen,
  },
  {
    id: "basket",
    eyebrow: "Step 3",
    title: "KUCCPS Basket",
    description: "Shape your saved courses into stretch, competitive, realistic, and safety slots.",
    icon: BriefcaseBusiness,
  },
  {
    id: "assessment",
    eyebrow: "Step 4",
    title: "Career Signals",
    description: "Answer the 17-question 80,000 Hours-style career check.",
    icon: Brain,
  },
  {
    id: "report",
    eyebrow: "Step 5",
    title: "AI Counselor",
    description: "Generate a final guidance report from grades, career fit, and basket risk.",
    icon: Bot,
  },
];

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
  const [activeStep, setActiveStep] = useState("grades");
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
      setActiveStep("programmes");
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
      setActiveStep("basket");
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
      setActiveStep("report");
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
      setActiveStep("report");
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

  function resetSample() {
    setGrades(DEFAULT_GRADES);
    setProfile(null);
    setProgrammes(null);
    setBasket([]);
    setBasketRecommendation(null);
    setAssessmentResult(null);
    setGuidanceReport(null);
    setActiveStep("grades");
  }

  function stepState(stepId) {
    if (stepId === "grades") return canCheck ? "ready" : "current";
    if (stepId === "programmes") return programmes?.results?.length > 0 ? "ready" : "current";
    if (stepId === "basket") return basketRecommendation ? "ready" : basket.length > 0 ? "current" : "locked";
    if (stepId === "assessment") return assessmentResult ? "ready" : canCheck ? "current" : "locked";
    if (stepId === "report") return guidanceReport ? "ready" : canGenerateGuidance ? "current" : "locked";
    return "current";
  }

  const activeStepMeta = JOURNEY_STEPS.find((step) => step.id === activeStep) || JOURNEY_STEPS[0];
  const visibleResults = programmes?.results?.length || 0;

  return (
    <main className="appShell">
      <header className="topBar">
        <div className="brand">
          <GraduationCap size={28} />
          <div>
            <strong>Njia</strong>
            <span>KCSE to KUCCPS guidance</span>
          </div>
        </div>
        <button className="ghostButton" type="button" onClick={resetSample}>
          <RefreshCcw size={17} />
          Sample
        </button>
      </header>

      <section className="hero">
        <div>
          <p className="eyebrow">Guided KUCCPS strategy</p>
          <h1>Move from KCSE grades to a confident course basket.</h1>
          <p>
            Njia combines cutoffs, subject requirements, career fit, and an AI counselor into one student-friendly path.
          </p>
        </div>
        <div className="heroActions">
          <button className="primaryButton heroButton" type="button" onClick={checkProgrammes} disabled={loading || !canCheck}>
            Check my options
            <ArrowRight size={18} />
          </button>
          <button className="ghostButton heroButton" type="button" onClick={() => setActiveStep("assessment")} disabled={!canCheck}>
            Career check
            <Brain size={18} />
          </button>
        </div>
      </section>

      <section className="progressBand" aria-label="Njia progress summary">
        <div>
          <strong>{requiredCount}/7</strong>
          <span>grades entered</span>
        </div>
        <div>
          <strong>{visibleResults}</strong>
          <span>visible programmes</span>
        </div>
        <div>
          <strong>{basket.length}</strong>
          <span>saved choices</span>
        </div>
        <div>
          <strong>{Object.keys(assessmentAnswers).length}/{assessmentQuestions.length || 17}</strong>
          <span>career answers</span>
        </div>
      </section>

      <div className="guidedWorkspace">
        <aside className="journeyRail" aria-label="Guidance journey">
          <div className="journeyIntro">
            <Compass size={22} />
            <div>
              <strong>Your path</strong>
              <span>Work through the steps in order, then print the final report.</span>
            </div>
          </div>
          <div className="journeyList">
            {JOURNEY_STEPS.map((step) => {
              const Icon = step.icon;
              const state = stepState(step.id);
              const isActive = activeStep === step.id;
              return (
                <button
                  className={`journeyStep ${isActive ? "active" : ""} ${state}`}
                  key={step.id}
                  type="button"
                  onClick={() => setActiveStep(step.id)}
                >
                  <Icon size={19} />
                  <span>
                    <small>{step.eyebrow}</small>
                    <strong>{step.title}</strong>
                    <em>{step.description}</em>
                  </span>
                </button>
              );
            })}
          </div>
        </aside>

        <section className="stage" aria-label={activeStepMeta.title}>
          <div className="stageHeader">
            <div>
              <p className="eyebrow">{activeStepMeta.eyebrow}</p>
              <h2>{activeStepMeta.title}</h2>
              <p>{activeStepMeta.description}</p>
            </div>
          </div>

          {activeStep === "grades" && (
            <div className="stageGrid twoColumn">
              <GradeGrid subjects={subjects} grades={grades} onChange={updateGrade} />
              <div className="stageStack">
                <AcademicProfile profile={profile} />
                <section className="panel guideCard">
                  <p className="eyebrow">What happens here</p>
                  <h3>Njia reads your best seven subjects first.</h3>
                  <p>After you enter at least seven grades, the system can estimate your mean band and compare eligible programmes against KUCCPS cutoff data.</p>
                  <button className="primaryButton" type="button" onClick={checkProgrammes} disabled={loading || !canCheck}>
                    Check programmes
                    <ArrowRight size={18} />
                  </button>
                </section>
              </div>
            </div>
          )}

          {activeStep === "programmes" && (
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
          )}

          {activeStep === "basket" && (
            <div className="stageGrid twoColumn">
              <BasketStrategy
                basket={basket}
                recommendation={basketRecommendation}
                loading={basketLoading}
                error={basketError}
                onRecommend={recommendBasket}
                onRemove={removeFromBasket}
              />
              <section className="panel guideCard">
                <p className="eyebrow">Basket logic</p>
                <h3>Use ambition, then protect the application.</h3>
                <p>Save four to eight programmes from the explorer. Njia will sort them into KUCCPS-style slots so the final choices are not all risky.</p>
                <button className="ghostButton" type="button" onClick={() => setActiveStep("programmes")}>
                  Add more programmes
                </button>
              </section>
            </div>
          )}

          {activeStep === "assessment" && (
            <CareerAssessment
              questions={assessmentQuestions}
              answers={assessmentAnswers}
              result={assessmentResult}
              loading={assessmentLoading}
              error={assessmentError}
              onAnswer={answerAssessment}
              onScore={scoreCareerAssessment}
            />
          )}

          {activeStep === "report" && (
            <GuidanceReport
              report={guidanceReport}
              loading={guidanceLoading}
              error={guidanceError}
              canGenerate={canGenerateGuidance}
              onGenerate={buildGuidanceReport}
            />
          )}
        </section>
      </div>
    </main>
  );
}
