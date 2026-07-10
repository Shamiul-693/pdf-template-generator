import argparse
from config import OUTPUTS_DIR
from create_pdf import create_pdf_from_text


def main():
    parser = argparse.ArgumentParser(
        description="Re-export an already-generated text document as a PDF."
    )
    parser.add_argument(
        "--input", default=str(OUTPUTS_DIR / "generated_doc.txt"),
        help="Path to the generated text file (default: outputs/generated_doc.txt).",
    )
    parser.add_argument(
        "--output", default=str(OUTPUTS_DIR / "generated_doc.pdf"),
        help="Path to save the PDF to (default: outputs/generated_doc.pdf).",
    )
    args = parser.parse_args()

    create_pdf_from_text(args.input, args.output)

    print("PDF created successfully.")
    print(f"Saved to: {args.output}")


if __name__ == "__main__":
    main()
