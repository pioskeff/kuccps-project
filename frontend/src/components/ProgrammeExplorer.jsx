import { ArrowDown, ArrowRight, ArrowUp, Info, Plus, Search, ShieldCheck, Target, X } from "lucide-react";

function statusLabel(status) {
  return status.replaceAll("_", " ");
}

export default function ProgrammeExplorer({
  query,
  onQueryChange,
  filters,
  onFilterChange,
  results,
  diplomas,
  loading,
  error,
  onRefresh,
  selectedProgramme,
  onSelectProgramme,
  onCloseDetail,
  basketCodes,
  onToggleBasket,
}) {
  const trendIcon = (direction) => {
    if (direction === "rising") return <ArrowUp size={15} />;
    if (direction === "falling") return <ArrowDown size={15} />;
    return <ArrowRight size={15} />;
  };

  return (
    <section className="panel explorer">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Programme explorer</p>
          <h2>Eligible degree options</h2>
        </div>
        <button className="primaryButton" type="button" onClick={onRefresh} disabled={loading}>
          <Target size={18} />
          Refresh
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

      <div className="filterGrid">
        <label>
          <span>Status</span>
          <select value={filters.status} onChange={(event) => onFilterChange("status", event.target.value)}>
            <option value="all">All visible</option>
            <option value="eligible">Eligible</option>
            <option value="eligible_requirements_only">Requirements met</option>
            <option value="borderline">Borderline</option>
            <option value="stretch">Stretch</option>
            <option value="not_eligible">Not eligible</option>
          </select>
        </label>
        <label>
          <span>Trend</span>
          <select value={filters.trend} onChange={(event) => onFilterChange("trend", event.target.value)}>
            <option value="all">All trends</option>
            <option value="rising">Rising</option>
            <option value="stable">Stable</option>
            <option value="falling">Falling</option>
            <option value="unknown">Unknown</option>
          </select>
        </label>
        <label>
          <span>Institution</span>
          <input
            value={filters.institution}
            onChange={(event) => onFilterChange("institution", event.target.value)}
            placeholder="e.g. Nairobi"
          />
        </label>
      </div>

      {error && <div className="errorBox">{error}</div>}
      {loading && <div className="emptyState">Checking programmes...</div>}

      {!loading && results?.results?.length > 0 && (
        <div className="programmeList">
          {results.results.map((programme) => (
            <article className="programmeCard" key={programme.programme_code}>
              <div>
                <h3>{programme.programme_name}</h3>
                <p>{programme.institution_name}</p>
                <small>{programme.explanation}</small>
              </div>
              <div className="programmeMeta">
                <span className={`badge ${programme.status}`}>{statusLabel(programme.status)}</span>
                {programme.cutoff_trend && (
                  <span className={`trend ${programme.cutoff_trend.direction}`}>
                    {trendIcon(programme.cutoff_trend.direction)}
                    {programme.cutoff_trend.label}
                  </span>
                )}
                {programme.cutoff_2024 !== null && <span>2024 cutoff {programme.cutoff_2024}</span>}
                {programme.cutoff_2024 === null && programme.cutoff_2023 !== null && <span>2023 cutoff {programme.cutoff_2023}</span>}
                {programme.cluster_score !== null && <span>score {programme.cluster_score}</span>}
                <button
                  className={`iconButton ${basketCodes.includes(programme.programme_code) ? "saved" : ""}`}
                  type="button"
                  onClick={() => onToggleBasket(programme)}
                  aria-label={basketCodes.includes(programme.programme_code) ? "Remove from basket" : "Add to basket"}
                >
                  {basketCodes.includes(programme.programme_code) ? <X size={17} /> : <Plus size={17} />}
                </button>
                <button className="iconButton" type="button" onClick={() => onSelectProgramme(programme.programme_code)}>
                  <Info size={17} />
                </button>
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

      {selectedProgramme && (
        <aside className="detailPanel" aria-label="Programme details">
          <div className="detailHeader">
            <div>
              <p className="eyebrow">Programme detail</p>
              <h3>{selectedProgramme.programme_name}</h3>
            </div>
            <button className="iconButton" type="button" onClick={onCloseDetail}>
              <X size={18} />
            </button>
          </div>
          <p>{selectedProgramme.institution_name}</p>
          <div className="detailGrid">
            <span>Code <strong>{selectedProgramme.programme_code}</strong></span>
            <span>2024 cutoff <strong>{selectedProgramme.cutoff_2024 ?? "N/A"}</strong></span>
            <span>2023 cutoff <strong>{selectedProgramme.cutoff_2023 ?? "N/A"}</strong></span>
            <span>2022 cutoff <strong>{selectedProgramme.cutoff_2022 ?? "N/A"}</strong></span>
            <span>Trend <strong>{selectedProgramme.cutoff_trend?.label ?? "unknown"}</strong></span>
          </div>
          {selectedProgramme.requirements?.length > 0 && (
            <div className="requirementBlock">
              <strong>Minimum subject requirements</strong>
              {selectedProgramme.requirements.map((group, index) => (
                <span key={`${selectedProgramme.programme_code}-${index}`}>
                  {group.alternatives.map((alt) => `${alt.name} ${alt.minimum_grade}`).join(" or ")}
                </span>
              ))}
            </div>
          )}
          {selectedProgramme.warnings?.length > 0 && (
            <div className="errorBox">Data warnings: {selectedProgramme.warnings.join(", ")}</div>
          )}
        </aside>
      )}
    </section>
  );
}
