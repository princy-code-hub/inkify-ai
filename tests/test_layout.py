"""Tests for layout and deterministic notebook rendering."""
import pytest
from inkify.models import Settings
from inkify.fonts import load_font, catalog
from inkify.layout import wrap_lines, paginate
from inkify.handwriting import render_notes
from inkify.validation import validate

def test_wrap():
    """Long words wrap and blank lines remain visible."""
    settings = Settings()
    lines = wrap_lines("Hello\n\n" + "W"*200, load_font("Caveat", 32), settings)
    assert "" in lines
    assert len(lines) > 3
    assert len(paginate(lines * 20, settings)) > 1

def test_render():
    """Rendering the same input twice produces identical pages."""
    first = render_notes("Hello world", Settings())
    second = render_notes("Hello world", Settings())
    assert first[0].tobytes() == second[0].tobytes()
    assert len(catalog()) >= 5

def test_empty():
    """Empty input is rejected."""
    with pytest.raises(ValueError):
        validate(" ", Settings())
