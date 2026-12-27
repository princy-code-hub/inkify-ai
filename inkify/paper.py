from PIL import Image, ImageDraw

SIZES = {"A4": (1240, 1754), "Letter": (1275, 1650)}
POINTS = {"A4": (595.2756, 841.8898), "Letter": (612, 792)}

def make_paper(settings):
    """Create an RGB notebook background using the supplied settings."""
    w, h = SIZES[settings.size]
    image = Image.new("RGB", (w, h), settings.background)
    draw = ImageDraw.Draw(image)
    faint = "#CFDCE4"
    step = settings.line_spacing
    if settings.paper in ("Ruled", "Margin", "Grid"):
        for y in range(settings.margin + step, h - settings.margin, step):
            draw.line((0, y, w, y), fill=faint, width=1)
    if settings.paper == "Grid":
        for x in range(0, w, step):
            draw.line((x, 0, x, h), fill=faint, width=1)
    if settings.paper == "Dotted":
        for y in range(settings.margin, h - settings.margin, step):
            for x in range(settings.margin, w - settings.margin, step):
                draw.ellipse((x, y, x+2, y+2), fill=faint)
    if settings.paper == "Margin":
        draw.line((settings.margin-15, 0, settings.margin-15, h), fill="#DDA5A5", width=2)
    return image
