"""
===============================================================================
Project     : SafeAI
Module      : Startup Check

Description :
Lists programs that open when Windows starts, and can stop them from opening.

SafeAI never deletes a startup entry. It uses the same on/off switch as the
Startup apps page in Task Manager, so the user can also change it there.
Scheduled tasks, services and Microsoft Store apps are not covered yet.

===============================================================================
"""


import os
import struct
import time

import change_log
import windows_tools


CURRENT_VERSION = r"Software\Microsoft\Windows\CurrentVersion"
APPROVED = CURRENT_VERSION + r"\Explorer\StartupApproved"
START_MENU = r"Microsoft\Windows\Start Menu\Programs\Startup"

# source: (scope, where entries are listed, where the on/off switch is stored)
REGISTRY_SOURCES = {
    "user_run": (
        "user", CURRENT_VERSION + r"\Run", APPROVED + r"\Run"),
    "machine_run": (
        "machine", CURRENT_VERSION + r"\Run", APPROVED + r"\Run"),
    "machine_run_32": (
        "machine",
        r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run",
        APPROVED + r"\Run32"),
}

FOLDER_SOURCES = {
    "user_folder": ("user", "APPDATA", APPROVED + r"\StartupFolder"),
    "machine_folder": ("machine", "ProgramData", APPROVED + r"\StartupFolder"),
}

# The Windows Security icon. Turning it off would hide security warnings.
KEEP = {"securityhealth"}


def get_switch(source):
    """Return (scope, registry key) of the on/off switch for a source."""

    scope, _, key = {**REGISTRY_SOURCES, **FOLDER_SOURCES}[source]

    return scope, key


def is_enabled(switch):
    """Read a switch value. Windows uses an odd first byte for 'off'."""

    return not switch or switch[0] % 2 == 0


def make_disabled_switch():
    """Return the value Task Manager saves when a program is turned off."""

    # Windows counts time in 100 ns steps from the year 1601.
    windows_time = int((time.time() + 11644473600) * 10_000_000)

    return struct.pack("<IQ", 3, windows_time)


def list_folder(variable):
    """Return {file name: path} for a Startup folder."""

    base = os.environ.get(variable)

    if not base:
        return {}

    folder = os.path.join(base, START_MENU)

    try:
        names = os.listdir(folder)
    except FileNotFoundError:
        return {}

    return {
        name: os.path.join(folder, name)
        for name in names if name.lower() != "desktop.ini"
    }


def get_startup_programs():
    """
    Collect programs that can open when Windows starts.

    Returns
    -------
    list
        Dictionaries with "source", "name", "command" and "enabled".
    """

    entries = {}

    for source, (scope, key, _) in REGISTRY_SOURCES.items():
        entries[source] = windows_tools.read_registry_values(scope, key)

    for source, (_, variable, _) in FOLDER_SOURCES.items():
        entries[source] = list_folder(variable)

    programs = []

    for source, commands in entries.items():

        switches = windows_tools.read_registry_values(*get_switch(source))

        for name, command in commands.items():

            if not name or not command:
                continue

            programs.append({
                "source": source,
                "name": name,
                "command": str(command),
                "enabled": is_enabled(switches.get(name)),
            })

    return programs


def check_startup():
    """
    Check startup programs.

    Returns
    -------
    dict
        "status" is "ok", "review" or "unknown". "items" lists the programs
        that the user could turn off.
    """

    if not windows_tools.is_windows():
        return {"check": "startup", "status": "unknown", "items": []}

    try:
        programs = get_startup_programs()
    except OSError:
        return {"check": "startup", "status": "unknown", "items": []}

    items = [
        program for program in programs
        if program["enabled"] and program["name"].lower() not in KEEP
    ]

    return {
        "check": "startup",
        "status": "review" if items else "ok",
        "items": items,
    }


def turn_off_startup(program):
    """Stop a program from opening when Windows starts."""

    scope, key = get_switch(program["source"])
    name = program["name"]
    previous = windows_tools.read_registry_values(scope, key).get(name)

    change = change_log.add_change("startup", name, {
        "source": program["source"],
        "previous": previous.hex() if previous else None,
    })

    try:
        windows_tools.write_registry_bytes(
            scope, key, name, make_disabled_switch()
        )
    except (OSError, windows_tools.WindowsToolError):
        change_log.remove_change(change["id"])
        raise


def undo_startup(change):
    """Put a startup program's switch back as it was."""

    scope, key = get_switch(change["details"]["source"])
    previous = change["details"]["previous"]

    windows_tools.write_registry_bytes(
        scope, key, change["name"],
        bytes.fromhex(previous) if previous else None,
    )

    change_log.remove_change(change["id"])
