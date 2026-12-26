"""
===============================================================================
Project     : SafeAI
Module      : Change Log

Description :
Remembers every change SafeAI makes, so that it can be undone.

===============================================================================
"""


import json
import os
import uuid
from datetime import datetime
from pathlib import Path


def get_log_path():
    """Return the file that stores SafeAI's changes."""

    folder = os.environ.get("LOCALAPPDATA") or Path.home()

    return Path(folder) / "SafeAI" / "changes.json"


def load_changes():
    """Return the changes that can still be undone, oldest first."""

    try:
        return json.loads(get_log_path().read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def save_changes(changes):
    """Replace the saved changes in one step, so a crash cannot damage them."""

    path = get_log_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(changes, indent=2), encoding="utf-8")
    temporary.replace(path)


def add_change(kind, name, details):
    """Save a change before it is made. Returns the saved change."""

    change = {
        "id": uuid.uuid4().hex,
        "kind": kind,
        "name": name,
        "time": datetime.now().isoformat(timespec="seconds"),
        "details": details,
    }

    save_changes(load_changes() + [change])

    return change


def remove_change(change_id):
    """Forget a change that failed or was undone."""

    save_changes([item for item in load_changes() if item["id"] != change_id])
