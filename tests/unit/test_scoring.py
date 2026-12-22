import pytest

from evaluator.services.scoring import (
    calculate_criterion_marks,
    calculate_total_score,
    determine_performance_band,
    determine_ga_attainment,
    derive_criterion_level,
)


def make_criterion(indicator_ids, present_ids, technical_error=False):
    return {
        "indicators": [
            {
                "id": indicator_id,
                "present": indicator_id in present_ids,
                "evidence": "Example supporting evidence."
                if indicator_id in present_ids
                else "",
            }
            for indicator_id in indicator_ids
        ],
        "technical_error": technical_error,
    }


def make_criteria(levels):
    indicator_ids = {
        "C1": ["C1.a", "C1.b", "C1.c", "C1.d", "C1.e"],
        "C2": ["C2.a", "C2.b", "C2.c", "C2.d", "C2.e", "C2.f"],
        "C3": ["C3.a", "C3.b", "C3.c", "C3.d", "C3.e", "C3.f", "C3.g"],
        "C4": ["C4.a", "C4.b", "C4.c", "C4.d", "C4.e", "C4.f"],
        "C5": ["C5.a", "C5.b", "C5.c", "C5.d", "C5.e"],
    }

    criteria = {}

    for criterion, level in levels.items():
        ids = indicator_ids[criterion]

        if criterion == "C1":
            selected = ids[:level]
            if level >= 3:
                selected = ["C1.a", "C1.b", "C1.c"] + ids[3:level]

        elif criterion == "C2":
            selected = ids[:level]
            if level == 3:
                selected = ["C2.a", "C2.b", "C2.d", "C2.e"]
            elif level == 4:
                selected = ["C2.a", "C2.b", "C2.c", "C2.d", "C2.e"]

        elif criterion == "C3":
            selected = ids[:level]
            if level >= 3:
                selected = ["C3.a", "C3.b", "C3.c", "C3.d"]
                if level == 4:
                    selected.append("C3.e")
                    selected.append("C3.f")

        elif criterion == "C4":
            selected = ids[:level]
            if level >= 3:
                selected = ["C4.a", "C4.b", "C4.c", "C4.d"]
                if level == 4:
                    selected.append("C4.e")

        else:
            if level == 0:
                selected = []
            elif level == 1:
                selected = ids[:1]
            elif level == 2:
                selected = ids[:3]
            elif level == 3:
                selected = ids[:4]
            else:
                selected = ids[:5]

        criteria[criterion] = make_criterion(ids, selected)

    return criteria


def test_calculate_criterion_marks():
    assert calculate_criterion_marks(4, 20) == 20
    assert calculate_criterion_marks(3, 20) == 15
    assert calculate_criterion_marks(2, 25) == 12.5
    assert calculate_criterion_marks(0, 10) == 0


def test_invalid_level():
    with pytest.raises(ValueError):
        calculate_criterion_marks(5, 20)


def test_determine_performance_band():
    assert determine_performance_band(85) == "Distinguished"
    assert determine_performance_band(70) == "Proficient"
    assert determine_performance_band(55) == "Competent"
    assert determine_performance_band(40) == "Not Yet Competent"


def test_invalid_total():
    with pytest.raises(ValueError):
        determine_performance_band(110)


def test_calculate_total_score():
    criteria = make_criteria({
        "C1": 4,
        "C2": 3,
        "C3": 4,
        "C4": 2,
        "C5": 3,
    })

    result = calculate_total_score(criteria)

    assert result["criteria"]["C1"]["level"] == 4
    assert result["criteria"]["C2"]["level"] == 3
    assert result["criteria"]["C3"]["level"] == 4
    assert result["criteria"]["C4"]["level"] == 2
    assert result["criteria"]["C5"]["level"] == 3

    assert result["total"] == 81.25
    assert result["band"] == "Distinguished"


def test_determine_ga_attainment():
    criteria = make_criteria({
        "C1": 3,
        "C2": 1,
        "C3": 2,
        "C4": 0,
        "C5": 4,
    })

    result = determine_ga_attainment(criteria)

    assert result == {
        "GA1": True,
        "GA2": False,
        "GA3": True,
        "GA4": False,
    }


def test_c1_mandatory_indicator_gate():
    ids = ["C1.a", "C1.b", "C1.c", "C1.d", "C1.e"]

    criterion = make_criterion(
        ids,
        ["C1.a", "C1.c", "C1.d"],
    )

    assert derive_criterion_level("C1", criterion) == 2


def test_c2_level_four_requires_both_mandatory_indicators():
    ids = ["C2.a", "C2.b", "C2.c", "C2.d", "C2.e", "C2.f"]

    criterion = make_criterion(
        ids,
        ["C2.a", "C2.b", "C2.d", "C2.e", "C2.f"],
    )

    assert derive_criterion_level("C2", criterion) == 3


def test_c3_level_four_requires_all_mandatory_indicators():
    ids = ["C3.a", "C3.b", "C3.c", "C3.d", "C3.e", "C3.f", "C3.g"]

    criterion = make_criterion(
        ids,
        ["C3.a", "C3.b", "C3.c", "C3.d", "C3.f", "C3.g"],
    )

    assert derive_criterion_level("C3", criterion) == 3


def test_c4_level_four_requires_c_indicator():
    ids = ["C4.a", "C4.b", "C4.c", "C4.d", "C4.e", "C4.f"]

    criterion = make_criterion(
        ids,
        ["C4.a", "C4.b", "C4.d", "C4.e", "C4.f"],
    )

    assert derive_criterion_level("C4", criterion) == 2


def test_technical_error_caps_level_at_three():
    ids = ["C1.a", "C1.b", "C1.c", "C1.d", "C1.e"]

    criterion = make_criterion(
        ids,
        ["C1.a", "C1.b", "C1.c", "C1.d"],
        technical_error=True,
    )

    assert derive_criterion_level("C1", criterion) == 3


def test_invalid_indicator_id():
    criterion = {
        "indicators": [
            {
                "id": "C9.a",
                "present": True,
                "evidence": "Example",
            }
        ]
    }

    with pytest.raises(ValueError):
        derive_criterion_level("C1", criterion)

def test_calculate_fractional_criterion_marks():
    assert calculate_criterion_marks(2.5, 20) == 12.5
    assert calculate_criterion_marks(3.5, 20) == 17.5


def test_calculate_total_score_with_averaged_levels():
    criteria = make_criteria({
        "C1": 2,
        "C2": 2,
        "C3": 2,
        "C4": 2,
        "C5": 2,
    })

    averaged_levels = {
        "C1": 2.5,
        "C2": 2.5,
        "C3": 2.5,
        "C4": 2.5,
        "C5": 2.5,
    }

    result = calculate_total_score(
        criteria,
        criterion_levels=averaged_levels,
    )

    assert result["criteria"]["C1"]["level"] == 2.5
    assert result["criteria"]["C1"]["marks"] == 12.5
    assert result["total"] == 62.5
    assert result["band"] == "Competent"


def test_ga_attainment_with_averaged_levels():
    criteria = make_criteria({
        "C1": 1,
        "C2": 1,
        "C3": 1,
        "C4": 1,
        "C5": 1,
    })

    averaged_levels = {
        "C1": 2.5,
        "C2": 1.5,
        "C3": 3.5,
        "C4": 1.0,
        "C5": 2.5,
    }

    result = determine_ga_attainment(
        criteria,
        criterion_levels=averaged_levels,
    )

    assert result == {
        "GA1": True,
        "GA2": False,
        "GA3": True,
        "GA4": False,
    }

