import os
from pathlib import Path
from dotenv import load_dotenv

# Resolve paths relative to the project root (parent of src/), not the
# current working directory, so the pipeline works no matter where it's run from.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

load_dotenv(PROJECT_ROOT / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.0"))
MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "1200"))

if not OPENAI_API_KEY:
    raise ValueError(
        f"OPENAI_API_KEY is missing. Create a .env file at {PROJECT_ROOT / '.env'} "
        "with a line like: OPENAI_API_KEY=sk-..."
    )
