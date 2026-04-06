from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
)
from reportlab.platypus.tableofcontents import TableOfContents


BASE_DIR = Path(__file__).resolve().parent
SOURCE = BASE_DIR / "张雪峰传记书稿.md"
OUTPUT = BASE_DIR / "张雪峰传记书稿-书籍版.pdf"
COVER_IMAGE = BASE_DIR / "cover-campus-night.jpg"


pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
FONT = "STSong-Light"
BOOK_TITLE = "选择、流量与时代焦虑"
BOOK_SUBTITLE = "张雪峰传"


def parse_markdown(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    title = ""
    sections: List[Dict[str, object]] = []
    current_heading = None
    buffer: List[str] = []

    def flush():
        nonlocal current_heading, buffer
        if current_heading is None:
            buffer = []
            return
        paragraphs: List[str] = []
        chunk: List[str] = []
        for raw in buffer:
            line = raw.strip()
            if not line or line == "---":
                if chunk:
                    paragraphs.append("".join(chunk).strip())
                    chunk = []
                continue
            if current_heading == "目录" and line.startswith("- "):
                continue
            chunk.append(line)
        if chunk:
            paragraphs.append("".join(chunk).strip())
        sections.append({"heading": current_heading, "paragraphs": paragraphs})
        buffer = []

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("# "):
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            flush()
            current_heading = line[3:].strip()
            continue
        buffer.append(line)
    flush()
    return title, sections


def split_heading(heading: str) -> Tuple[str, str]:
    parts = re.split(r"\s{2,}", heading, maxsplit=1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return "", heading.strip()


class BookDocTemplate(BaseDocTemplate):
    def __init__(self, filename, styles, toc, **kwargs):
        super().__init__(filename, **kwargs)
        self.styles_ref = styles
        self.toc = toc
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="normal")
        self.addPageTemplates(
            [
                PageTemplate(id="Cover", frames=[frame], onPage=self.draw_cover),
                PageTemplate(id="FrontMatter", frames=[frame], onPage=self.draw_front_matter),
                PageTemplate(id="Body", frames=[frame], onPage=self.draw_body),
            ]
        )

    def draw_cover(self, canvas, doc):
        width, height = A5
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#101826"))
        canvas.rect(0, 0, width, height, fill=1, stroke=0)

        if COVER_IMAGE.exists():
            image = ImageReader(str(COVER_IMAGE))
            img_width, img_height = image.getSize()
            scale = max(width / img_width, height / img_height)
            draw_width = img_width * scale
            draw_height = img_height * scale
            draw_x = (width - draw_width) / 2
            draw_y = (height - draw_height) / 2
            canvas.drawImage(image, draw_x, draw_y, draw_width, draw_height, mask="auto")

        canvas.setFillColor(colors.Color(0.03, 0.06, 0.10, alpha=0.42))
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setFillColor(colors.Color(0.02, 0.04, 0.08, alpha=0.82))
        canvas.rect(0, 0, width, height * 0.40, fill=1, stroke=0)
        canvas.setFillColor(colors.Color(0.02, 0.04, 0.08, alpha=0.30))
        canvas.rect(0, height * 0.68, width, height * 0.32, fill=1, stroke=0)

        outer_margin = 11 * mm
        inner_margin = 16 * mm
        canvas.setStrokeColor(colors.HexColor("#d7c28a"))
        canvas.setLineWidth(1.2)
        canvas.rect(outer_margin, outer_margin, width - 2 * outer_margin, height - 2 * outer_margin, fill=0, stroke=1)
        canvas.setLineWidth(0.35)
        canvas.rect(inner_margin, inner_margin, width - 2 * inner_margin, height - 2 * inner_margin, fill=0, stroke=1)

        canvas.setFillColor(colors.HexColor("#d7c28a"))
        canvas.setFont(FONT, 9.3)
        canvas.drawCentredString(width / 2, height - 23 * mm, "非虚构长篇传记 / DOCUMENTARY BIOGRAPHY")
        canvas.line(width / 2 - 27 * mm, height - 25 * mm, width / 2 + 27 * mm, height - 25 * mm)

        canvas.setFillColor(colors.white)
        canvas.setFont(FONT, 25)
        canvas.drawCentredString(width / 2, height * 0.71, "选择、流量")
        canvas.drawCentredString(width / 2, height * 0.63, "与时代焦虑")
        canvas.setFillColor(colors.HexColor("#f3ead3"))
        canvas.setFont(FONT, 24)
        canvas.drawCentredString(width / 2, height * 0.54, BOOK_SUBTITLE)

        canvas.setFillColor(colors.HexColor("#efe2ba"))
        canvas.setFont(FONT, 10.3)
        canvas.drawCentredString(width / 2, height * 0.46, "从考研名师到升学现象的时代切片")

        band_y = 28 * mm
        band_height = 23 * mm
        canvas.setFillColor(colors.Color(0.05, 0.07, 0.11, alpha=0.90))
        canvas.rect(inner_margin, band_y, width - 2 * inner_margin, band_height, fill=1, stroke=0)
        canvas.setStrokeColor(colors.HexColor("#d7c28a"))
        canvas.setLineWidth(0.6)
        canvas.line(inner_margin + 6 * mm, band_y + band_height - 5.5 * mm, width - inner_margin - 6 * mm, band_y + band_height - 5.5 * mm)
        canvas.setFillColor(colors.HexColor("#f2ead0"))
        canvas.setFont(FONT, 9.1)
        canvas.drawCentredString(width / 2, band_y + 13.2 * mm, "基于公开资料整理撰写 · A5 样书排版版")
        canvas.setFillColor(colors.HexColor("#d9c693"))
        canvas.setFont(FONT, 8.2)
        canvas.drawCentredString(width / 2, band_y + 6.2 * mm, "教育选择、流量逻辑与家庭焦虑如何彼此塑形")
        canvas.restoreState()

    def draw_front_matter(self, canvas, doc):
        width, height = A5
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#fbf7ef"))
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setStrokeColor(colors.HexColor("#d6cab3"))
        canvas.setLineWidth(0.4)
        canvas.line(doc.leftMargin, height - 14 * mm, width - doc.rightMargin, height - 14 * mm)
        canvas.line(doc.leftMargin, 14 * mm, width - doc.rightMargin, 14 * mm)
        canvas.setFillColor(colors.HexColor("#5c5548"))
        canvas.setFont(FONT, 8.5)
        canvas.drawString(doc.leftMargin, height - 11 * mm, BOOK_SUBTITLE)
        canvas.drawCentredString(width / 2, 9.5 * mm, str(canvas.getPageNumber()))
        canvas.restoreState()

    def draw_body(self, canvas, doc):
        width, height = A5
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#fffdf8"))
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setStrokeColor(colors.HexColor("#d3c8b4"))
        canvas.setLineWidth(0.35)
        canvas.line(doc.leftMargin, height - 14 * mm, width - doc.rightMargin, height - 14 * mm)
        canvas.line(doc.leftMargin, 14 * mm, width - doc.rightMargin, 14 * mm)
        canvas.setFillColor(colors.HexColor("#6b6256"))
        canvas.setFont(FONT, 8.2)
        canvas.drawString(doc.leftMargin, height - 11 * mm, BOOK_TITLE)
        canvas.drawRightString(width - doc.rightMargin, height - 11 * mm, BOOK_SUBTITLE)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.setFont(FONT, 8.5)
        canvas.drawCentredString(width / 2, 9.5 * mm, str(canvas.getPageNumber()))
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "ChapterTitle":
            text = flowable.getPlainText()
            self.notify("TOCEntry", (0, text, self.page))


def build_styles():
    base = getSampleStyleSheet()
    styles = {
        "BookTitle": ParagraphStyle(
            "BookTitle",
            parent=base["Title"],
            fontName=FONT,
            fontSize=24,
            leading=34,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#221f19"),
            spaceAfter=10,
        ),
        "BookSubtitle": ParagraphStyle(
            "BookSubtitle",
            parent=base["Normal"],
            fontName=FONT,
            fontSize=12,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#7a6d58"),
            spaceAfter=6,
        ),
        "FrontHeading": ParagraphStyle(
            "FrontHeading",
            parent=base["Heading2"],
            fontName=FONT,
            fontSize=16,
            leading=24,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#2a241d"),
            spaceBefore=0,
            spaceAfter=16,
        ),
        "ChapterTitle": ParagraphStyle(
            "ChapterTitle",
            parent=base["Heading1"],
            fontName=FONT,
            fontSize=17.5,
            leading=26,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#231f1a"),
            spaceBefore=10,
            spaceAfter=18,
        ),
        "BodyText": ParagraphStyle(
            "BodyText",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=10.3,
            leading=18.8,
            alignment=TA_JUSTIFY,
            firstLineIndent=2 * 10.3,
            spaceAfter=8,
            textColor=colors.HexColor("#26231e"),
        ),
        "MetaText": ParagraphStyle(
            "MetaText",
            parent=base["Normal"],
            fontName=FONT,
            fontSize=9.5,
            leading=16,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#7d7467"),
            spaceAfter=5,
        ),
        "Imprint": ParagraphStyle(
            "Imprint",
            parent=base["Normal"],
            fontName=FONT,
            fontSize=8.8,
            leading=15,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#8d816f"),
            spaceAfter=4,
        ),
        "ChapterOpenerLabel": ParagraphStyle(
            "ChapterOpenerLabel",
            parent=base["Normal"],
            fontName=FONT,
            fontSize=11,
            leading=16,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#8d7856"),
            spaceAfter=6,
        ),
        "ChapterOpenerTitle": ParagraphStyle(
            "ChapterOpenerTitle",
            parent=base["Title"],
            fontName=FONT,
            fontSize=21,
            leading=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#231f1a"),
            spaceAfter=10,
        ),
        "ChapterOpenerMeta": ParagraphStyle(
            "ChapterOpenerMeta",
            parent=base["Normal"],
            fontName=FONT,
            fontSize=9.2,
            leading=16,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#7d7467"),
            spaceAfter=3,
        ),
        "ChapterDivider": ParagraphStyle(
            "ChapterDivider",
            parent=base["Normal"],
            fontName=FONT,
            fontSize=10,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#b89b65"),
            spaceAfter=12,
        ),
    }
    return styles


def build_chapter_opener(index: int, heading: str, styles):
    label, title = split_heading(heading)
    display_label = label or f"章节 {index:02d}"
    story = [Spacer(1, 46 * mm)]
    story.append(Paragraph(f"CHAPTER {index:02d}", styles["ChapterOpenerMeta"]))
    story.append(Paragraph("· · ·", styles["ChapterDivider"]))
    story.append(Paragraph(display_label, styles["ChapterOpenerLabel"]))
    story.append(Paragraph(title, styles["ChapterOpenerTitle"]))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("教育、流量与时代情绪在此交汇", styles["ChapterOpenerMeta"]))
    story.append(Paragraph("· · ·", styles["ChapterDivider"]))
    return story


def build_story(title: str, sections: List[Dict[str, object]], styles, toc: TableOfContents):
    story = []

    writing_note = None
    chapters = []
    for sec in sections:
        heading = sec["heading"]
        if heading == "写作说明":
            writing_note = sec
        elif heading == "目录":
            continue
        else:
            chapters.append(sec)

    story.append(NextPageTemplate("FrontMatter"))
    story.append(Spacer(1, 1))
    story.append(PageBreak())

    story.append(Spacer(1, 42 * mm))
    story.append(Paragraph(title, styles["BookTitle"]))
    story.append(Paragraph("非虚构长篇传记", styles["BookSubtitle"]))
    story.append(Spacer(1, 18 * mm))
    story.append(Paragraph("教育选择、流量逻辑与时代情绪的交汇剖面", styles["Imprint"]))
    story.append(Paragraph("作者：南叔先生 && GPT5.4 ", styles["Imprint"]))
    story.append(PageBreak())

    if writing_note:
        story.append(Spacer(1, 10 * mm))
        story.append(Paragraph("写作说明", styles["FrontHeading"]))
        for paragraph in writing_note["paragraphs"]:
            story.append(Paragraph(paragraph, styles["BodyText"]))
        story.append(PageBreak())

    story.append(Spacer(1, 12 * mm))
    story.append(Paragraph("目录", styles["FrontHeading"]))
    story.append(Spacer(1, 4 * mm))
    story.append(toc)
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    for idx, sec in enumerate(chapters, start=1):
        if idx > 1:
            story.append(PageBreak())
        story.extend(build_chapter_opener(idx, sec["heading"], styles))
        story.append(PageBreak())
        story.append(Spacer(1, 8 * mm))
        story.append(Paragraph(sec["heading"], styles["ChapterTitle"]))
        story.append(Spacer(1, 2 * mm))
        for paragraph in sec["paragraphs"]:
            story.append(Paragraph(paragraph, styles["BodyText"]))

    return story


def main():
    title, sections = parse_markdown(SOURCE)
    styles = build_styles()

    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [
        ParagraphStyle(
            name="TOCLevel0",
            fontName=FONT,
            fontSize=10,
            leading=18,
            leftIndent=8,
            rightIndent=8,
            firstLineIndent=0,
            textColor=colors.HexColor("#2b261f"),
        )
    ]

    doc = BookDocTemplate(
        str(OUTPUT),
        styles=styles,
        toc=toc,
        pagesize=A5,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title=title,
        author="Comate",
    )

    story = build_story(title, sections, styles, toc)
    doc.multiBuild(story)
    print(f"Generated: {OUTPUT}")


if __name__ == "__main__":
    main()
