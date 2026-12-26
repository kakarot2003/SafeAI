"""
===============================================================================
Project     : SafeAI
Module      : Virus Protection Check

Description :
Finds out whether Microsoft Defender or another antivirus is protecting the
computer. The fix is guided, because Windows blocks other programs from
changing Defender's settings.

===============================================================================
"""


import windows_tools


MAX_DEFINITION_AGE_DAYS = 7

READ_DEFENDER = """
$status = Get-MpComputerStatus
@{
    enabled = [bool]($status.AntivirusEnabled -and $status.RealTimeProtectionEnabled)
    age = [long]$status.AntivirusSignatureAge
}
"""


def get_defender_status():
    """Return Defender's status, or None if Defender is not available."""

    try:
        return windows_tools.query(READ_DEFENDER)[0]
    except (IndexError, windows_tools.WindowsToolError):
        return None


def get_other_antivirus():
    """Return the names of installed antivirus programs besides Defender."""

    return [
        name for name in windows_tools.get_security_products("AntiVirusProduct")
        if "defender" not in name.lower()
    ]


def check_antivirus():
    """
    Check virus protection.

    Returns
    -------
    dict
        "status" is "ok", "problem", "review" (another antivirus is
        installed) or "unknown". "items" lists what was found: "off",
        "outdated" or the names of other antivirus programs.
    """

    result = {"check": "antivirus", "status": "unknown", "items": []}

    if not windows_tools.is_windows():
        return result

    defender = get_defender_status()

    if defender and defender["enabled"]:
        if defender["age"] > MAX_DEFINITION_AGE_DAYS:
            return {**result, "status": "problem", "items": ["outdated"]}

        return {**result, "status": "ok"}

    try:
        others = get_other_antivirus()
    except windows_tools.WindowsToolError:
        return result

    if others:
        return {**result, "status": "review", "items": others}

    if defender:
        return {**result, "status": "problem", "items": ["off"]}

    return result
