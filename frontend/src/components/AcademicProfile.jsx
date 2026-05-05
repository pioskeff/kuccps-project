import { Award, Calculator } from "lucide-react";

export default function AcademicProfile({ profile }) {
  if (!profile) return null;

  return (
    <section className="panel compactPanel">
      <div className="metricStrip">
        <div className="metric">
          <Calculator size={20} />
          <span>Best-7 aggregate</span>
          <strong>{profile.aggregate_points}/84</strong>
        </div>
        <div className="metric">
          <Award size={20} />
          <span>Mean band</span>
          <strong>{profile.mean_grade_band}</strong>
        </div>
      </div>

      <div className="bestSeven">
        {profile.best_7_subjects.map((subject) => (
          <span key={subject.code}>
            {subject.code}: {subject.grade} · {subject.points}
          </span>
        ))}
      </div>
    </section>
  );
}
