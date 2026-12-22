import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# Gemini API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))

# Project directories
DATA_DIR = BASE_DIR / "data"
EVALUATOR_DIR = BASE_DIR / "evaluator"
PROMPTS_DIR = BASE_DIR / "prompts"
SCHEMAS_DIR = BASE_DIR / "schemas"
TESTS_DIR = BASE_DIR / "tests"

# Required project files
SCENARIO_FILE = DATA_DIR / "scenario.txt"
TASK_INSTRUCTIONS_FILE = DATA_DIR / "task_instructions.txt"
RUBRIC_FILE = DATA_DIR / "rubric.txt"
CALIBRATION_FILE = DATA_DIR / "calibration_examples.json"

JUDGE_PROMPT_FILE = PROMPTS_DIR / "judge_prompt.txt"
OUTPUT_SCHEMA_FILE = SCHEMAS_DIR / "output_schema.json"


def validate_config():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from the .env file.")

    if not GEMINI_MODEL:
        raise ValueError("GEMINI_MODEL is missing from the .env file.")

    if not 0 <= TEMPERATURE <= 2:
        raise ValueError("TEMPERATURE must be between 0 and 2.")

    required_files = [
        SCENARIO_FILE,
        TASK_INSTRUCTIONS_FILE,
        RUBRIC_FILE,
        CALIBRATION_FILE,
        JUDGE_PROMPT_FILE,
        OUTPUT_SCHEMA_FILE,
    ]

    missing_files = [
        str(file_path)
        for file_path in required_files
        if not file_path.is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Required project files are missing:\n"
            + "\n".join(missing_files)
        )

    return True