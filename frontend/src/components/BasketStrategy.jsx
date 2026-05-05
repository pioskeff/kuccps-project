import { BriefcaseBusiness, Trash2 } from "lucide-react";

function slotTitle(slot) {
  return slot.charAt(0).toUpperCase() + slot.slice(1);
}

export default function BasketStrategy({
  basket,
  recommendation,
  loading,
  error,
  onRecommend,
  onRemove,
}) {
  return (
    <section className="panel basketPanel">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Basket strategy</p>
          <h2>KUCCPS-style 4 slots</h2>
        </div>
        <button className="primaryButton" type="button" onClick={onRecommend} disabled={loading || basket.length === 0}>
          <BriefcaseBusiness size={18} />
          Build strategy
        </button>
      </div>

      {basket.length === 0 && <div className="emptyState">Save programmes from the explorer to build a strategy.</div>}

      {basket.length > 0 && (
        <div className="basketList">
          {basket.map((programme) => (
            <div className="basketItem" key={programme.programme_code}>
              <span>
                <strong>{programme.programme_name}</strong>
                <small>{programme.institution_name}</small>
              </span>
              <button className="iconButton" type="button" onClick={() => onRemove(programme.programme_code)}>
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      )}

      {error && <div className="errorBox">{error}</div>}
      {loading && <div className="emptyState">Building your basket advice...</div>}

      {recommendation && (
        <div className="strategyBlock">
          <div className={`riskBadge ${recommendation.risk_level}`}>Risk: {recommendation.risk_level}</div>
          {recommendation.warnings.length > 0 && (
            <div className="warningList">
              {recommendation.warnings.map((warning) => (
                <span key={warning}>{warning}</span>
              ))}
            </div>
          )}
          <div className="slotGrid">
            {recommendation.slots.map((slot) => (
              <article className="slotCard" key={slot.slot}>
                <strong>{slotTitle(slot.slot)}</strong>
                {slot.programme ? (
                  <>
                    <h3>{slot.programme.programme_name}</h3>
                    <p>{slot.programme.institution_name}</p>
                  </>
                ) : (
                  <p>No programme selected for this slot yet.</p>
                )}
                <small>{slot.rationale}</small>
              </article>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
