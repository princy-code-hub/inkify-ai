from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    font: str = "Caveat"
    font_size: int = 32
    char_spacing: float = 0
    word_spacing: float = 5
    line_spacing: int = 42
    ink: str = "#24468A"
    paper: str = "Ruled"
    size: str = "A4"
    background: str = "#FFFEF7"
    margin: int = 90
    alignment: str = "Left"
    variation: float = 0.5
    page_numbers: bool = True
    seed: int = 42
