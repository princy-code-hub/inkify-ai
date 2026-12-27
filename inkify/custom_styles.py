"""Local fixed-grid handwriting samples. Profiles contain cropped glyphs."""
from io import BytesIO
from pathlib import Path
import json
import re
from PIL import Image, ImageDraw

CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
COLS = 8
ROWS = 8
CELL = 120
STORE = Path.home() / ".inkify" / "profiles"

def template():
    """Create a labeled grid for collecting handwritten character samples."""
    image = Image.new("RGB", (COLS*CELL, ROWS*CELL), "white")
    draw = ImageDraw.Draw(image)
    for i, char in enumerate(CHARS):
        x, y = i % COLS * CELL, i // COLS * CELL
        draw.rectangle((x, y, x+CELL-1, y+CELL-1), outline="#bbbbbb")
        draw.text((x+5, y+4), char, fill="#999999")
    return image

def extract(data):
    """Crop glyph regions from a straight, aligned image of the template."""
    with Image.open(BytesIO(data)) as source:
        if source.width * source.height > 20_000_000:
            raise ValueError("Image is too large.")
        image = source.convert("RGB").resize((COLS*CELL, ROWS*CELL))
    regions = {}
    for i, char in enumerate(CHARS):
        x, y = i % COLS * CELL, i // COLS * CELL
        # Exclude grid borders and printed labels.
        crop = image.crop((x+8, y+25, x+CELL-8, y+CELL-8))
        gray = crop.convert("L")
        box = gray.point(lambda p: 255 if p < 150 else 0).getbbox()
        if box:
            regions[char] = crop.crop(box)
    return regions

def save_profile(name, regions):
    """Save reviewed glyph images locally under a validated profile name."""
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", name):
        raise ValueError("Use 1–40 letters, digits, underscores or hyphens.")
    folder = STORE / name
    folder.mkdir(parents=True, exist_ok=False)
    for char, image in regions.items():
        if char in CHARS:
            image.save(folder / (str(CHARS.index(char)) + ".png"))

def load_profile(name):
    """Read saved character images for a local profile."""
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", name):
        raise ValueError("Invalid profile name.")
    result = {}
    for path in (STORE / name).glob("*.png"):
        if path.stem.isdigit() and int(path.stem) < len(CHARS):
            with Image.open(path) as image:
                result[CHARS[int(path.stem)]] = image.copy()
    return result

def list_profiles():
    """Return names of profiles stored on this machine."""
    return sorted(p.name for p in STORE.iterdir() if p.is_dir()) if STORE.exists() else []

def delete_profile(name):
    """Remove the saved glyph images and directory for a profile."""
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", name):
        raise ValueError("Invalid profile name.")
    folder = STORE / name
    for path in folder.glob("*.png"):
        path.unlink()
    folder.rmdir()
