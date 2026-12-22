from evaluator.services.moderation import (
    compare_evaluation_levels,
    check_band_boundary,
    generate_moderation_flags,
    requires_human_moderation,
)


def create_evaluation(levels=None, flags=None, total=70):
    if levels is None:
        levels = {
            "C1": 3,
            "C2": 3,
            "C3": 3,
            "C4": 3,
            "C5": 3,
        }

    if flags is None:
        flags = {
            "off_topic": False,
            "examiner_directed": False,
            "copied_share_pct": 0,
            "low_confidence": False,
        }

    return {
        "criteria": {
            criterion: {"level": level}
            for criterion, level in levels.items()
        },
        "flags": flags,
        "total": total,
    }


def test_same_levels_do_not_require_review():
    first = create_evaluation()
    second = create_evaluation()

    result = compare_evaluation_levels(first, second)

    assert result["requires_human_review"] is False


def test_difference_greater_than_one_requires_review():
    first = create_evaluation(
        levels={"C1": 4, "C2": 3, "C3": 3, "C4": 3, "C5": 3}
    )

    second = create_evaluation(
        levels={"C1": 1, "C2": 3, "C3": 3, "C4": 3, "C5": 3}
    )

    result = compare_evaluation_levels(first, second)

    assert result["requires_human_review"] is True


def test_difference_of_one_does_not_require_review():
    first = create_evaluation(
        levels={"C1": 3, "C2": 3, "C3": 3, "C4": 3, "C5": 3}
    )

    second = create_evaluation(
        levels={"C1": 2, "C2": 3, "C3": 3, "C4": 3, "C5": 3}
    )

    result = compare_evaluation_levels(first, second)

    assert result["requires_human_review"] is False


def test_band_boundary_detection():
    assert check_band_boundary(50) is True
    assert check_band_boundary(62) is True
    assert check_band_boundary(80) is True
    assert check_band_boundary(70) is False


def test_off_topic_flag_requires_human_review():
    evaluation = create_evaluation(
        flags={
            "off_topic": True,
            "examiner_directed": False,
            "copied_share_pct": 0,
            "low_confidence": False,
        }
    )

    flags = generate_moderation_flags(evaluation)

    assert flags["off_topic"] is True
    assert requires_human_moderation(flags) is True


def test_copied_scenario_above_fifty_percent_is_flagged():
    evaluation = create_evaluation(
        flags={
            "off_topic": False,
            "examiner_directed": False,
            "copied_share_pct": 60,
            "low_confidence": False,
        }
    )

    flags = generate_moderation_flags(evaluation)

    assert flags["copied_scenario"] is True
    assert requires_human_moderation(flags) is True


def test_normal_evaluation_does_not_require_review():
    evaluation = create_evaluation(total=70)

    flags = generate_moderation_flags(evaluation)

    assert requires_human_moderation(flags) is False