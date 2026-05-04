# Njia Architecture and Build Plan

Njia is an AI career guidance system for Kenyan KCSE students. The trusted core is a deterministic KUCCPS-style eligibility engine. The agentic AI layer explains, compares, plans pathways, and writes guidance from verified facts.

## Product Goal

Njia should answer four questions for a student:

1. Which programmes do I qualify for?
2. Which programmes are stretch, realistic, or safety choices?
3. Which career paths fit my grades, interests, and Kenyan market realities?
4. What pathway should I take if I miss direct degree entry?

Competitor sites mostly stop at eligibility lookup. Njia should become a counselor and application strategist.

## Source Data We Have

Current workspace source files:

- `DEGREE_PROGRAMMES_2025.pdf`
  - 78 pages.
  - Contains degree programme code, institution, programme name, cutoff 2023, cutoff 2022, and subject requirements.
  - Text layer is extractable but rows can wrap and sometimes merge.

- `Diploma_Requirements_and_Programmes.pdf`
  - 8 pages.
  - Contains diploma programme groups and minimum grade requirements.
  - Text layer is extractable but highly compressed, so it needs block/category normalization.

## Subject Universe

The subject model must support official KCSE subject codes and alternatives.

Group I:

- English `101`
- Kiswahili `102`
- Mathematics Alternative A `121`
- Mathematics Alternative B `122`

Group II:

- Biology `231`
- Physics `232`
- Chemistry `233`
- Biology for the Blind `236`
- General Science `237`

Group III:

- History and Government `311`
- Geography `312`
- CRE `313`
- IRE `314`
- HRE `315`

Group IV:

- Home Science `441`
- Art and Design `442`
- Agriculture `443`
- Woodwork `444`
- Metalwork `445`
- Building Construction `446`
- Power Mechanics `447`
- Electricity `448`
- Drawing and Design `449`
- Aviation Technology `450`
- Computer Studies `451`

Group V:

- French `501`
- German `502`
- Arabic `503`
- Kenya Sign Language `504`
- Music `511`
- Business Studies `565`

The data model should also tolerate legacy or PDF abbreviations such as `MAT A`, `MAT B`, `ENG`, `KIS`, `PHY`, `CHE`, `BIO`, `AGR`, `BST`, `CMP`, `HAG`, and `GEO`.

## Grade Points

KCSE grades map to points:

| Grade | Points |
|---|---:|
| A | 12 |
| A- | 11 |
| B+ | 10 |
| B | 9 |
| B- | 8 |
| C+ | 7 |
| C | 6 |
| C- | 5 |
| D+ | 4 |
| D | 3 |
| D- | 2 |
| E | 1 |

Aggregate points must be computed from the best 7 subjects only, even if the student entered 8 or 9 subjects.

## Cluster Formula

For degree placement-style cluster scores:

```text
C = sqrt((r / 48) * (t / 84)) * 48
```

Where:

- `r` is the sum of the 4 cluster subject points.
- `t` is the sum of the student's best 7 subject points.
- `48` is the maximum possible points for 4 cluster subjects.
- `84` is the maximum possible points for 7 subjects.

Scores should be rounded to 3 decimal places.

Important implementation detail: many programmes have alternative subject requirements. The engine must find the best valid subject combination instead of assuming the first four listed subjects are fixed.

## System Architecture

```text
frontend/
  React + Vite + Tailwind user experience

backend/
  FastAPI API
  deterministic rules engine
  agent orchestrator
  PDF/report service

data/
  normalized JSON extracted from PDFs and curated career data

scripts/
  PDF extraction and data validation tools
```

Recommended MVP architecture:

```text
njia/
├── frontend/
│   ├── src/pages/
│   ├── src/components/
│   ├── src/hooks/
│   ├── src/utils/
│   └── package.json
├── backend/
│   ├── app/main.py
│   ├── app/routes/
│   ├── app/models/
│   ├── app/services/
│   ├── app/agents/
│   ├── app/data/
│   └── tests/
├── data/
│   ├── raw/
│   ├── extracted/
│   └── normalized/
├── scripts/
│   ├── extract_degree_programmes.py
│   ├── extract_diploma_requirements.py
│   └── validate_programmes.py
└── docs/
```

## Backend Services

Core deterministic services:

- `subject_catalog.py`
  - subject codes, names, groups, aliases.

- `grade_points.py`
  - grade-to-points mapping.
  - best-7 aggregate calculation.
  - mean-grade threshold helpers.

- `requirement_parser.py`
  - parses PDF requirement text like `MAT A(121):C+ PHY(232):C+ ENG(101)/KIS(102):C+`.
  - supports alternatives and minimum grade thresholds.

- `cluster_calculator.py`
  - computes weighted cluster score.
  - selects best valid subject combination.

- `eligibility_engine.py`
  - determines eligible, borderline, stretch, or not eligible.
  - checks mean grade and subject minimums.

- `cutoff_analyzer.py`
  - compares cutoff history.
  - returns rising, falling, stable, or unknown trend.

- `basket_strategy.py`
  - builds four recommended KUCCPS-style slots:
    - stretch
    - competitive
    - realistic
    - safety

- `pathway_planner.py`
  - maps degree misses to diploma options.
  - maps diploma misses to certificate/craft options.

## Agentic AI Layer

Agents should consume structured outputs from the deterministic services.

1. `EligibilityAgent`
   - Pure Python.
   - No LLM.
   - Produces scores, eligibility, gaps, and confidence.

2. `CareerFitAgent`
   - Starts as rules-based scoring.
   - Later adds sentence-transformers for semantic matching.

3. `StrategyAgent`
   - Builds basket recommendations.
   - Can be deterministic first, LLM-explained later.

4. `PathwayAgent`
   - Finds alternative diploma/certificate routes.

5. `CounselorAgent`
   - Uses an LLM.
   - Writes the final explanation from verified facts.
   - Must not invent eligibility, cutoffs, institutions, or salary data.

## API Contract

```http
GET /api/subjects
```

Returns subject catalog and grade options.

```http
POST /api/clusters/calculate
```

Input:

```json
{
  "grades": {
    "101": "B+",
    "102": "B",
    "121": "A-"
  }
}
```

Output:

```json
{
  "aggregate_points": 68,
  "best_7_subjects": ["121", "101", "102"],
  "clusters": [
    {
      "programme_group": "Engineering",
      "score": 39.263,
      "subjects_used": ["121", "232", "233", "101"],
      "confidence": "high"
    }
  ]
}
```

```http
POST /api/programmes/eligible
```

Returns programmes grouped by degree, diploma, certificate, and artisan where data exists.

```http
POST /api/basket/recommend
```

Returns four application slots with reasoning.

```http
POST /api/guidance/generate
```

Runs the agent orchestrator and streams a final guidance report.

```http
GET /api/reports/{session_id}/pdf
```

Generates a shareable PDF report.

## Frontend Flow

1. Grade Input
   - Student chooses subjects and grades.
   - English, Kiswahili, and one Mathematics option are guided but not hardcoded incorrectly.
   - Validate at least 7 subjects.

2. Academic Profile
   - Show mean-grade band and best-7 aggregate.
   - Show cluster scores and subject combinations used.

3. Programme Explorer
   - Search and filter by level, institution, programme area, cutoff trend, and eligibility status.
   - Show why each programme qualifies or fails.

4. Basket Builder
   - Student saves programmes.
   - System recommends a stronger 4-slot strategy.

5. Career Assessment
   - Short visual assessment.
   - Produces interest, value, work-style, and skill-confidence profile.

6. Guidance Report
   - AI-generated but fact-grounded.
   - Includes academic profile, course recommendations, basket strategy, career paths, pathways, and next steps.

## Build Sequence

### Phase 0: Data Extraction

1. Extract degree PDF text.
2. Parse programme rows.
3. Normalize subject requirements.
4. Extract diploma requirement blocks by category.
5. Produce `data/normalized/programmes.json`.
6. Add validation reports for unparsed or low-confidence rows.

### Phase 1: Rules Engine

1. Implement subject catalog.
2. Implement grade points and best-7 aggregate.
3. Implement requirement parser.
4. Implement cluster formula.
5. Implement eligibility classification.
6. Add tests using known examples.

### Phase 2: API

1. Scaffold FastAPI.
2. Add subject, cluster, programme, and basket endpoints.
3. Add Pydantic models.
4. Add backend tests.

### Phase 3: Frontend MVP

1. Scaffold React + Vite + Tailwind.
2. Build grade input screen.
3. Build academic profile screen.
4. Build programme explorer.
5. Build basket builder.

### Phase 4: Career Layer

1. Add assessment model.
2. Build visual assessment UI.
3. Add career profiles.
4. Match careers to courses and student profile.

### Phase 5: Agentic Report

1. Add LLM provider abstraction.
2. Add orchestrator.
3. Add tool functions over verified data.
4. Generate structured report sections.
5. Stream report to frontend.

### Phase 6: PDF and Polish

1. Add HTML report template.
2. Generate PDF.
3. Add disclaimer and data source labels.
4. Add mobile polish and loading states.
5. Prepare deployment.

## Tooling

Development:

- Python
- FastAPI
- Pydantic
- Pytest
- React
- Vite
- Tailwind CSS
- Lucide React
- Recharts

Data:

- pypdf for initial PDF text extraction.
- Custom parsing scripts for normalization.
- JSON for MVP storage.
- Supabase later, after the schema stabilizes.

AI:

- LLM provider abstraction.
- Start with one hosted LLM.
- Add sentence-transformers after deterministic eligibility is stable.

Deployment:

- Vercel for frontend.
- Render for backend.
- Supabase later for persistent user sessions and admin data editing.

## Key Risk Controls

- Always show that KUCCPS remains the official placement authority.
- Mark extracted data confidence per row.
- Do not let the LLM invent eligibility or cutoff values.
- Store raw source references for every programme.
- Build tests around best-7 aggregate, grade thresholds, subject alternatives, and cutoff comparison.
- Start with JSON before database migration.

