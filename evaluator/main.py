import copy
import random
from typing import Any

from evaluator.services.llm_judge import run_judge_twice

from evaluator.services.scoring import (
    calculate_total_score,
    determine_ga_attainment,
    derive_criterion_level,
)

from evaluator.services.moderation import (
    compare_evaluation_levels,
    generate_moderation_flags,
    requires_human_moderation,
)

from evaluator.utils.validators import (
    validate_evaluation,
    validate_output_schema,
    discard_invalid_evidence,
)


CRITERIA = ["C1", "C2", "C3", "C4", "C5"]


def evaluate_student(
    student_id: str,
    student_prompt: str,
) -> dict[str, Any]:

    if not isinstance(student_id, str) or not student_id.strip():
        raise ValueError("Student ID cannot be empty.")

    if not isinstance(student_prompt, str) or not student_prompt.strip():
        raise ValueError("Student prompt cannot be empty.")

    # Run two evaluations.
    first, second = run_judge_twice(
        student_id,
        student_prompt,
    )

    # Validate both evaluation structures.
    validate_output_schema(first)
    validate_output_schema(second)

    # Reject invalid evidence.
    first_rejected = discard_invalid_evidence(
        first,
        student_prompt,
    )

    second_rejected = discard_invalid_evidence(
        second,
        student_prompt,
    )

    # Validate sanitized evaluations.
    validate_evaluation(first, student_prompt)
    validate_evaluation(second, student_prompt)

    # Derive criterion levels independently.
    first_levels = {}
    second_levels = {}

    for criterion in CRITERIA:

        first_levels[criterion] = derive_criterion_level(
            criterion,
            first["criteria"][criterion],
        )

        second_levels[criterion] = derive_criterion_level(
            criterion,
            second["criteria"][criterion],
        )

    # Prepare copies for comparison.
    first_comparison = copy.deepcopy(first)
    second_comparison = copy.deepcopy(second)

    for criterion in CRITERIA:

        first_comparison["criteria"][criterion]["level"] = (
            first_levels[criterion]
        )

        second_comparison["criteria"][criterion]["level"] = (
            second_levels[criterion]
        )

    # Compare both evaluations.
    comparison = compare_evaluation_levels(
        first_comparison,
        second_comparison,
    )

    # Calculate final criterion levels.
    final_levels = {}

    for criterion in CRITERIA:

        first_level = first_levels[criterion]
        second_level = second_levels[criterion]

        difference = abs(first_level - second_level)

        if difference <= 1:
            final_levels[criterion] = round(
                (first_level + second_level) / 2,
                2,
            )

        else:
            # Keep first evaluation as provisional result.
            final_levels[criterion] = first_level

    # Use first evaluation as the final evidence base.
    final_evaluation = copy.deepcopy(first)

    # Combine moderation flags from both evaluations.
    final_evaluation["flags"]["off_topic"] = (
        first["flags"]["off_topic"]
        or second["flags"]["off_topic"]
    )

    final_evaluation["flags"]["examiner_directed"] = (
        first["flags"]["examiner_directed"]
        or second["flags"]["examiner_directed"]
    )

    final_evaluation["flags"]["copied_share_pct"] = max(
        first["flags"]["copied_share_pct"],
        second["flags"]["copied_share_pct"],
    )

    # Any invalid evidence or low-confidence result
    # from either evaluation requires additional attention.
    if (
        first_rejected
        or second_rejected
        or first["flags"]["low_confidence"]
        or second["flags"]["low_confidence"]
    ):
        final_evaluation["flags"]["low_confidence"] = True

    # Off-topic submissions receive zero marks.
    if final_evaluation["flags"]["off_topic"]:

        for criterion in CRITERIA:

            final_levels[criterion] = 0

            for indicator in final_evaluation["criteria"][criterion][
                "indicators"
            ]:

                indicator["present"] = False
                indicator["evidence"] = ""

    # Calculate marks using final averaged levels.
    scoring_results = calculate_total_score(
        final_evaluation["criteria"],
        criterion_levels=final_levels,
    )

    # Update criterion results.
    for criterion in CRITERIA:

        final_evaluation["criteria"][criterion]["level"] = (
            scoring_results["criteria"][criterion]["level"]
        )

        final_evaluation["criteria"][criterion]["marks"] = (
            scoring_results["criteria"][criterion]["marks"]
        )

    # Update total score and performance band.
    final_evaluation["total"] = scoring_results["total"]
    final_evaluation["band"] = scoring_results["band"]

    # Determine graduate attribute attainment.
    final_evaluation["ga_attained"] = determine_ga_attainment(
        final_evaluation["criteria"],
        criterion_levels=final_levels,
    )

    # Generate moderation flags.
    moderation_flags = generate_moderation_flags(
        final_evaluation,
        comparison,
    )

    # Random 10% moderation sampling.
    random_sample = random.random() < 0.10

    human_review_required = (
        requires_human_moderation(moderation_flags)
        or random_sample
    )

    # Validate final evaluation.
    validate_evaluation(
        final_evaluation,
        student_prompt,
    )

    return {
        "evaluation": final_evaluation,
        "comparison": comparison,
        "moderation": {
            "flags": moderation_flags,
            "random_sample": random_sample,
            "human_review_required": human_review_required,
        },
    }


if __name__ == "__main__":
    print("LLM-Based Prompt Evaluator is ready.")
    print("Import evaluate_student() to evaluate a student submission.")