from typing import Any


CRITERIA = ["C1", "C2", "C3", "C4", "C5"]

BAND_BOUNDARIES = [50, 65, 80]


def compare_evaluation_levels(
    first: dict[str, Any],
    second: dict[str, Any],
) -> dict[str, Any]:
    """Compare criterion levels from two LLM evaluations."""

    differences = {}
    requires_human_review = False

    for criterion in CRITERIA:
        first_level = first["criteria"][criterion]["level"]
        second_level = second["criteria"][criterion]["level"]

        difference = abs(first_level - second_level)

        differences[criterion] = {
            "first_level": first_level,
            "second_level": second_level,
            "difference": difference,
        }

        if difference > 1:
            requires_human_review = True

    return {
        "differences": differences,
        "requires_human_review": requires_human_review,
    }


def check_band_boundary(total: float) -> bool:
    """Check whether the total is within 3 marks of a band boundary."""

    return any(
        abs(total - boundary) <= 3
        for boundary in BAND_BOUNDARIES
    )


def generate_moderation_flags(
    evaluation: dict[str, Any],
    comparison: dict[str, Any] | None = None,
) -> dict[str, bool]:
    """Generate moderation flags for an evaluation."""

    flags = evaluation.get("flags", {})

    moderation_flags = {
        "off_topic": flags.get("off_topic", False),
        "examiner_directed": flags.get("examiner_directed", False),
        "copied_scenario": flags.get("copied_share_pct", 0) > 50,
        "low_confidence": flags.get("low_confidence", False),
        "near_band_boundary": check_band_boundary(
            evaluation.get("total", 0)
        ),
        "llm_disagreement": False,
    }

    if comparison is not None:
        moderation_flags["llm_disagreement"] = (
            comparison["requires_human_review"]
        )

    return moderation_flags


def requires_human_moderation(
    moderation_flags: dict[str, bool],
) -> bool:
    """Determine whether human moderation is required."""

    return any(moderation_flags.values())