# LLM-Based Prompt Evaluator

An automated, rubric-based assessment system that uses Google Gemini to evaluate the quality of engineering design prompts submitted by students.

## 1. Project Overview

The LLM-Based Prompt Evaluator is designed to assess student-written engineering design prompts against a structured academic rubric.

The system evaluates the quality of the student's prompt rather than the AI-generated response.

It uses an LLM as an assessment judge, validates the generated evaluation, calculates criterion-level marks, determines the overall performance band, and identifies submissions that require human moderation.

The project is developed for NSCT 2027 Assignment 2.

## 2. Project Objectives

- Automate the assessment of engineering design prompts.
- Apply a consistent, structured academic rubric.
- Identify evidence for individual rubric indicators.
- Calculate criterion-level marks and overall scores.
- Determine performance bands and graduate attribute attainment.
- Detect incomplete, off-topic, or potentially problematic submissions.
- Support human moderation when evaluation results are uncertain.

## 3. Assessment Criteria

| Criterion | Description | Weight |
|---|---|---:|
| C1 | Knowledge Application and Abstraction | 20% |
| C2 | Problem Identification and Formulation | 25% |
| C3 | Design and Evaluation | 25% |
| C4 | Tools, Techniques and Limitations | 20% |
| C5 | Prompt Craft and Verifiability | 10% |
| **Total** | | **100%** |

### Performance Bands

| Total Score | Performance Band |
|---|---|
| 80–100 | Distinguished |
| 65–79 | Proficient |
| 50–64 | Competent |
| 0–49 | Not Yet Competent |

## 4. Technology Stack

- Python
- Google Gemini API
- Google Gen AI Python SDK
- Pydantic
- JSON Schema
- Pytest
- Python dotenv

## 5. Project Structure

```text
llm-prompt-evaluator/
│
├── data/
│   ├── scenario.txt
│   ├── task_instructions.txt
│   ├── rubric.txt
│   └── calibration_examples.json
│
├── evaluator/
│   ├── services/
│   │   ├── llm_judge.py
│   │   ├── moderation.py
│   │   └── scoring.py
│   │
│   ├── utils/
│   │   └── validators.py
│   │
│   ├── config.py
│   └── main.py
│
├── prompts/
│   └── judge_prompt.txt
│
├── schemas/
│   └── output_schema.json
│
├── tests/
│   ├── unit/
│   │   ├── test_scoring.py
│   │   ├── test_moderation.py
│   │   └── test_llm_judge.py
│   │
│   └── integration/
│       ├── test_evaluator.py
│       └── test_main_workflow.py
│
├── manual_live_test.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Installation and Setup

### Prerequisites

- Python installed.
- A Google Gemini API key.
- Internet connectivity for live API evaluation.

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd llm-prompt-evaluator
```

### Step 2: Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
TEMPERATURE=0
```

Replace the placeholder with your own Gemini API key.

**Security:** Never commit the `.env` file or expose your API key publicly.

## 7. Evaluation Workflow

The evaluation process follows these stages:

1. Receive the student's ID and submitted engineering design prompt.
2. Load the scenario, assignment instructions, rubric, and calibration examples.
3. Construct the evaluation prompt using the assessment materials.
4. Send the submission to the configured Gemini model for evaluation.
5. Perform a second evaluation.
6. Validate both responses against the output JSON schema.
7. Verify that evidence quotations exist exactly in the original student submission.
8. Derive criterion levels from the individual rubric indicators.
9. Compare both evaluation results.
10. Calculate final criterion marks, total score, performance band, and graduate attribute attainment.
11. Generate moderation flags when human review is necessary.

The two evaluation runs use the configured model. Their criterion levels are averaged when the difference is no greater than one level. Larger differences trigger human review.

## 8. Scoring Methodology

Each criterion has a weight and an assessment level between 0 and 4.

The criterion-level marks are calculated using:

```text
Criterion Marks = (Criterion Weight × Criterion Level) / 4
```

The overall score is the sum of the criterion marks.

The scoring module independently derives criterion levels from rubric indicators and applies mandatory indicator requirements and technical-error restrictions.

Graduate attribute attainment is determined using the relevant criterion level:

- GA1: C1
- GA2: C2
- GA3: C3
- GA4: C4

A graduate attribute is attained when its corresponding criterion level is at least 2.

## 9. Evidence Validation

The evaluator requires evidence quotations to:

- Come directly from the original student submission.
- Match the original wording exactly.
- Contain no more than 25 words.
- Support the specific rubric indicator.

Evidence that cannot be verified is rejected and the corresponding indicator is marked absent.

This validation helps prevent invented or paraphrased quotations from being accepted as student evidence.

## 10. Human Moderation

The system identifies submissions that may require additional review.

Moderation conditions include:

- Off-topic submissions.
- Examiner-directed content.
- More than 50% copied scenario content.
- Low-confidence evaluations.
- Differences greater than one level between evaluation runs.
- Scores within three marks of a performance-band boundary.
- Random sampling for additional quality assurance.

Automated evaluation supports the assessment process; flagged cases should be reviewed by a human assessor.

## 11. Running Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

Run scoring tests separately:

```powershell
python -m pytest tests\unit\test_scoring.py -v
```

Run integration tests:

```powershell
python -m pytest tests\integration -v
```

## 12. Security and Reliability

The project includes:

- Environment-based API key configuration.
- Separation of assessment instructions and student submissions.
- Strict JSON output validation.
- Evidence verification against the original submission.
- Retry handling for selected temporary API and connection failures.
- Human moderation flags for uncertain evaluations.

Student submissions are treated as untrusted input and must not override the evaluator's assessment instructions.

## 13. Limitations

- Evaluation quality depends on the configured LLM and the clarity of the assessment rubric.
- Two evaluation runs using the same model do not provide independent model diversity.
- Temporary API outages, rate limits, or connectivity problems can interrupt live evaluation.
- Automated evaluation does not replace the judgment of a qualified human assessor.

## 14. Project Status

The core evaluator, scoring logic, evidence validation, moderation functionality, and automated tests have been implemented.

The project is undergoing final verification before submission.