from .paper import SIZES

def measure(text, font, settings):
    """Measure the same individual glyph advances used by the renderer."""
    return sum(font.getlength(char) for char in text) + max(0, len(text)-1)*settings.char_spacing + text.count(" ")*settings.word_spacing

def wrap_lines(text, font, settings):
    """Wrap paragraphs to the available width and split oversized words."""
    width = SIZES[settings.size][0] - 2*settings.margin
    lines = []
    for paragraph in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        line = ""
        for word in paragraph.split():
            candidate = (line + " " + word).strip()
            if measure(candidate, font, settings) <= width:
                line = candidate
                continue
            if line:
                lines.append(line)
                line = ""
            for char in word:
                if line and measure(line + char, font, settings) > width:
                    lines.append(line)
                    line = ""
                line += char
        lines.append(line)
    return lines

def paginate(lines, settings):
    """Group lines into pages using the available height."""
    height = SIZES[settings.size][1] - 2*settings.margin
    count = max(1, height // settings.line_spacing)
    return [lines[i:i+count] for i in range(0, len(lines), count)]
