# LLM PDF Document Generator

This project extracts text from a reference PDF, analyzes the document structure and writing style using an LLM, then generates a new document in the same style for a new topic. The generated text can also be exported as a PDF.

## What This Project Does

1. Reads a PDF from `data/sample.pdf`
2. Extracts all text from the PDF
3. Sends the extracted text to an OpenAI model
4. Produces a JSON analysis of the document type, tone, structure, style, and key facts
5. Uses that analysis plus a new topic prompt to generate a new document
6. Exports the generated document as a PDF

## Project Structure

```text
llm-pdf/
├── data/
│   └── sample.pdf
├── outputs/
│   ├── extracted_text.txt
│   ├── pdf_analysis.json
│   ├── raw_llm_output.txt
│   ├── generated_doc.txt
│   ├── raw_generated_output.txt
│   └── generated_doc.pdf
├── prompts/
│   ├── extract_info.txt
│   ├── generate_new_doc.txt
│   └── new_topic.txt
├── src/
│   ├── config.py
│   ├── pdf_reader.py
│   ├── llm_client.py
│   ├── main.py
│   ├── generate_doc.py
│   ├── create_pdf.py
│   ├── export_pdf.py
│   └── tracing.py
├── .env
├── pyproject.toml
├── uv.lock
└── README.md
```

## Setup

1. Install dependencies: `uv sync` (or `pip install -e .`)
2. Copy `.env.example` to `.env` and set your `OPENAI_API_KEY`.

## Usage

Run the full pipeline with the default sample PDF and topic:

```bash
uv run src/run_pipeline.py
```

Use your own reference PDF and your own prompt instead of the defaults:

```bash
uv run src/run_pipeline.py --pdf path/to/your.pdf --topic "Describe the new document you want here" --output outputs/my_doc.pdf
```

Or point at a text file containing a longer topic prompt instead of typing it inline:

```bash
uv run src/run_pipeline.py --pdf path/to/your.pdf --topic-file prompts/new_topic.txt
```

Run `uv run src/run_pipeline.py --help` to see all options (custom prompts for the analysis/generation steps, custom outputs directory, etc.). Paths can be relative or absolute and no longer depend on which directory you run the command from.