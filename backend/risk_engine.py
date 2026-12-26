"""
===============================================================================
Project     : SafeAI
Module      : Risk Assessment Engine

Description :
Rates a program from its name, its location and its digital signature.
Returns rule ids, not sentences. The wording lives in text/<language>.json.

===============================================================================
"""


import ntpath
import os


LOW_LIMIT = 40
HIGH_LIMIT = 75

TEMP_FOLDERS = {"temp", "tmp"}

# Windows programs that malware often copies the name of.
WINDOWS_PROGRAM_NAMES = {
    "csrss.exe", "explorer.exe", "lsass.exe", "services.exe", "smss.exe",
    "svchost.exe", "wininit.exe", "winlogon.exe",
}


def normalize_path(path):
    """Return a lower-case Windows path without '..' or a '\\\\?\\' prefix."""

    if path.startswith("\\\\?\\"):
        path = path[4:]

    return ntpath.normpath(path).lower()


def is_inside(path, folder):
    """Tell whether a normalized path is inside a folder."""

    return bool(folder) and path.startswith(
        normalize_path(folder).rstrip("\\") + "\\"
    )


def get_windows_folder():
    """Return the folder where Windows is installed."""

    return os.environ.get("SystemRoot") or r"C:\Windows"


def get_program_folders():
    """Return the folders where only an administrator can install programs."""

    names = ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432")
    folders = {os.environ[name] for name in names if os.environ.get(name)}

    return folders or {r"C:\Program Files", r"C:\Program Files (x86)"}


def rate_location(path):
    """Return (score, rule id) for the folder a program runs from."""

    if path in ("", "unknown"):
        return 55, "path_unavailable"

    path = normalize_path(path)
    folders = set(path.split("\\")[:-1])
    windows = get_windows_folder()

    # Ordinary programs can write to Windows\Temp, so it is not trusted.
    if is_inside(path, ntpath.join(windows, "Temp")):
        return 85, "temp_folder"

    if is_inside(path, windows):
        return 5, "windows_folder"

    if any(is_inside(path, folder) for folder in get_program_folders()):
        return 10, "program_files"

    if folders & TEMP_FOLDERS:
        return 85, "temp_folder"

    if "downloads" in folders:
        return 60, "downloads_folder"

    return 50, "other_folder"


def rate_signature(signature):
    """Return (score change, rule id) for a Windows signature status."""

    if signature is None:
        return 0, None

    if signature == "Valid":
        return -30, "signature_valid"

    if signature == "NotSigned":
        return 10, "signature_missing"

    return 10, "signature_unverified"


def get_risk_level(score):
    """Convert a score from 0 to 100 into LOW, MEDIUM or HIGH."""

    if score < LOW_LIMIT:
        return "LOW"

    if score < HIGH_LIMIT:
        return "MEDIUM"

    return "HIGH"


def calculate_risk(process_information):
    """
    Calculate the risk level for a program.

    Parameters
    ----------
    process_information : dict
        "path", and optionally "name" and "signature" (the status reported
        by Windows, such as "Valid", "NotSigned" or "HashMismatch").

    Returns
    -------
    dict
        "risk", "score" and "reasons" (a list of rule ids).
    """

    path = process_information.get("path") or ""
    path = "" if path.lower() == "unknown" else path
    name = (process_information.get("name") or "").lower()
    signature = process_information.get("signature")

    score, location = rate_location(path)
    reasons = [location]

    change, signature_reason = rate_signature(signature)
    score += change

    if signature_reason:
        reasons.append(signature_reason)

    if signature == "HashMismatch":
        score = max(score, 90)
        reasons[-1] = "signature_broken"

    trusted = location in ("windows_folder", "path_unavailable")

    if name in WINDOWS_PROGRAM_NAMES and not trusted:
        score = max(score, 95)
        reasons.append("copies_windows_name")

    score = max(0, min(100, score))

    return {
        "risk": get_risk_level(score),
        "score": score,
        "reasons": reasons,
    }
