import pytest

from evaluator.utils.validators import (
    validate_output_schema,
    validate_evidence,
    validate_evaluation,
)


def create_valid_evaluation():
    """Create a valid sample evaluation for testing."""

    criteria = {}

    indicator_counts = {
        "C1": 5,
        "C2": 6,
        "C3": 7,
        "C4": 6,
        "C5": 5,
    }

    for criterion, count in indicator_counts.items():

        indicators = []

        for index in range(count):
            indicators.append({
                "id": f"{criterion}.{chr(97 + index)}",
                "present": False,
                "evidence": "",
            })

        criteria[criterion] = {
            "weight": {
                "C1": 20,
                "C2": 25,
                "C3": 25,
                "C4": 20,
                "C5": 10,
            }[criterion],
            "indicators": indicators,
            "technical_error": False,
            "level": 0,
            "marks": 0,
            "feedback": "No evidence identified.",
        }

    return {
        "student_id": "TEST-001",
        "discipline_stated": "Computer Engineering",
        "criteria": criteria,
        "total": 0,
        "band": "Not Yet Competent",
        "ga_attained": {
            "GA1": False,
            "GA2": False,
            "GA3": False,
            "GA4": False,
        },
        "flags": {
            "off_topic": False,
            "examiner_directed": False,
            "copied_share_pct": 0,
            "low_confidence": False,
        },
    }


def test_valid_output_schema():
    evaluation = create_valid_evaluation()

    validate_output_schema(evaluation)


def test_invalid_output_schema():
    evaluation = create_valid_evaluation()

    del evaluation["student_id"]

    with pytest.raises(ValueError):
        validate_output_schema(evaluation)


def test_valid_evidence():
    student_prompt = "Design a flood warning system with SMS alerts."

    evaluation = create_valid_evaluation()

    indicator = evaluation["criteria"]["C1"]["indicators"][0]

    indicator["present"] = True
    indicator["evidence"] = "SMS alerts"

    validate_evidence(evaluation, student_prompt)


def test_invalid_evidence():
    student_prompt = "Design a flood warning system."

    evaluation = create_valid_evaluation()

    indicator = evaluation["criteria"]["C1"]["indicators"][0]

    indicator["present"] = True
    indicator["evidence"] = "Satellite-based prediction"

    with pytest.raises(ValueError):
        validate_evidence(evaluation, student_prompt)


def test_empty_student_prompt():
    evaluation = create_valid_evaluation()

    with pytest.raises(ValueError):
        validate_evaluation(evaluation, "")


def test_evidence_word_limit():
    student_prompt = (
        "Design a flood warning system with SMS alerts."
    )

    evaluation = create_valid_evaluation()

    indicator = evaluation["criteria"]["C1"]["indicators"][0]

    indicator["present"] = True
    indicator["evidence"] = (
        "Design a flood warning system with SMS alerts "
        "and provide detailed technical implementation "
        "for all the components including sensors "
        "communication networks cloud infrastructure "
        "and emergency response coordination systems"
    )

    with pytest.raises(ValueError):
        validate_evidence(evaluation, student_prompt)