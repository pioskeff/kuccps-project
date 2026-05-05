from __future__ import annotations


def cutoff_trend(cutoff_2023: float | None, cutoff_2022: float | None) -> dict:
    if cutoff_2023 is None or cutoff_2022 is None:
        return {"direction": "unknown", "delta": None, "label": "trend unknown"}

    delta = round(cutoff_2023 - cutoff_2022, 3)
    if delta >= 1:
        direction = "rising"
        label = "more competitive"
    elif delta <= -1:
        direction = "falling"
        label = "less competitive"
    else:
        direction = "stable"
        label = "stable competition"

    return {"direction": direction, "delta": delta, "label": label}


def latest_cutoff(row: dict) -> float | None:
    for year in ("2024", "2023", "2022", "2021", "2020", "2019", "2018"):
        cutoffs = row.get("cutoffs") or {}
        if cutoffs.get(year) is not None:
            return cutoffs[year]
        value = row.get(f"cutoff_{year}")
        if value is not None:
            return value
    return None


def latest_trend(row: dict) -> dict:
    cutoffs = row.get("cutoffs") or {}
    ordered = []
    for year in ("2024", "2023", "2022", "2021", "2020", "2019", "2018"):
        value = cutoffs.get(year)
        if value is None:
            value = row.get(f"cutoff_{year}")
        if value is not None:
            ordered.append((year, value))
        if len(ordered) == 2:
            break

    if len(ordered) < 2:
        return {"direction": "unknown", "delta": None, "label": "trend unknown"}

    latest_year, latest_value = ordered[0]
    previous_year, previous_value = ordered[1]
    trend = cutoff_trend(latest_value, previous_value)
    trend["latest_year"] = latest_year
    trend["previous_year"] = previous_year
    return trend
