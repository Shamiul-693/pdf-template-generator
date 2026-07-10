import json
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL, TEMPERATURE, MAX_OUTPUT_TOKENS, OUTPUTS_DIR
from pathlib import Path
client = OpenAI(api_key=OPENAI_API_KEY)


def analyze_pdf_text(prompt: str, pdf_text: str, outputs_dir: Path = OUTPUTS_DIR) -> dict:
    response = client.responses.create(
        model=OPENAI_MODEL,
        temperature=TEMPERATURE,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        input=[
            {
                "role": "developer",
                "content": prompt,
            },
            {
                "role": "user",
                "content": pdf_text,
            },
        ],
    )

    output_text = response.output_text

    outputs_dir = Path(outputs_dir)
    outputs_dir.mkdir(parents=True, exist_ok=True)
    raw_output_path = outputs_dir / "raw_llm_output.txt"
    raw_output_path.write_text(output_text, encoding="utf-8")

    try:
        return json.loads(output_text)
    except json.JSONDecodeError:
        raise ValueError(
            f"Model did not return valid JSON. Check {raw_output_path}"
        )

def generate_new_document(
    prompt: str,
    reference_text: str,
    analysis: dict,
    new_topic: str,
    outputs_dir: Path = OUTPUTS_DIR,
) -> str:
    user_message = f"""
REFERENCE DOCUMENT TEXT:
{reference_text}

STYLE ANALYSIS JSON:
{json.dumps(analysis, indent=2, ensure_ascii=False)}

NEW TOPIC INFORMATION:
{new_topic}
"""

    response = client.responses.create(
        model=OPENAI_MODEL,
        temperature=TEMPERATURE,
        max_output_tokens=4000,
        input=[
            {
                "role": "developer",
                "content": prompt,
            },
            {
                "role": "user",
                "content": user_message,
            },
        ],
    )

    output_text = response.output_text

    outputs_dir = Path(outputs_dir)
    outputs_dir.mkdir(parents=True, exist_ok=True)
    (outputs_dir / "raw_generated_output.txt").write_text(
        output_text,
        encoding="utf-8"
    )

    if not output_text.strip():
        raise ValueError("The model returned empty text.")

    return output_text
