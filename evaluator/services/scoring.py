from typing import Any


CRITERION_WEIGHTS = {
    "C1": 20,
    "C2": 25,
    "C3": 25,
    "C4": 20,
    "C5": 10,
}


CRITERION_INDICATORS = {
    "C1": ["C1.a", "C1.b", "C1.c", "C1.d", "C1.e"],
    "C2": ["C2.a", "C2.b", "C2.c", "C2.d", "C2.e", "C2.f"],
    "C3": ["C3.a", "C3.b", "C3.c", "C3.d", "C3.e", "C3.f", "C3.g"],
    "C4": ["C4.a", "C4.b", "C4.c", "C4.d", "C4.e", "C4.f"],
    "C5": ["C5.a", "C5.b", "C5.c", "C5.d", "C5.e"],
}


def derive_criterion_level(
    criterion: str,
    criterion_data: dict[str, Any],
) -> int:
    """
    Independently derive a criterion level from indicator presence.

    The LLM-provided level is not trusted.
    """

    if criterion not in CRITERION_INDICATORS:
        raise ValueError(f"Unknown criterion: {criterion}")

    indicators = criterion_data.get("indicators")

    if not isinstance(indicators, list):
        raise ValueError(f"{criterion} indicators must be a list.")

    present_ids = set()

    for indicator in indicators:
        if not isinstance(indicator, dict):
            raise ValueError("Each indicator must be a dictionary.")

        indicator_id = indicator.get("id")

        if indicator_id not in CRITERION_INDICATORS[criterion]:
            raise ValueError(
                f"Invalid indicator ID for {criterion}: {indicator_id}"
            )

        if not isinstance(indicator.get("present"), bool):
            raise ValueError(
                f"Indicator {indicator_id} must have a boolean present value."
            )

        if indicator["present"]:
            present_ids.add(indicator_id)

    count = len(present_ids)

    technical_error = criterion_data.get("technical_error", False)

    if not isinstance(technical_error, bool):
        raise ValueError("technical_error must be a boolean.")

    if criterion == "C1":
        if count >= 4 and {"C1.b", "C1.c"}.issubset(present_ids):
            level = 4
        elif count >= 3 and "C1.b" in present_ids:
            level = 3
        elif count >= 2:
            level = 2
        elif count >= 1:
            level = 1
        else:
            level = 0

    elif criterion == "C2":
        if count >= 5 and {"C2.b", "C2.c"}.issubset(present_ids):
            level = 4
        elif count >= 4 and (
            "C2.b" in present_ids or "C2.c" in present_ids
        ):
            level = 3
        elif count >= 2:
            level = 2
        elif count >= 1:
            level = 1
        else:
            level = 0

    elif criterion == "C3":
        if (
            count >= 6
            and {"C3.c", "C3.d", "C3.e"}.issubset(present_ids)
        ):
            level = 4
        elif (
            count >= 4
            and "C3.c" in present_ids
            and (
                "C3.d" in present_ids or "C3.e" in present_ids
            )
        ):
            level = 3
        elif count >= 2:
            level = 2
        elif count >= 1:
            level = 1
        else:
            level = 0

    elif criterion == "C4":
        if count >= 5 and "C4.c" in present_ids:
            level = 4
        elif count >= 4 and "C4.c" in present_ids:
            level = 3
        elif count >= 2:
            level = 2
        elif count >= 1:
            level = 1
        else:
            level = 0

    else:  # C5
        if count == 5:
            level = 4
        elif count == 4:
            level = 3
        elif count == 3:
            level = 2
        elif count >= 1:
            level = 1
        else:
            level = 0

    if technical_error:
        level = min(level, 3)

    return level


def calculate_criterion_marks(level: float, weight: int) -> float:
    """Calculate marks using the official rubric formula."""

    if (
        not isinstance(level, (int, float))
        or isinstance(level, bool)
    ):
        raise TypeError("Level must be a number.")

    if not 0 <= level <= 4:
        raise ValueError("Level must be between 0 and 4.")

    if weight not in CRITERION_WEIGHTS.values():
        raise ValueError("Invalid criterion weight.")

    return round(weight * level / 4, 2)


def determine_performance_band(total: float) -> str:
    """Determine the performance band from the total score."""

    if not 0 <= total <= 100:
        raise ValueError("Total score must be between 0 and 100.")

    if total >= 80:
        return "Distinguished"
    elif total >= 65:
        return "Proficient"
    elif total >= 50:
        return "Competent"
    else:
        return "Not Yet Competent"


def calculate_total_score(
    criteria: dict[str, Any],
    criterion_levels: dict[str, float] | None = None,
) -> dict[str, Any]:
    """
    Calculate criterion marks and total score.

    If averaged criterion levels are provided, use them.
    Otherwise, derive levels independently from indicators.
    """

    if set(criteria.keys()) != set(CRITERION_WEIGHTS.keys()):
        raise ValueError("All criteria C1, C2, C3, C4 and C5 are required.")

    if criterion_levels is not None:
        if set(criterion_levels.keys()) != set(CRITERION_WEIGHTS.keys()):
            raise ValueError("Levels for all five criteria are required.")

    results = {}
    total = 0.0

    for criterion, weight in CRITERION_WEIGHTS.items():

        if criterion_levels is None:
            level = derive_criterion_level(
                criterion,
                criteria[criterion],
            )
        else:
            level = criterion_levels[criterion]

        marks = calculate_criterion_marks(level, weight)

        results[criterion] = {
            "weight": weight,
            "level": level,
            "marks": marks,
        }

        total += (weight * level / 4)

    total = round(total, 2)

    return {
        "criteria": results,
        "total": total,
        "band": determine_performance_band(total),
    }


def determine_ga_attainment(
    criteria: dict[str, Any],
    criterion_levels: dict[str, float] | None = None,
) -> dict[str, bool]:
    """
    Determine graduate attribute attainment.

    Uses averaged levels when provided.
    Otherwise, derives levels from indicators.

    GA1 corresponds to C1.
    GA2 corresponds to C2.
    GA3 corresponds to C3.
    GA4 corresponds to C4.
    """

    if criterion_levels is None:
        levels = {
            criterion: derive_criterion_level(
                criterion,
                criteria[criterion],
            )
            for criterion in ["C1", "C2", "C3", "C4"]
        }
    else:
        levels = criterion_levels

    return {
        "GA1": levels["C1"] >= 2,
        "GA2": levels["C2"] >= 2,
        "GA3": levels["C3"] >= 2,
        "GA4": levels["C4"] >= 2,
    }