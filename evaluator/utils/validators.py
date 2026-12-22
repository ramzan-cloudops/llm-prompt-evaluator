import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


BASE_DIR = Path(__file__).resolve().parents[2]

SCHEMA_FILE = BASE_DIR / "schemas" / "output_schema.json"


def load_output_schema() -> dict:
    """Load the JSON output schema."""

    if not SCHEMA_FILE.is_file():
        raise FileNotFoundError(
            f"Output schema not found: {SCHEMA_FILE}"
        )

    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_output_schema(data: dict) -> None:
    """Validate LLM output against the JSON schema."""

    schema = load_output_schema()

    validator = Draft202012Validator(schema)

    errors = sorted(
        validator.iter_errors(data),
        key=lambda error: list(error.path),
    )

    if errors:
        messages = [
            f"{list(error.path)}: {error.message}"
            for error in errors
        ]

        raise ValueError(
            "LLM output validation failed:\n"
            + "\n".join(messages)
        )


def discard_invalid_evidence(
    evaluation: dict[str, Any],
    student_prompt: str,
) -> int:
    """
    Remove credit from indicators with invalid evidence.

    Synchronize feedback when evidence is rejected.

    Returns the number of indicators rejected.
    """

    rejected_count = 0

    criteria = evaluation.get("criteria", {})

    for criterion_data in criteria.values():

        indicators = criterion_data.get("indicators", [])
        criterion_rejected = 0

        for indicator in indicators:

            evidence = indicator.get("evidence", "")

            if indicator.get("present"):

                valid_evidence = (
                    isinstance(evidence, str)
                    and bool(evidence.strip())
                    and evidence in student_prompt
                    and len(evidence.split()) <= 25
                )

                if not valid_evidence:

                    indicator["present"] = False
                    indicator["evidence"] = ""

                    rejected_count += 1
                    criterion_rejected += 1

            elif evidence:
                indicator["evidence"] = ""

        if criterion_rejected > 0:
            criterion_data["feedback"] = (
                f"{criterion_rejected} claimed indicator(s) "
                "were rejected because their evidence did not "
                "meet the evidence validation rules. "
                "Only indicators supported by valid evidence "
                "are counted for scoring. Human review is "
                "recommended to verify the remaining feedback."
            )

    return rejected_count


def validate_evidence(
    evaluation: dict[str, Any],
    student_prompt: str,
) -> None:
    """
    Verify that every credited evidence quote
    exists in the original student prompt.
    """

    criteria = evaluation.get("criteria", {})

    for criterion_name, criterion_data in criteria.items():

        indicators = criterion_data.get("indicators", [])

        for indicator in indicators:

            indicator_id = indicator.get("id")
            present = indicator.get("present")
            evidence = indicator.get("evidence", "")

            if present:

                if not isinstance(evidence, str) or not evidence.strip():
                    raise ValueError(
                        f"{indicator_id}: Evidence is missing."
                    )

                if evidence not in student_prompt:
                    raise ValueError(
                        f"{indicator_id}: Evidence quote "
                        "does not exist in the student prompt.\n"
                        f"Generated evidence: {evidence!r}"
                    )

                word_count = len(evidence.split())

                if word_count > 25:
                    raise ValueError(
                        f"{indicator_id}: Evidence exceeds "
                        "the 25-word limit."
                    )

            elif evidence:
                raise ValueError(
                    f"{indicator_id}: Evidence must be empty "
                    "when the indicator is absent."
                )


def validate_evaluation(
    evaluation: dict[str, Any],
    student_prompt: str,
) -> bool:
    """
    Run all evaluation validation checks.
    """

    if not isinstance(evaluation, dict):
        raise TypeError(
            "Evaluation output must be a dictionary."
        )

    if not isinstance(student_prompt, str) or not student_prompt.strip():
        raise ValueError(
            "Student prompt cannot be empty."
        )

    validate_output_schema(evaluation)

    validate_evidence(evaluation, student_prompt)

    return True