"""
===============================================================================
Project     : SafeAI
Module      : Installed Apps

Description :
Reads the list of installed apps from the registry. Microsoft Store apps are
not included.

===============================================================================
"""


import windows_tools


UNINSTALL = r"Microsoft\Windows\CurrentVersion\Uninstall"
SOURCES = [
    ("machine", "SOFTWARE\\" + UNINSTALL),
    ("machine", "SOFTWARE\\WOW6432Node\\" + UNINSTALL),
    ("user", "SOFTWARE\\" + UNINSTALL),
]


def get_installed_apps():
    """
    Collect installed apps.

    Returns
    -------
    list
        Dictionaries with "name", "publisher", "install_date" (YYYYMMDD or
        empty) and "hidden", which is True for parts of Windows and add-ons
        that Windows leaves out of its own list.
    """

    apps = []

    for scope, key in SOURCES:
        for values in windows_tools.read_registry_subkeys(scope, key):

            name = str(values.get("DisplayName") or "").strip()

            if not name:
                continue

            apps.append({
                "name": name,
                "publisher": str(values.get("Publisher") or "").strip(),
                "install_date": str(values.get("InstallDate") or "").strip(),
                "hidden": bool(
                    values.get("SystemComponent") == 1
                    or values.get("ParentKeyName")
                    or not values.get("UninstallString")
                ),
            })

    return apps
