"""Render plain or structured notebook pages."""
import random
from PIL import ImageDraw
from .fonts import load_font
from .layout import measure, wrap_lines, paginate
from .paper import make_paper, SIZES
from .validation import validate
from .structured_layout import PlacedLine, PlacedFigure, layout_document

def plain_layout(text, title, settings):
    """Position ordinary text using the original uniform line layout."""
    font = load_font(settings.font, settings.font_size)
    content = title.strip() + "\n\n" + text if title.strip() else text
    width, _ = SIZES[settings.size]
    pages = []
    for lines in paginate(wrap_lines(content, font, settings), settings):
        placed = []
        for row, line in enumerate(lines):
            length = measure(line, font, settings)
            space = width - 2*settings.margin - length
            offset = {"Left": 0, "Center": space/2, "Right": space}[settings.alignment]
            placed.append(PlacedLine(line, settings.margin+offset,
                settings.margin+row*settings.line_spacing+settings.font_size, settings.font_size, "paragraph"))
        pages.append(placed)
    return pages

def render_notes(text, settings, title="", glyphs=None, structured=True, figures=None):
    """Render deterministic notebook images with optional semantic layout and personal glyphs."""
    validate(text, settings)
    layout = layout_document(text, title, load_font, settings, figures) if structured or figures else plain_layout(text, title, settings)
    rng = random.Random(settings.seed)
    pages = []
    width, height = SIZES[settings.size]
    fonts = {}
    for lines in layout:
        image = make_paper(settings)
        draw = ImageDraw.Draw(image)
        for line in lines:
            if isinstance(line, PlacedFigure):
                image.paste(line.image.resize((line.width, line.height)), (line.x, line.y))
                continue
            if line.size not in fonts:
                fonts[line.size] = load_font(settings.font, line.size)
            font = fonts[line.size]
            x = line.x
            for char in line.text:
                jitter = rng.uniform(-2, 2)*settings.variation
                if glyphs and char in glyphs:
                    mask = glyphs[char].convert("L").point(lambda p: 255-p)
                    mask = mask.resize((max(1, int(font.getlength(char))), max(1, int(line.size*0.85))))
                    image.paste(settings.ink, (int(x), int(line.baseline-mask.height+jitter)), mask)
                else:
                    draw.text((x, line.baseline+jitter), char, font=font, fill=settings.ink, anchor="ls")
                x += font.getlength(char) + settings.char_spacing + (settings.word_spacing if char == " " else 0)
            if line.kind in ("heading", "title"):
                end = line.x + measure(line.text, font, settings)
                draw.line((line.x, line.baseline+5, end, line.baseline+5), fill=settings.ink, width=2)
        if settings.page_numbers:
            draw.text((width//2, height-settings.margin//2), str(len(pages)+1), fill=settings.ink, anchor="mm")
        pages.append(image)
    return pages
