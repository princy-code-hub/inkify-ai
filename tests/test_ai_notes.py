"""Tests for study tools and consent."""
import pytest
from inkify.study_assistant import study_notes

def test_local():
    """Local notes retain source sentences."""
    notes = study_notes("Plants need sunlight. Plants make food.")
    assert "Plants" in notes["Summary"]

