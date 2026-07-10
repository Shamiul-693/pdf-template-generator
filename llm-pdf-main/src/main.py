import json
from pathlib import Path
from pdf_reader import extract_text_from_pdf
from llm_client import analyze_pdf_text
from tracing import setup_tracing

tracer = setup_tracing()


def load_prompt() -> str:
    return Path("prompts/extract_info.txt").read_text(encoding="utf-8")


def main():
    pdf_path = "data/sample.pdf"

    print("Extracting text from PDF...")
    extracted_text = extract_text_from_pdf(pdf_path)

    extracted_text_path = Path("outputs/extracted_text.txt")
    extracted_text_path.write_text(extracted_text, encoding="utf-8")

    print("PDF text extracted successfully.")
    print(f"Saved to: {extracted_text_path}")

    print("Loading LLM prompt...")
    prompt = load_prompt()

    print("Sending extracted PDF text to the LLM...")

    with tracer.start_as_current_span("analyze_pdf_with_llm") as span:
        span.set_attribute("pdf.path", pdf_path)
        span.set_attribute("extracted_text.path", str(extracted_text_path))
        span.set_attribute("prompt.path", "prompts/extract_info.txt")
        span.set_attribute("prompt.generate_new_doc.content", prompt)

        analysis = analyze_pdf_text(prompt, extracted_text)

        span.set_attribute("output.path", "outputs/pdf_analysis.json")
        span.set_attribute("analysis.preview", json.dumps(analysis)[:500])

    analysis_path = Path("outputs/pdf_analysis.json")
    analysis_path.write_text(
    json.dumps(analysis, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

    print("LLM analysis complete.")
    print(f"Saved to: {analysis_path}")


if __name__ == "__main__":
    main()