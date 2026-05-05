import { Brain, ChevronLeft, ChevronRight, Sparkles } from "lucide-react";
import { useState } from "react";

export default function CareerAssessment({
  questions,
  answers,
  result,
  loading,
  error,
  onAnswer,
  onScore,
}) {
  const [index, setIndex] = useState(0);
  const answered = Object.keys(answers).length;
  const current = questions[index];
  const isComplete = questions.length > 0 && answered === questions.length;

  return (
    <section className="panel assessmentPanel">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Career discovery</p>
          <h2>17-question fit check</h2>
        </div>
        <button className="primaryButton" type="button" onClick={onScore} disabled={loading || !isComplete}>
          <Brain size={18} />
          Score
        </button>
      </div>

      <div className="assessmentIntro">
        <strong>About 4 minutes</strong>
        <span>There are no wrong answers. The more honest you are, the better your results.</span>
      </div>

      <div className="assessmentProgress">
        <span>Question {questions.length ? index + 1 : 0} of {questions.length} - {answered} answered</span>
        <div>
          <i style={{ width: `${questions.length ? ((index + 1) / questions.length) * 100 : 0}%` }} />
        </div>
      </div>

      {current && (
        <article className="singleQuestionCard">
          <p className="eyebrow">{current.dimension}</p>
          <h3>{current.title}</h3>
          <strong>{current.prompt}</strong>
          <div className="tapOptionGrid">
            {current.options.map((option) => (
              <button
                key={option.id}
                className={answers[current.id] === option.id ? "tapOption selected" : "tapOption"}
                type="button"
                onClick={() => onAnswer(current.id, option.id)}
              >
                <span>{option.label}</span>
              </button>
            ))}
          </div>
          <div className="assessmentNav">
            <button className="ghostButton" type="button" onClick={() => setIndex((value) => Math.max(0, value - 1))} disabled={index === 0}>
              <ChevronLeft size={17} />
              Back
            </button>
            <button
              className="ghostButton"
              type="button"
              onClick={() => setIndex((value) => Math.min(questions.length - 1, value + 1))}
              disabled={index === questions.length - 1}
            >
              Next
              <ChevronRight size={17} />
            </button>
          </div>
        </article>
      )}

      {error && <div className="errorBox">{error}</div>}
      {loading && <div className="emptyState">Scoring your profile...</div>}

      {result && (
        <div className="careerResults">
          <div className="traitList">
            {result.top_traits.map((trait) => (
              <span key={trait.trait}>{trait.trait.replaceAll("_", " ")} - {trait.score}</span>
            ))}
          </div>
          <div className="careerMatchList">
            {result.career_matches.map((match) => (
              <article className="careerCard" key={match.career.id}>
                <div>
                  <Sparkles size={18} />
                  <strong>{match.career.title}</strong>
                </div>
                <p>{match.career.description}</p>
                <small>{match.career.market_signal}</small>
              </article>
            ))}
          </div>
          {result.recommended_programmes.length > 0 && (
            <div className="relatedProgrammes">
              <strong>Related programme ideas</strong>
              <div>
                {result.recommended_programmes.slice(0, 6).map((programme) => (
                  <span key={programme.programme_code}>{programme.programme_name}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
