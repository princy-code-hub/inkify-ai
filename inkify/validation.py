from .paper import SIZES

def validate(text, settings):
    """Reject empty text and settings that cannot fit a page."""
    if not text.strip():
        raise ValueError("Enter some text before generating notes.")
    if len(text) > 100000:
        raise ValueError("Text must be under 100,000 characters.")
    if settings.size not in SIZES or settings.paper not in ("Plain", "Ruled", "Grid", "Dotted", "Margin"):
        raise ValueError("Invalid paper settings.")
    w, h = SIZES[settings.size]
    if settings.margin < 20 or settings.margin * 2 >= min(w, h) - 100:
        raise ValueError("Margins leave too little room for text.")
    if settings.font_size < 8 or settings.line_spacing < settings.font_size + 8:
        raise ValueError("Line spacing must exceed font size by at least 8 pixels.")
