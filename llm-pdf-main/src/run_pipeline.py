import argparse
from pathlib import Path
import json

from config import PROJECT_ROOT, DATA_DIR, OUTPUTS_DIR, PROMPTS_DIR
from pdf_reader import extract_text_from_pdf
from llm_client import analyze_pdf_text, generate_new_document
from create_pdf import create_pdf_from_text


def load_text(path):
    return Path(path).read_text(encoding="utf-8")


def save_text(path, content):
    Path(path).write_text(content, encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Analyze the style of a reference PDF and generate a new document "
            "on a different topic in the same style."
        )
    )
    parser.add_argument(
        "--pdf",
        default=str(DATA_DIR / "sample.pdf"),
        help="Path to the reference PDF to analyze (default: data/sample.pdf).",
    )
    topic_group = parser.add_mutually_exclusive_group()
    topic_group.add_argument(
        "--topic",
        help="The new topic/prompt as an inline string (overrides --topic-file).",
    )
    topic_group.add_argument(
        "--topic-file",
        default=str(PROMPTS_DIR / "new_topic.txt"),
        help="Path to a text file describing the new topic (default: prompts/new_topic.txt).",
    )
    parser.add_argument(
        "--extract-prompt",
        default=str(PROMPTS_DIR / "extract_info.txt"),
        help="Path to the prompt used to analyze the reference PDF's style.",
    )
    parser.add_argument(
        "--generate-prompt",
        default=str(PROMPTS_DIR / "generate_new_doc.txt"),
        help="Path to the prompt used to generate the new document.",
    )
    parser.add_argument(
        "--output",
        default=str(OUTPUTS_DIR / "generated_doc.pdf"),
        help="Path where the generated PDF will be saved (default: outputs/generated_doc.pdf).",
    )
    parser.add_argument(
        "--outputs-dir",
        default=str(OUTPUTS_DIR),
        help="Directory for intermediate files (extracted text, analysis JSON, raw LLM output).",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    pdf_path = Path(args.pdf)
    outputs_dir = Path(args.outputs_dir)
    outputs_dir.mkdir(parents=True, exist_ok=True)

    generated_pdf_path = Path(args.output)
    generated_pdf_path.parent.mkdir(parents=True, exist_ok=True)

    extracted_text_path = outputs_dir / "extracted_text.txt"
    analysis_path = outputs_dir / "pdf_analysis.json"
    generated_doc_path = outputs_dir / "generated_doc.txt"

    if not pdf_path.exists():
        raise FileNotFoundError(f"Reference PDF not found: {pdf_path}")

    print(f"Step 1: Extracting PDF text from {pdf_path}...")
    extracted_text = extract_text_from_pdf(str(pdf_path))
    save_text(extracted_text_path, extracted_text)

    print("Step 2: Analyzing PDF style...")
    extract_prompt = load_text(args.extract_prompt)
    analysis = analyze_pdf_text(extract_prompt, extracted_text, outputs_dir=outputs_dir)

    analysis_path.write_text(
        json.dumps(analysis, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Step 3: Generating new document...")
    generate_prompt = load_text(args.generate_prompt)

    if args.topic:
        new_topic = args.topic
    else:
        new_topic_path = Path(args.topic_file)
        if not new_topic_path.exists():
            raise FileNotFoundError(
                f"Topic file not found: {new_topic_path}. "
                "Pass --topic \"your prompt here\" or --topic-file <path> instead."
            )
        new_topic = load_text(new_topic_path)

    generated_doc = generate_new_document(
        prompt=generate_prompt,
        reference_text=extracted_text,
        analysis=analysis,
        new_topic=new_topic,
        outputs_dir=outputs_dir,
    )

    save_text(generated_doc_path, generated_doc)

    print("Step 4: Exporting generated document to PDF...")
    create_pdf_from_text(str(generated_doc_path), str(generated_pdf_path))

    print("Pipeline complete.")
    print(f"Generated PDF: {generated_pdf_path}")


if __name__ == "__main__":
    main()
