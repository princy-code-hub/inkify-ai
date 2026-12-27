from pathlib import Path
from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "font_files"

def catalog():
    """Return bundled font names mapped to their file paths."""
    return {p.stem: p for p in sorted(ROOT.glob("*.ttf"))}

def load_font(name, size):
    """Load a bundled font at the requested pixel size."""
    path = catalog().get(name)
    if path:
        return ImageFont.truetype(str(path), size)
    raise ValueError("Selected font is missing. Restore the bundled font files.")
