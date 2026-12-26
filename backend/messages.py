"""
===============================================================================
Project     : SafeAI
Module      : Messages

Description :
Loads the words shown to the user. To add a language, copy text/en.json to
text/<language>.json and translate it. Missing entries fall back to English.

===============================================================================
"""


import json
from functools import lru_cache
from pathlib import Path


TEXT_FOLDER = Path(__file__).parent / "text"
DEFAULT_LANGUAGE = "en"


@lru_cache
def load_language(language):
    """Return every text for a language."""

    path = TEXT_FOLDER / f"{language}.json"

    return json.loads(path.read_text(encoding="utf-8"))


def get_text(key, language=DEFAULT_LANGUAGE, **values):
    """Return the text for a key, with {placeholders} filled in."""

    text = load_language(language).get(key)

    if text is None:
        text = load_language(DEFAULT_LANGUAGE)[key]

    return text.format(**values)
