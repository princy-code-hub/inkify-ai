"""Semantic layout for editable exam papers and study notes."""
from dataclasses import dataclass, replace
import re
import math
from .layout import wrap_lines
from .paper import SIZES

@dataclass(frozen=True)
class Block:
    """A text block with a semantic role."""
    kind: str
    text: str

@dataclass(frozen=True)
class PlacedLine:
    """A line positioned in page pixels."""
    text: str
    x: float
    baseline: float
    size: int
    kind: str

@dataclass(frozen=True)
class PlacedFigure:
    """A figure positioned within a notebook page."""
    image: object
    x: int
    y: int
    width: int
    height: int

SECTION = re.compile(r"^(?:#+\s*)?SECTION\s*[-–: ]\s*[A-Z]\b", re.I)
QUESTION = re.compile(r"^(?:Q(?:uestion)?\s*\d+[.) :]*|\d+[.)])\s+", re.I)
SUB = re.compile(r"^(?:\([a-zivx]+\)|[a-z][.)])\s+", re.I)

def parse_blocks(text):
    """Recognize headings and numbered items while joining wrapped prose lines."""
    blocks = []
    current = []
    kind = "paragraph"

    def flush():
        """Append the accumulated lines as one block."""
        if current:
            blocks.append(Block(kind, " ".join(current)))
            current.clear()

    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw.strip().replace("**", "")
        if not line:
            flush()
            kind = "paragraph"
            continue
        heading = bool(re.match(r"^#{1,6}\s+", line) or SECTION.match(line))
        if re.fullmatch(r"\[\[FIGURE:\d+\]\]", line):
            flush()
            blocks.append(Block("figure", line))
            kind = "paragraph"
        elif heading:
            flush()
            blocks.append(Block("heading", re.sub(r"^#+\s*", "", line)))
            kind = "paragraph"
        elif QUESTION.match(line) or SUB.match(line) or line.startswith(("- ", "* ")):
            flush()
            kind = "subquestion" if SUB.match(line) else "question"
            current.append(line)
        else:
            current.append(line)
    flush()
    return blocks

def layout_document(text, title, font_loader, settings, figures=None):
    """Place semantic blocks on pages, reserving room for headings and their next line."""
    width, height = SIZES[settings.size]
    margin = settings.margin
    blocks = parse_blocks(text)
    if title.strip():
        blocks.insert(0, Block("title", title.strip()))
    pages = [[]]
    y = float(margin)
    bottom = height - margin
    for index, block in enumerate(blocks):
        if block.kind == "figure" and figures:
            key = re.search(r"\d+", block.text).group()
            if key in figures:
                image = figures[key]
                scale = min((width - 2*margin) / image.width, 420 / image.height, 1.5)
                fw, fh = max(1, round(image.width*scale)), max(1, round(image.height*scale))
                if y + fh > bottom and pages[-1]:
                    pages.append([])
                    y = float(margin)
                pages[-1].append(PlacedFigure(image, (width-fw)//2, round(y), fw, fh))
                y += fh + settings.line_spacing*0.6
                continue
        is_heading = block.kind in ("heading", "title")
        size = round(settings.font_size * (1.3 if block.kind == "title" else 1.12 if is_heading else 1))
        leading = max(settings.line_spacing, size + 10)
        indent = settings.font_size * (1.7 if block.kind == "subquestion" else 0)
        gap = {"title": 1.0, "heading": 0.7, "question": 0.45, "subquestion": 0.25, "paragraph": 0.55}[block.kind] * settings.line_spacing
        font = font_loader(settings.font, size)
        narrower = replace(settings, margin=margin + int(indent / 2))
        lines = wrap_lines(block.text, font, narrower)
        reserve = leading * min(len(lines), 2) + (settings.line_spacing if is_heading and index < len(blocks)-1 else 0)
        if pages[-1] and y + min(reserve, bottom-margin) > bottom:
            pages.append([])
            y = float(margin)
        for line in lines:
            if y + leading > bottom and pages[-1]:
                pages.append([])
                y = float(margin)
            baseline = y + size
            if settings.paper in ("Ruled", "Margin", "Grid"):
                baseline = margin + max(1, math.ceil((baseline-margin) / settings.line_spacing)) * settings.line_spacing
                if baseline + 5 > bottom and pages[-1]:
                    pages.append([])
                    y = float(margin)
                    baseline = margin + settings.line_spacing
            # Alignment is applied inside the indented text area.
            from .layout import measure
            available = width - 2*margin - indent
            length = measure(line, font, settings)
            align = 0 if is_heading else {"Left": 0, "Center": (available-length)/2, "Right": available-length}[settings.alignment]
            pages[-1].append(PlacedLine(line, margin + indent + max(0, align), baseline, size, block.kind))
            y = baseline - size + leading
        y += gap
    return pages
