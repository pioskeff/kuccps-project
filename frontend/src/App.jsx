import { useEffect, useMemo, useState } from "react";
import { ArrowRight, GraduationCap, RefreshCcw } from "lucide-react";
import { getAcademicProfile, getDiplomaProgrammes, getEligibleProgrammes, getProgrammeDetail, getSubjects } from "./api/client";
import AcademicProfile from "./components/AcademicProfile.jsx";
import GradeGrid from "./components/GradeGrid.jsx";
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
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const requiredCount = useMemo(() => Object.values(grades).filter(Boolean).length, [grades]);
  const canCheck = requiredCount >= 7;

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
          />
        </div>
      </div>
    </main>
  );
}
