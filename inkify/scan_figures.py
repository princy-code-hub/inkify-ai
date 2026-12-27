"""Locate likely figures in a scanned page after masking recognized words."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import subprocess
from PIL import Image, ImageOps, ImageDraw, ImageFilter

def scan_regions(image):
    """Return positioned OCR lines and candidate figure crops for a Windows scan."""
    if os.name != "nt":
        raise ValueError("Scanned figure detection currently requires Windows OCR.")
    image = image.convert("RGB")
    image.thumbnail((2500,2500))
    with TemporaryDirectory(prefix="inkify-figures-") as folder:
        path = Path(folder) / "scan.png"
        image.save(path)
        run = subprocess.run(["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",
            str(Path(__file__).with_name("windows_ocr.ps1")), "-ImagePath", str(path), "-AsJson"],
            capture_output=True, encoding="utf-8", errors="replace", timeout=90,
            creationflags=subprocess.CREATE_NO_WINDOW)
        if run.returncode:
            raise ValueError("Windows OCR failed: " + run.stderr[-300:])
        result = json.loads(run.stdout.lstrip("\ufeff"))
    gray = ImageOps.grayscale(image)
    draw = ImageDraw.Draw(gray)
    for word in result["words"]:
        x,y,w,h = (word[k] for k in ("x","y","w","h"))
        draw.rectangle((x-4,y-4,x+w+4,y+h+4), fill=255)
    # Join nearby ink into coarse tiles, then find connected components.
    mask = gray.point(lambda p: 255 if p < 155 else 0)
    mask = mask.filter(ImageFilter.MaxFilter(21))
    tile = 20
    grid = mask.resize((max(1, image.width//tile), max(1, image.height//tile)))
    pixels = grid.load()
    occupied = {(x,y) for y in range(grid.height) for x in range(grid.width) if pixels[x,y] > 25}
    regions = []
    while occupied:
        seed = occupied.pop()
        stack = [seed]
        group = [seed]
        while stack:
            x,y = stack.pop()
            for neighbor in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if neighbor in occupied:
                    occupied.remove(neighbor)
                    stack.append(neighbor)
                    group.append(neighbor)
        xs, ys = zip(*group)
        x0,y0 = min(xs)*tile, min(ys)*tile
        x1,y1 = min(image.width,(max(xs)+1)*tile), min(image.height,(max(ys)+1)*tile)
        if x1-x0 >= image.width*0.15 and y1-y0 >= image.height*0.045 and (x1-x0)*(y1-y0) < image.width*image.height*0.7:
            if y0 < image.height * 0.035 or y1 > image.height * 0.96:
                continue
            crop = image.crop((x0,y0,x1,y1))
            # Reject missed text blocks that OCR can recognize when isolated.
            from .document_ocr import windows_image
            recognized = windows_image(crop.copy()).split()
            if len(recognized) >= 4:
                continue
            regions.append((y0, crop))
    lines = [(line["y"], line["text"]) for line in result["lines"]]
    return lines, regions
