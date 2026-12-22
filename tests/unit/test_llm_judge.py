from types import SimpleNamespace

import httpx
import pytest

from evaluator.services.llm_judge import generate_with_retry


def create_client(mock_function):
    return SimpleNamespace(
        models=SimpleNamespace(
            generate_content=mock_function
        )
    )


def test_successful_request_without_retry():
    response = SimpleNamespace(text='{"status": "success"}')

    client = create_client(
        lambda **kwargs: response
    )

    result = generate_with_retry(
        client,
        "Test prompt"
    )

    assert result == response


def test_retry_after_connection_error(monkeypatch):
    response = SimpleNamespace(text='{"status": "success"}')

    attempts = {"count": 0}
    delays = []

    def mock_generate(**kwargs):
        attempts["count"] += 1

        if attempts["count"] == 1:
            raise httpx.ConnectError("Temporary connection error")

        return response

    monkeypatch.setattr(
        "evaluator.services.llm_judge.time.sleep",
        lambda seconds: delays.append(seconds)
    )

    client = create_client(mock_generate)

    result = generate_with_retry(
        client,
        "Test prompt"
    )

    assert result == response
    assert attempts["count"] == 2
    assert delays == [5]


def test_all_retries_fail(monkeypatch):
    attempts = {"count": 0}
    delays = []

    def mock_generate(**kwargs):
        attempts["count"] += 1
        raise httpx.ConnectError("Connection unavailable")

    monkeypatch.setattr(
        "evaluator.services.llm_judge.time.sleep",
        lambda seconds: delays.append(seconds)
    )

    client = create_client(mock_generate)

    with pytest.raises(httpx.ConnectError):
        generate_with_retry(
            client,
            "Test prompt"
        )

    assert attempts["count"] == 4
    assert delays == [5, 10, 20]

def test_invalid_evidence_error_shows_generated_quote():
    from evaluator.utils.validators import validate_evidence

    evaluation = {
        "criteria": {
            "C1": {
                "indicators": [
                    {
                        "id": "C1.a",
                        "present": True,
                        "evidence": "This quote does not exist."
                    }
                ]
            }
        }
    }

    student_prompt = "This is the original student submission."

    with pytest.raises(ValueError) as error:
        validate_evidence(
            evaluation,
            student_prompt
        )

    assert "C1.a" in str(error.value)
    assert "This quote does not exist." in str(error.value)