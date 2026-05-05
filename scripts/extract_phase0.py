from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
DEGREE_PDF = ROOT / "DEGREE_PROGRAMMES_2025.pdf"
DEGREE_CUTOFFS_PDF = ROOT / "DEGREE_CUTOFFS_14_07_2025.pdf"
DIPLOMA_PDF = ROOT / "Diploma_Requirements_and_Programmes.pdf"
RAW_DIR = ROOT / "data" / "raw"
EXTRACTED_DIR = ROOT / "data" / "extracted"
NORMALIZED_DIR = ROOT / "data" / "normalized"

GRADE_RE = r"A-|B\+|B-|C\+|C-|D\+|D-|A|B|C|D|E"
SUBJECT_REQ_RE = re.compile(
    rf"((?:[A-Z][A-Z ]{{1,8}}\(\d{{3}}\)(?:/[A-Z][A-Z ]{{1,8}}\(\d{{3}}\))*))\s*:\s*({GRADE_RE})"
)
YEAR_VALUE = r"\d{1,2}(?:\.\d{1,3})?"
YEAR_PAIR_RE = re.compile(rf"(?P<c2023>{YEAR_VALUE}|-)\s*(?P<c2022>{YEAR_VALUE}|-)")
ROW_START_RE = re.compile(r"(?m)(?=^\s*\d+\s*\d{4}[A-Z0-9]\d{2}\b)")
CUTOFF_ROW_START_RE = re.compile(r"(?=(?P<row>\d{1,3})(?P<code>\d{4}[A-Z0-9]\d{2})(?=[A-Z]))")
CUTOFF_YEARS = tuple(str(year) for year in range(2018, 2025))


SUBJECT_ALIASES = {
    "ENG": "English",
    "KIS": "Kiswahili",
    "MAT A": "Mathematics Alternative A",
    "MAT B": "Mathematics Alternative B",
    "BIO": "Biology",
    "PHY": "Physics",
    "CHE": "Chemistry",
    "HAG": "History and Government",
    "GEO": "Geography",
    "CRE": "Christian Religious Education",
    "IRE": "Islamic Religious Education",
    "HRE": "Hindu Religious Education",
    "HSC": "Home Science",
    "ARD": "Art and Design",
    "AGR": "Agriculture",
    "CMP": "Computer Studies",
    "FRE": "French",
    "GER": "German",
    "ARB": "Arabic",
    "KSL": "Kenya Sign Language",
    "MUC": "Music",
    "BST": "Business Studies",
}


KNOWN_INSTITUTION_TOKENS = {
    "AFRICA",
    "BOMET",
    "CATHOLIC",
    "CHUKA",
    "CO-OPERATIVE",
    "DAYSTAR",
    "DEDAN",
    "EGERTON",
    "GARISSA",
    "JARAMOGI",
    "JOMO",
    "KABARAK",
    "KARATINA",
    "KCA",
    "KENYA",
    "KENYATTA",
    "KIBABII",
    "KIRINYAGA",
    "KISII",
    "KOITALEEL",
    "LAIKIPIA",
    "MACHAKOS",
    "MASENO",
    "MASINDE",
    "MERU",
    "MOI",
    "MOUNT",
    "MULTIMEDIA",
    "MURANG'A",
    "OPEN",
    "PWANI",
    "RONGO",
    "SOUTH",
    "TAITA",
    "TECHNICAL",
    "THARAKA",
    "TOM",
    "TURKANA",
    "UNIVERSITY",
}


PROGRAMME_STARTERS = (
    "BACHELOR",
    "DIPLOMA",
    "CERTIFICATE",
)


@dataclass
class ParsedDegreeProgramme:
    source: str
    source_page: int
    row_number: int | None
    programme_code: str | None
    institution_name: str | None
    programme_name: str | None
    cutoff_2023: float | None
    cutoff_2022: float | None
    subject_requirements: list[dict]
    raw_requirement_text: str
    raw_text: str
    confidence: str
    warnings: list[str]


@dataclass
class ParsedDiplomaBlock:
    source: str
    source_page: int
    category: str
    requirement_text: str
    programmes: list[str]
    raw_text: str
    confidence: str
    warnings: list[str]


@dataclass
class ParsedDegreeCutoffProgramme:
    source: str
    source_page: int
    row_number: int | None
    programme_code: str | None
    institution_name: str | None
    programme_name: str | None
    cutoffs: dict[str, float | None]
    raw_text: str
    confidence: str
    warnings: list[str]


def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s+", "\n", text)
    return text.strip()


def ensure_dirs() -> None:
    for directory in (RAW_DIR, EXTRACTED_DIR, NORMALIZED_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def extract_pdf_pages(pdf_path: Path) -> list[str]:
    reader = PdfReader(str(pdf_path))
    pages = []
    for page in reader.pages:
        pages.append(clean_text(page.extract_text() or ""))
    return pages


def save_raw_pages(name: str, pages: list[str]) -> None:
    combined = []
    for index, text in enumerate(pages, start=1):
        page_path = RAW_DIR / f"{name}_page_{index:03}.txt"
        page_path.write_text(text, encoding="utf-8")
        combined.append(f"\n\n--- PAGE {index} ---\n{text}")
    (RAW_DIR / f"{name}_all.txt").write_text("".join(combined).strip(), encoding="utf-8")


def parse_subject_requirements(text: str) -> list[dict]:
    requirements = []
    compact = re.sub(r"\s+", " ", text)
    for match in SUBJECT_REQ_RE.finditer(compact):
        alternatives = []
        for subject in match.group(1).split("/"):
            subject_match = re.match(r"(?P<abbr>[A-Z][A-Z ]{1,8})\((?P<code>\d{3})\)", subject.strip())
            if not subject_match:
                continue
            abbr = subject_match.group("abbr").strip()
            alternatives.append(
                {
                    "code": subject_match.group("code"),
                    "abbr": abbr,
                    "name": SUBJECT_ALIASES.get(abbr, abbr),
                }
            )
        requirements.append({"alternatives": alternatives, "minimum_grade": match.group(2)})
    return requirements


def strip_header(text: str) -> str:
    lines = []
    skipping = False
    for line in text.splitlines():
        if "2025/2026 DEGREE PROGRAMMES" in line:
            skipping = True
            continue
        if skipping and "SUBJECT 1 SUBJECT 2 SUBJECT 3 SUBJECT 4" in line:
            skipping = False
            continue
        if line.strip() in {"#", "PROG", "CODE INSTITUTION NAME PROGRAMME NAME CUTOFF - 2023 CUTOFF - 2022 SUBJECT 1 SUBJECT 2 SUBJECT 3 SUBJECT 4"}:
            continue
        lines.append(line)
    return "\n".join(lines)


def split_degree_rows(page_text: str) -> Iterable[str]:
    body = strip_header(page_text)
    parts = [part.strip() for part in ROW_START_RE.split(body) if part.strip()]
    for part in parts:
        if re.search(r"^\s*\d+\s*\d{4}[A-Z0-9]\d{2}\b", part):
            yield part


def split_cutoff_rows(page_text: str) -> Iterable[str]:
    body = re.sub(r"2025/2026 DEGREE PROGRAMME CUT OFFS.*?ISO 9001:2015 Certified", " ", page_text, flags=re.S)
    body = re.sub(
        r"#PROG CODEINSTITUTION NAME PROGRAMME NAME 2018 CUTOFF2019 CUTOFF2020 CUTOFF2021 CUTOFF2022 CUTOFF2023 CUTOFF2024 CUTOFF",
        " ",
        body,
    )
    body = re.sub(r"\s+", " ", body).strip()
    raw_matches = list(CUTOFF_ROW_START_RE.finditer(body))
    matches = []
    for match in raw_matches:
        if matches and match.start() - matches[-1].start() < 30:
            continue
        matches.append(match)
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        chunk = body[start:end].strip()
        if chunk:
            yield chunk


def first_programme_index(words: list[str]) -> int | None:
    for index, word in enumerate(words):
        if word in PROGRAMME_STARTERS:
            return index
    return None


def split_institution_programme(before_cutoff: str) -> tuple[str | None, str | None, list[str]]:
    warnings = []
    before_cutoff = re.sub(r"(UNIVERSITY|COLLEGE|KENYA|TECHNOLOGY)(BACHELOR)", r"\1 \2", before_cutoff)
    before_cutoff = re.sub(r"([A-Z])(?=BACHELOR)", r"\1 ", before_cutoff)
    words = before_cutoff.split()
    if len(words) < 2:
        return None, None, ["too_few_words_before_cutoff"]

    starter_index = first_programme_index(words)
    if starter_index is not None and starter_index > 0:
        institution = " ".join(words[:starter_index])
        programme = " ".join(words[starter_index:])
        return institution, programme, warnings

    best_index = None
    for index, word in enumerate(words[1:], start=1):
        if word not in KNOWN_INSTITUTION_TOKENS:
            best_index = index
            break
    if best_index is None:
        warnings.append("could_not_split_institution_programme")
        return before_cutoff, None, warnings

    institution = " ".join(words[:best_index])
    programme = " ".join(words[best_index:])
    warnings.append("heuristic_institution_split")
    return institution, programme, warnings


def parse_cutoff_compact_values(text: str, expected: int = 7) -> tuple[list[float | None], int] | None:
    compact = re.sub(r"\s+", "", text)

    def candidates_at(index: int) -> list[tuple[float | None, int, int]]:
        if index >= len(compact):
            return []
        if compact[index] == "-":
            return [(None, index + 1, 2)]

        candidates = []
        for end in range(index + 1, min(len(compact), index + 7) + 1):
            token = compact[index:end]
            if not re.fullmatch(r"\d{1,2}(?:\.\d{1,3})?", token):
                continue
            if "." not in token and len(token) > 2:
                continue
            value = float(token)
            if 10 <= value <= 48:
                decimals = len(token.split(".", 1)[1]) if "." in token else 0
                score = 10 + decimals
                candidates.append((value, end, score))
        return candidates

    from functools import lru_cache

    @lru_cache(maxsize=None)
    def parse_from(index: int, remaining: int):
        if remaining == 0:
            return ([], 0)
        best = None
        for value, end, score in candidates_at(index):
            parsed = parse_from(end, remaining - 1)
            if parsed is None:
                continue
            values, child_score = parsed
            candidate = ([value] + values, score + child_score)
            if best is None or candidate[1] > best[1]:
                best = candidate
        return best

    for start in range(0, len(compact)):
        parsed = parse_from(start, expected)
        if parsed is not None:
            values, _score = parsed
            raw_prefix = compact[:start]
            prefix_end = _find_prefix_end(text, raw_prefix)
            return values, prefix_end
    return None


def _find_prefix_end(original: str, compact_prefix: str) -> int:
    if not compact_prefix:
        return 0
    compact_seen = []
    for index, char in enumerate(original):
        if not char.isspace():
            compact_seen.append(char)
        if "".join(compact_seen) == compact_prefix:
            return index + 1
    return len(original)


def parse_cutoff_row(raw: str, page_number: int) -> ParsedDegreeCutoffProgramme:
    warnings = []
    flattened = re.sub(r"\s+", " ", raw).strip()
    start_match = re.match(r"^(?P<row>\d{1,3})(?P<code>\d{4}[A-Z0-9]\d{2})(?P<rest>.+)$", flattened)
    if not start_match:
        return ParsedDegreeCutoffProgramme(
            source=DEGREE_CUTOFFS_PDF.name,
            source_page=page_number,
            row_number=None,
            programme_code=None,
            institution_name=None,
            programme_name=None,
            cutoffs={year: None for year in CUTOFF_YEARS},
            raw_text=raw,
            confidence="low",
            warnings=["cutoff_row_start_not_parsed"],
        )

    rest = start_match.group("rest").strip()
    parsed_cutoffs = parse_cutoff_compact_values(rest, len(CUTOFF_YEARS))
    if parsed_cutoffs is None:
        before_cutoffs = rest
        cutoff_values = [None for _year in CUTOFF_YEARS]
        warnings.append("cutoff_history_not_parsed")
    else:
        cutoff_values, split_index = parsed_cutoffs
        before_cutoffs = rest[:split_index].strip()

    institution, programme, split_warnings = split_institution_programme(before_cutoffs)
    warnings.extend(split_warnings)
    if not institution:
        warnings.append("institution_name_missing")
    if not programme:
        warnings.append("programme_name_missing")

    confidence = "high"
    if warnings:
        confidence = "medium"
    if any(w in warnings for w in ["cutoff_row_start_not_parsed", "cutoff_history_not_parsed", "programme_name_missing"]):
        confidence = "low"

    return ParsedDegreeCutoffProgramme(
        source=DEGREE_CUTOFFS_PDF.name,
        source_page=page_number,
        row_number=int(start_match.group("row")),
        programme_code=start_match.group("code"),
        institution_name=institution,
        programme_name=programme,
        cutoffs={year: value for year, value in zip(CUTOFF_YEARS, cutoff_values)},
        raw_text=raw,
        confidence=confidence,
        warnings=warnings,
    )


def parse_degree_cutoff_programmes(pages: list[str]) -> list[ParsedDegreeCutoffProgramme]:
    rows = []
    for page_number, text in enumerate(pages, start=1):
        for raw_row in split_cutoff_rows(text):
            rows.append(parse_cutoff_row(raw_row, page_number))
    return rows


def parse_degree_row(raw: str, page_number: int) -> ParsedDegreeProgramme:
    warnings = []
    flattened = re.sub(r"\s+", " ", raw).strip()

    start_match = re.match(r"^\s*(?P<row>\d+)\s*(?P<code>\d{4}[A-Z0-9]\d{2})\s+(?P<rest>.+)$", flattened)
    if not start_match:
        return ParsedDegreeProgramme(
            source=DEGREE_PDF.name,
            source_page=page_number,
            row_number=None,
            programme_code=None,
            institution_name=None,
            programme_name=None,
            cutoff_2023=None,
            cutoff_2022=None,
            subject_requirements=[],
            raw_requirement_text="",
            raw_text=raw,
            confidence="low",
            warnings=["row_start_not_parsed"],
        )

    rest = start_match.group("rest")
    year_match = YEAR_PAIR_RE.search(rest)
    if not year_match:
        warnings.append("cutoff_pair_not_found")
        before_cutoff = rest
        after_cutoff = ""
        cutoff_2023 = None
        cutoff_2022 = None
    else:
        before_cutoff = rest[: year_match.start()].strip()
        after_cutoff = rest[year_match.end() :].strip()
        cutoff_2023 = None if year_match.group("c2023") == "-" else float(year_match.group("c2023"))
        cutoff_2022 = None if year_match.group("c2022") == "-" else float(year_match.group("c2022"))

    institution, programme, split_warnings = split_institution_programme(before_cutoff)
    warnings.extend(split_warnings)

    subject_requirements = parse_subject_requirements(after_cutoff)
    if after_cutoff and not subject_requirements:
        warnings.append("requirements_text_not_parsed")
    if not programme:
        warnings.append("programme_name_missing")
    if not institution:
        warnings.append("institution_name_missing")

    confidence = "high"
    if warnings:
        confidence = "medium"
    if any(w in warnings for w in ["row_start_not_parsed", "cutoff_pair_not_found", "programme_name_missing"]):
        confidence = "low"

    return ParsedDegreeProgramme(
        source=DEGREE_PDF.name,
        source_page=page_number,
        row_number=int(start_match.group("row")),
        programme_code=start_match.group("code"),
        institution_name=institution,
        programme_name=programme,
        cutoff_2023=cutoff_2023,
        cutoff_2022=cutoff_2022,
        subject_requirements=subject_requirements,
        raw_requirement_text=after_cutoff,
        raw_text=raw,
        confidence=confidence,
        warnings=warnings,
    )


def parse_degree_programmes(pages: list[str]) -> list[ParsedDegreeProgramme]:
    rows = []
    for page_number, text in enumerate(pages, start=1):
        for raw_row in split_degree_rows(text):
            rows.append(parse_degree_row(raw_row, page_number))
    return rows


DIPLOMA_CATEGORIES = [
    "ENGINEERING",
    "TECHNICAL",
    "COMPUTING",
    "BUSINESS",
    "TOURISM AND HOTEL MANAGEMENT",
    "CLOTH AND TEXTILE",
    "HEALTH SCIENCES",
    "SCIENCES",
    "EDUCATION (SCIENCE)",
    "EDUCATION (ARTS)",
    "HUMANITIES",
]


def split_before_programmes(block: str) -> tuple[str, str]:
    marker = "DIPLOMA IN "
    index = block.find(marker)
    if index == -1:
        return block.strip(), ""
    return block[:index].strip(), block[index:].strip()


def split_diploma_programmes(text: str) -> list[str]:
    if not text:
        return []
    text = re.sub(r"\bDIPLOMAIN\b", "DIPLOMA IN", text)
    text = re.sub(r"(?<!^)(?=DIPLOMA)", " ", text)
    text = re.sub(r"\s+", " ", text)
    starts = [m.start() for m in re.finditer(r"DIPLOMA", text)]
    programmes = []
    for index, start in enumerate(starts):
        end = starts[index + 1] if index + 1 < len(starts) else len(text)
        programme = text[start:end].strip(" .")
        if programme and programme not in programmes:
            programmes.append(programme)
    return programmes


def parse_diploma_blocks(pages: list[str]) -> list[ParsedDiplomaBlock]:
    text = "\n".join(pages)
    text = re.sub(
        r"NB: Compulsory subjects \(English, Kiswahili, Math\) will be employed as a measure of merit where mean grade is provided as the only Entry Requirement\.",
        " ",
        text,
    )
    text = re.sub(r"\s+", " ", text).strip()

    category_pattern = re.compile(
        "(" + "|".join(re.escape(category) for category in DIPLOMA_CATEGORIES if category != "ENGINEERING") + r")(?=\s*Mean Grade)"
    )
    matches = []
    engineering_match = re.search(r"REQUIREMENTS\s*(ENGINEERING)(?=\s*Mean Grade)", text)
    if engineering_match:
        matches.append(("ENGINEERING", engineering_match.start(1), engineering_match.end(1)))
    matches.extend((match.group(0), match.start(), match.end()) for match in category_pattern.finditer(text))
    matches.sort(key=lambda item: item[1])
    blocks = []
    for index, (category, _match_start, match_end) in enumerate(matches):
        start = match_end
        end = matches[index + 1][1] if index + 1 < len(matches) else len(text)
        category_body = text[start:end].strip()
        requirement_chunks = [
            chunk.strip()
            for chunk in re.split(r"(?=Mean Grade)", category_body)
            if chunk.strip()
        ]
        if not requirement_chunks:
            requirement_chunks = [category_body]
        for raw_block in requirement_chunks:
            requirement_text, programme_text = split_before_programmes(raw_block)
            programmes = split_diploma_programmes(programme_text)
            warnings = []
            if not requirement_text:
                warnings.append("requirement_text_missing")
            if not programmes:
                warnings.append("programmes_missing")
            confidence = "high" if not warnings else "medium"
            blocks.append(
                ParsedDiplomaBlock(
                    source=DIPLOMA_PDF.name,
                    source_page=1,
                    category=category,
                    requirement_text=requirement_text,
                    programmes=programmes,
                    raw_text=raw_block,
                    confidence=confidence,
                    warnings=warnings,
                )
            )
    return blocks


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def build_validation_summary(
    degree_programmes: list[dict], diploma_blocks: list[ParsedDiplomaBlock], degree_cutoffs: list[ParsedDegreeCutoffProgramme]
) -> dict:
    degree_warning_counts: dict[str, int] = {}
    for row in degree_programmes:
        for warning in row.get("warnings", []):
            degree_warning_counts[warning] = degree_warning_counts.get(warning, 0) + 1

    cutoff_warning_counts: dict[str, int] = {}
    for row in degree_cutoffs:
        for warning in row.warnings:
            cutoff_warning_counts[warning] = cutoff_warning_counts.get(warning, 0) + 1

    diploma_warning_counts: dict[str, int] = {}
    for block in diploma_blocks:
        for warning in block.warnings:
            diploma_warning_counts[warning] = diploma_warning_counts.get(warning, 0) + 1

    return {
        "degree": {
            "total_rows": len(degree_programmes),
            "confidence_counts": count_by_confidence(row.get("confidence", "unknown") for row in degree_programmes),
            "warning_counts": degree_warning_counts,
            "sample_low_confidence": [
                row
                for row in degree_programmes
                if row.get("confidence") == "low"
            ][:10],
        },
        "degree_cutoffs": {
            "total_rows": len(degree_cutoffs),
            "confidence_counts": count_by_confidence(row.confidence for row in degree_cutoffs),
            "warning_counts": cutoff_warning_counts,
        },
        "diploma": {
            "total_blocks": len(diploma_blocks),
            "total_programmes": sum(len(block.programmes) for block in diploma_blocks),
            "confidence_counts": count_by_confidence(block.confidence for block in diploma_blocks),
            "warning_counts": diploma_warning_counts,
            "blocks": [
                {
                    "category": block.category,
                    "programme_count": len(block.programmes),
                    "confidence": block.confidence,
                    "warnings": block.warnings,
                }
                for block in diploma_blocks
            ],
        },
    }


def count_by_confidence(values: Iterable[str]) -> dict[str, int]:
    counts = {"high": 0, "medium": 0, "low": 0}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return counts


def merge_degree_cutoffs_with_requirements(
    cutoff_rows: list[ParsedDegreeCutoffProgramme], requirement_rows: list[ParsedDegreeProgramme]
) -> list[dict]:
    requirements_by_code = {row.programme_code: row for row in requirement_rows if row.programme_code}
    merged = []
    for row in cutoff_rows:
        requirement_row = requirements_by_code.get(row.programme_code)
        warnings = list(row.warnings)
        if requirement_row is None:
            warnings.append("requirements_not_found_in_old_pdf")
            subject_requirements = []
            raw_requirement_text = ""
            requirement_confidence = "missing"
        else:
            subject_requirements = requirement_row.subject_requirements
            raw_requirement_text = requirement_row.raw_requirement_text
            requirement_confidence = requirement_row.confidence
            warnings.extend(f"requirements:{warning}" for warning in requirement_row.warnings)

        confidence = row.confidence
        if "requirements_not_found_in_old_pdf" in warnings and confidence == "high":
            confidence = "medium"
        if row.confidence == "low":
            confidence = "low"

        merged.append(
            {
                "source": row.source,
                "source_page": row.source_page,
                "row_number": row.row_number,
                "programme_code": row.programme_code,
                "institution_name": row.institution_name,
                "programme_name": row.programme_name,
                "cutoff_2024": row.cutoffs.get("2024"),
                "cutoff_2023": row.cutoffs.get("2023"),
                "cutoff_2022": row.cutoffs.get("2022"),
                "cutoffs": row.cutoffs,
                "subject_requirements": subject_requirements,
                "raw_requirement_text": raw_requirement_text,
                "requirement_confidence": requirement_confidence,
                "raw_text": row.raw_text,
                "confidence": confidence,
                "warnings": warnings,
            }
        )
    return merged


def main() -> None:
    ensure_dirs()

    degree_pages = extract_pdf_pages(DEGREE_PDF)
    degree_cutoff_pages = extract_pdf_pages(DEGREE_CUTOFFS_PDF) if DEGREE_CUTOFFS_PDF.exists() else []
    diploma_pages = extract_pdf_pages(DIPLOMA_PDF)

    save_raw_pages("degree_programmes_2025", degree_pages)
    if degree_cutoff_pages:
        save_raw_pages("degree_cutoffs_14_07_2025", degree_cutoff_pages)
    save_raw_pages("diploma_requirements_and_programmes", diploma_pages)

    degree_requirement_programmes = parse_degree_programmes(degree_pages)
    degree_cutoff_programmes = parse_degree_cutoff_programmes(degree_cutoff_pages) if degree_cutoff_pages else []
    degree_programmes = (
        merge_degree_cutoffs_with_requirements(degree_cutoff_programmes, degree_requirement_programmes)
        if degree_cutoff_programmes
        else [asdict(row) for row in degree_requirement_programmes]
    )
    diploma_blocks = parse_diploma_blocks(diploma_pages)

    write_json(EXTRACTED_DIR / "degree_requirements_2025.json", [asdict(row) for row in degree_requirement_programmes])
    if degree_cutoff_programmes:
        write_json(EXTRACTED_DIR / "degree_cutoffs_14_07_2025.json", [asdict(row) for row in degree_cutoff_programmes])
    write_json(EXTRACTED_DIR / "degree_programmes_2025.json", degree_programmes)
    write_json(EXTRACTED_DIR / "diploma_requirement_blocks.json", [asdict(block) for block in diploma_blocks])

    normalized = {
        "degree_programmes": degree_programmes,
        "diploma_requirement_blocks": [asdict(block) for block in diploma_blocks],
    }
    write_json(NORMALIZED_DIR / "programmes_phase0.json", normalized)

    summary = build_validation_summary(degree_programmes, diploma_blocks, degree_cutoff_programmes)
    write_json(NORMALIZED_DIR / "phase0_validation_summary.json", summary)

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
