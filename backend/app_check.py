"""
===============================================================================
Project     : SafeAI
Module      : Unknown App Check

Description :
Lists apps that were installed recently or do not say who made them, so the
user can spot any they do not remember. The fix is guided: SafeAI never
uninstalls an app itself.

===============================================================================
"""


from datetime import date, datetime, timedelta

import installed_apps
import windows_tools


RECENT_DAYS = 90


def parse_date(text):
    """Convert YYYYMMDD into a date, or None if it is missing or wrong."""

    try:
        return datetime.strptime(text, "%Y%m%d").date()
    except ValueError:
        return None


def select_apps(apps, today):
    """Return apps worth a look, newest first and without repeats."""

    selected = {}

    for app in apps:

        if app["hidden"]:
            continue

        installed = parse_date(app["install_date"])
        is_recent = (
            installed is not None
            and installed >= today - timedelta(days=RECENT_DAYS)
        )

        if is_recent or not app["publisher"]:
            selected[app["name"]] = {
                "name": app["name"],
                "publisher": app["publisher"],
                "installed": installed.isoformat() if installed else None,
            }

    return sorted(
        selected.values(), key=lambda app: app["installed"] or "",
        reverse=True,
    )


def check_apps():
    """
    Check installed apps.

    Returns
    -------
    dict
        "status" is "ok", "review" or "unknown". "items" lists apps with
        "name", "publisher" and "installed" (a date or None).
    """

    if not windows_tools.is_windows():
        return {"check": "apps", "status": "unknown", "items": []}

    try:
        items = select_apps(installed_apps.get_installed_apps(), date.today())
    except OSError:
        return {"check": "apps", "status": "unknown", "items": []}

    return {
        "check": "apps", "status": "review" if items else "ok", "items": items
    }
