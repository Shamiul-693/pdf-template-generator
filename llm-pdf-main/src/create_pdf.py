from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfgen import canvas

# Leading "recital" words characteristic of Italian administrative/legal
# ordinances (Visto, Considerato, Ritenuto, ...). When a paragraph starts
# with one of these, only that leading word/phrase is bolded, matching the
# template's convention. Sorted longest-first so multi-word phrases (e.g.
# "Visto inoltre") are matched before their single-word prefix ("Visto").
_RECITAL_KEYWORDS = sorted(
    {
        "Visto inoltre", "Dato atto", "Preso atto",
        "Esaminata", "Esaminato",
        "Considerato", "Considerata",
        "Valutato", "Valutata",
        "Riscontrato", "Riscontrata",
        "Ritenuto", "Ritenuta",
        "Visto", "Vista", "Visti", "Viste",
        "Premesso", "Premessa",
        "Atteso", "Rilevato", "Constatato",
    },
    key=len,
    reverse=True,
)

FOOTER_LEFT_TEXT = "Documento sottoscritto digitalmente"


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _bold_leading_keyword(line: str):
    """If `line` starts with a known recital keyword, return markup with
    that keyword bolded. Otherwise return None."""
    for kw in _RECITAL_KEYWORDS:
        if line.startswith(kw):
            rest = line[len(kw):]
            return f"<b>{_escape(kw)}</b>{_escape(rest)}"
    return None


def _build_styles():
    base = getSampleStyleSheet()

    body = ParagraphStyle(
        "Body", parent=base["Normal"],
        fontName="Helvetica", fontSize=10.5, leading=15,
        alignment=TA_JUSTIFY, spaceAfter=8,
    )
    header = ParagraphStyle(
        "Header", parent=base["Normal"],
        fontName="Helvetica-Bold", fontSize=11, leading=15,
        alignment=TA_CENTER, spaceBefore=2, spaceAfter=2,
    )
    header_large = ParagraphStyle(
        "HeaderLarge", parent=header, fontSize=13, spaceAfter=6,
    )
    oggetto = ParagraphStyle(
        "Oggetto", parent=body,
        leftIndent=2.3 * cm, firstLineIndent=-2.3 * cm,
        spaceBefore=10, spaceAfter=10,
    )
    bullet = ParagraphStyle(
        "Bullet", parent=body,
        leftIndent=1.1 * cm, firstLineIndent=-0.5 * cm, spaceAfter=4,
    )
    signature = ParagraphStyle(
        "Signature", parent=header,
        fontName="Helvetica", fontSize=10.5, spaceBefore=2, spaceAfter=2,
    )
    notice = ParagraphStyle(
        "Notice", parent=body,
        fontName="Helvetica-Oblique", fontSize=9, spaceBefore=14,
    )
    return {
        "body": body,
        "header": header,
        "header_large": header_large,
        "oggetto": oggetto,
        "bullet": bullet,
        "signature": signature,
        "notice": notice,
    }


def _build_story(text: str, styles: dict) -> list:
    lines = [raw.rstrip() for raw in text.splitlines()]
    n = len(lines)
    story = []

    non_blank_indices = [idx for idx, l in enumerate(lines) if l.strip()]
    last_non_blank = non_blank_indices[-1] if non_blank_indices else -1

    in_leading_header = True
    i = 0
    while i < n:
        line = lines[i].strip()

        if not line:
            story.append(Spacer(1, 6))
            in_leading_header = False
            i += 1
            continue

        # --- "OGGETTO:" block: label + bold subject, may span extra
        # ALL-CAPS continuation lines with no blank line between them. ---
        if line.upper().startswith("OGGETTO:"):
            in_leading_header = False
            label, _, first_part = line.partition(":")
            parts = [first_part.strip()]
            j = i + 1
            while j < n:
                nxt = lines[j].strip()
                if not nxt or not nxt.isupper():
                    break
                parts.append(nxt)
                j += 1
            subject = " ".join(p for p in parts if p)
            html = f"{_escape(label)}:&nbsp;&nbsp;<b>{_escape(subject)}</b>"
            story.append(Paragraph(html, styles["oggetto"]))
            i = j
            continue

        # --- bullet list items ---
        if line.startswith("•") or line.startswith("- "):
            content = line.lstrip("•-").strip()
            html = _bold_leading_keyword(content) or _escape(content)
            story.append(Paragraph(f"•&nbsp;&nbsp;{html}", styles["bullet"]))
            i += 1
            continue

        upper_short = line.isupper() and len(line) < 90

        # --- section headers (ORDINANZA, IL DIRIGENTE, ORDINA, MANDA, ...) ---
        if upper_short:
            style = styles["header_large"] if i == 0 else styles["header"]
            story.append(Paragraph(_escape(line), style))
            i += 1
            continue

        # --- remaining lines of the top letterhead block (mixed case) ---
        if in_leading_header:
            story.append(Paragraph(_escape(line), styles["header"]))
            i += 1
            continue

        # --- recital paragraphs with a bolded leading keyword ---
        bolded = _bold_leading_keyword(line)
        if bolded:
            story.append(Paragraph(bolded, styles["body"]))
            i += 1
            continue

        # --- short lines with no closing punctuation: signature block etc. ---
        if len(line) < 60 and not line.endswith((".", ";", ":")):
            story.append(Paragraph(_escape(line), styles["signature"]))
            i += 1
            continue

        # --- closing legal notice (the final paragraph), rendered smaller/italic ---
        if i == last_non_blank:
            story.append(Paragraph(_escape(line), styles["notice"]))
            i += 1
            continue

        # --- default: justified body paragraph ---
        story.append(Paragraph(_escape(line), styles["body"]))
        i += 1

    return story


class _FooterCanvas(canvas.Canvas):
    """Adds a 'Documento sottoscritto digitalmente' / 'Pag X di Y' footer
    to every page, matching the reference template's layout."""

    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw_footer(self, total_pages):
        self.setFont("Helvetica", 8)
        self.drawString(2.5 * cm, 1.3 * cm, FOOTER_LEFT_TEXT)
        self.drawRightString(
            A4[0] - 2.5 * cm, 1.3 * cm,
            f"Pag {self._pageNumber} di {total_pages}",
        )


def create_pdf_from_text(input_txt_path: str, output_pdf_path: str) -> None:
    text = Path(input_txt_path).read_text(encoding="utf-8")

    styles = _build_styles()
    story = _build_story(text, styles)

    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=A4,
        rightMargin=2.5 * cm,
        leftMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )

    doc.build(story, canvasmaker=_FooterCanvas)
