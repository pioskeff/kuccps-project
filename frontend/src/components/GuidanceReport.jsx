import { Bot, CheckCircle2, Printer, Route, ShieldAlert, Sparkles } from "lucide-react";

export default function GuidanceReport({
  report,
  loading,
  error,
  canGenerate,
  onGenerate,
}) {
  function printReport() {
    window.print();
  }

  return (
    <section className="panel guidancePanel">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Agentic counselor</p>
          <h2>Personal guidance report</h2>
        </div>
        <div className="buttonCluster">
          {report && (
            <button className="ghostButton" type="button" onClick={printReport}>
              <Printer size={18} />
              Print
            </button>
          )}
          <button className="primaryButton" type="button" onClick={onGenerate} disabled={loading || !canGenerate}>
            <Bot size={18} />
            Generate
          </button>
        </div>
      </div>

      {!canGenerate && (
        <div className="emptyState">Complete at least 7 grades and the 17-question career check before generating guidance.</div>
      )}

      {error && <div className="errorBox">{error}</div>}
      {loading && <div className="emptyState">The counselor agents are combining grades, fit, cutoffs, and basket risk...</div>}

      {report && (
        <div className="guidanceReport">
          <div className="providerBadge">
            <Bot size={16} />
            Free dev provider: {report.provider}
          </div>

          <article className="guidanceSummary">
            <Sparkles size={20} />
            <p>{report.summary}</p>
          </article>

          <div className="guidanceSection">
            <div className="sectionTitle">
              <CheckCircle2 size={18} />
              <strong>Best-fit programme moves</strong>
            </div>
            <div className="recommendationList">
              {report.top_recommendations.map((recommendation) => (
                <article className="recommendationCard" key={`${recommendation.programme_code}-${recommendation.title}`}>
                  <strong>{recommendation.title}</strong>
                  {recommendation.institution_name && <span>{recommendation.institution_name}</span>}
                  <p>{recommendation.fit}</p>
                  <small>{recommendation.risk}</small>
                  <em>{recommendation.action}</em>
                </article>
              ))}
            </div>
          </div>

          <div className="guidanceSection">
            <div className="sectionTitle">
              <Route size={18} />
              <strong>Career paths to investigate</strong>
            </div>
            <div className="careerPathGrid">
              {report.career_paths.map((path) => (
                <article className="careerPathCard" key={path.title}>
                  <strong>{path.title}</strong>
                  <p>{path.why_it_fits}</p>
                  <small>{path.market_signal}</small>
                </article>
              ))}
            </div>
          </div>

          <div className="guidanceSection">
            <div className="sectionTitle">
              <ShieldAlert size={18} />
              <strong>Basket and next steps</strong>
            </div>
            <div className="adviceList">
              {report.basket_advice.map((advice) => (
                <span key={advice}>{advice}</span>
              ))}
              {report.next_steps.map((step) => (
                <span key={step}>{step}</span>
              ))}
            </div>
          </div>

          {report.warnings.length > 0 && (
            <div className="warningList">
              {report.warnings.map((warning) => (
                <span key={warning}>{warning}</span>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
