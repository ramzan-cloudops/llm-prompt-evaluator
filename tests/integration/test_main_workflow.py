import copy

import evaluator.main as main

from evaluator.services.scoring import (
    CRITERION_INDICATORS,
    CRITERION_WEIGHTS,
)


def create_mock_evaluation(
    student_id="TEST-001",
    off_topic=False,
    all_indicators_present=True,
):
    student_prompt = (
        "The system must provide reliable flood warnings "
        "and support safe evacuation."
    )

    criteria = {}

    for criterion, indicator_ids in CRITERION_INDICATORS.items():
        indicators = []

        for indicator_id in indicator_ids:
            present = all_indicators_present

            indicators.append(
                {
                    "id": indicator_id,
                    "present": present,
                    "evidence": (
                        student_prompt if present else ""
                    ),
                }
            )

        criteria[criterion] = {
            "weight": CRITERION_WEIGHTS[criterion],
            "indicators": indicators,
            "technical_error": False,
            "level": 0,
            "marks": 0,
            "feedback": "Test feedback.",
        }

    return {
        "student_id": student_id,
        "discipline_stated": "Computer Science",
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
            "off_topic": off_topic,
            "examiner_directed": False,
            "copied_share_pct": 0,
            "low_confidence": False,
        },
    }, student_prompt


def test_normal_evaluation_workflow(monkeypatch):
    evaluation, student_prompt = create_mock_evaluation()

    first = copy.deepcopy(evaluation)
    second = copy.deepcopy(evaluation)

    monkeypatch.setattr(
        main,
        "run_judge_twice",
        lambda student_id, prompt: (
            copy.deepcopy(first),
            copy.deepcopy(second),
        ),
    )

    monkeypatch.setattr(main.random, "random", lambda: 0.99)

    result = main.evaluate_student(
        "TEST-001",
        student_prompt,
    )

    assert result["evaluation"]["student_id"] == "TEST-001"
    assert result["evaluation"]["total"] == 100
    assert result["evaluation"]["band"] == "Distinguished"
    assert result["moderation"]["human_review_required"] is False


def test_off_topic_submission_receives_zero_marks(monkeypatch):
    evaluation, student_prompt = create_mock_evaluation(
        off_topic=True
    )

    first = copy.deepcopy(evaluation)
    second = copy.deepcopy(evaluation)

    monkeypatch.setattr(
        main,
        "run_judge_twice",
        lambda student_id, prompt: (
            copy.deepcopy(first),
            copy.deepcopy(second),
        ),
    )

    monkeypatch.setattr(main.random, "random", lambda: 0.99)

    result = main.evaluate_student(
        "TEST-001",
        student_prompt,
    )

    assert result["evaluation"]["total"] == 0
    assert result["evaluation"]["band"] == "Not Yet Competent"
    assert result["moderation"]["flags"]["off_topic"] is True
    assert result["moderation"]["human_review_required"] is True


def test_empty_student_id_is_rejected():
    try:
        main.evaluate_student("", "A valid student prompt.")
    except ValueError as error:
        assert "Student ID" in str(error)
    else:
        raise AssertionError("Empty student ID was not rejected.")


def test_empty_student_prompt_is_rejected():
    try:
        main.evaluate_student("TEST-001", "   ")
    except ValueError as error:
        assert "Student prompt" in str(error)
    else:
        raise AssertionError("Empty student prompt was not rejected.")