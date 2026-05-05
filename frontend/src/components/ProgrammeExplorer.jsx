import { Search, ShieldCheck, Target } from "lucide-react";

function statusLabel(status) {
  return status.replaceAll("_", " ");
}

export default function ProgrammeExplorer({
  query,
  onQueryChange,
  results,
  diplomas,
  loading,
  error,
  onRefresh,
}) {
  return (
    <section className="panel explorer">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Programme explorer</p>
          <h2>Eligible degree options</h2>
        </div>
        <button className="primaryButton" type="button" onClick={onRefresh} disabled={loading}>
          <Target size={18} />
          Check
        </button>
      </div>

      <label className="searchBox">
        <Search size={18} />
        <input
          value={query}
          onChange={(event) => onQueryChange(event.target.value)}
          placeholder="Search course or institution"
        />
      </label>

      {error && <div className="errorBox">{error}</div>}
      {loading && <div className="emptyState">Checking programmes...</div>}

      {!loading && results?.results?.length > 0 && (
        <div className="programmeList">
          {results.results.map((programme) => (
            <article className="programmeCard" key={programme.programme_code}>
              <div>
                <h3>{programme.programme_name}</h3>
                <p>{programme.institution_name}</p>
              </div>
              <div className="programmeMeta">
                <span className={`badge ${programme.status}`}>{statusLabel(programme.status)}</span>
                {programme.cutoff_2023 !== null && <span>2023 cutoff {programme.cutoff_2023}</span>}
                {programme.cluster_score !== null && <span>score {programme.cluster_score}</span>}
              </div>
            </article>
          ))}
        </div>
      )}

      {!loading && results && results.results.length === 0 && (
        <div className="emptyState">No eligible degree programmes found for this search.</div>
      )}

      {diplomas.length > 0 && (
        <div className="diplomaStrip">
          <div>
            <ShieldCheck size={18} />
            <strong>Diploma pathway samples</strong>
          </div>
          <div className="diplomaList">
            {diplomas.slice(0, 8).map((programme) => (
              <span key={programme.programme_code}>{programme.programme_name}</span>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
