from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Subject:
    code: str
    name: str
    group: str
    aliases: tuple[str, ...]


SUBJECTS: dict[str, Subject] = {
    "101": Subject("101", "English", "I", ("ENG", "ENGLISH")),
    "102": Subject("102", "Kiswahili", "I", ("KIS", "KISW", "KISWAHILI")),
    "121": Subject("121", "Mathematics Alternative A", "I", ("MAT A", "MATH A", "MATHEMATICS A", "MATHS")),
    "122": Subject("122", "Mathematics Alternative B", "I", ("MAT B", "MATH B", "MATHEMATICS B")),
    "231": Subject("231", "Biology", "II", ("BIO", "BIOLOGICAL SCIE", "BIOLOGICAL SCIENCE")),
    "232": Subject("232", "Physics", "II", ("PHY", "PHYSICS")),
    "233": Subject("233", "Chemistry", "II", ("CHE", "CHEM", "CHEMISTRY")),
    "236": Subject("236", "Biology for the Blind", "II", ("BIO BLIND", "BIOLOGY FOR THE BLIND")),
    "237": Subject("237", "General Science", "II", ("GSC", "GENERAL SCIENCE")),
    "311": Subject("311", "History and Government", "III", ("HAG", "HIST", "HISTORY")),
    "312": Subject("312", "Geography", "III", ("GEO", "GEOGRAPHY")),
    "313": Subject("313", "Christian Religious Education", "III", ("CRE",)),
    "314": Subject("314", "Islamic Religious Education", "III", ("IRE",)),
    "315": Subject("315", "Hindu Religious Education", "III", ("HRE",)),
    "441": Subject("441", "Home Science", "IV", ("HSC", "HOME SCIENCE")),
    "442": Subject("442", "Art and Design", "IV", ("ARD", "ART", "ART AND DESIGN")),
    "443": Subject("443", "Agriculture", "IV", ("AGR", "AGRI", "AGRICULTURE")),
    "444": Subject("444", "Woodwork", "IV", ("WWK", "WOODWORK")),
    "445": Subject("445", "Metalwork", "IV", ("MWK", "METALWORK")),
    "446": Subject("446", "Building Construction", "IV", ("BC", "BUILDING CONSTRUCTION")),
    "447": Subject("447", "Power Mechanics", "IV", ("PM", "POWER MECHANICS")),
    "448": Subject("448", "Electricity", "IV", ("ELEC", "ELECTRICITY")),
    "449": Subject("449", "Drawing and Design", "IV", ("DND", "DRAWING AND DESIGN")),
    "450": Subject("450", "Aviation Technology", "IV", ("AVT", "AVIATION TECHNOLOGY")),
    "451": Subject("451", "Computer Studies", "IV", ("CMP", "COMP", "COMPUTER", "COMPUTER STUDIES")),
    "501": Subject("501", "French", "V", ("FRE", "FRENCH")),
    "502": Subject("502", "German", "V", ("GER", "GERMAN")),
    "503": Subject("503", "Arabic", "V", ("ARB", "ARABIC")),
    "504": Subject("504", "Kenya Sign Language", "V", ("KSL", "KENYA SIGN LANGUAGE")),
    "511": Subject("511", "Music", "V", ("MUC", "MUSIC")),
    "565": Subject("565", "Business Studies", "V", ("BST", "BUS", "BUSINESS", "BUSINESS STUDIES")),
}


ALIAS_TO_CODE: dict[str, str] = {}
for code, subject in SUBJECTS.items():
    ALIAS_TO_CODE[code] = code
    ALIAS_TO_CODE[subject.name.upper()] = code
    for alias in subject.aliases:
        ALIAS_TO_CODE[alias.upper()] = code


def normalize_subject_code(value: str) -> str:
    key = " ".join(value.upper().strip().split())
    if key not in ALIAS_TO_CODE:
        raise KeyError(f"Unknown KCSE subject: {value}")
    return ALIAS_TO_CODE[key]


def subject_name(code_or_alias: str) -> str:
    return SUBJECTS[normalize_subject_code(code_or_alias)].name
