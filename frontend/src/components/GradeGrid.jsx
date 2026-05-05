import { CheckCircle2 } from "lucide-react";

const GRADE_OPTIONS = ["", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "E"];

export default function GradeGrid({ subjects, grades, onChange }) {
  const filledCount = Object.values(grades).filter(Boolean).length;

  return (
    <section className="panel">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">KCSE subjects</p>
          <h2>Enter your grades</h2>
        </div>
        <div className={filledCount >= 7 ? "status good" : "status"}>
          <CheckCircle2 size={18} />
          {filledCount}/7 required
        </div>
      </div>

      <div className="subjectGrid">
        {subjects.map((subject) => (
          <label key={subject.code} className="subjectRow">
            <span>
              <strong>{subject.name}</strong>
              <small>Group {subject.group} - {subject.code}</small>
            </span>
            <select
              value={grades[subject.code] || ""}
              onChange={(event) => onChange(subject.code, event.target.value)}
              aria-label={`${subject.name} grade`}
            >
              {GRADE_OPTIONS.map((grade) => (
                <option key={grade || "empty"} value={grade}>
                  {grade || "Select"}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
    </section>
  );
}
