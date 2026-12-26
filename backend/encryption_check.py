"""
===============================================================================
Project     : SafeAI
Module      : Encryption Check

Description :
Finds out whether the Windows drive is encrypted, which protects files if the
computer is stolen. The fix is guided, because a user who loses the recovery
key can lose their files.

===============================================================================
"""


import windows_tools


# File Explorer uses this property for its padlock icon. Unlike the BitLocker
# commands, it can be read without administrator permission.
READ_PROTECTION = """
$drive = (New-Object -ComObject Shell.Application).NameSpace($env:SystemDrive)
$drive.Self.ExtendedProperty('System.Volume.BitLockerProtection')
"""

STATUSES = {
    1: "ok",        # Encrypted.
    2: "problem",   # Not encrypted.
    3: "ok",        # Being encrypted now.
    5: "review",    # Encrypted, but protection is paused.
}


def check_encryption():
    """
    Check drive encryption.

    Returns
    -------
    dict
        "status" is "ok", "problem", "review" (protection is paused) or
        "unknown". "items" is always empty.
    """

    result = {"check": "encryption", "status": "unknown", "items": []}

    if not windows_tools.is_windows():
        return result

    try:
        answer = windows_tools.query(READ_PROTECTION)
    except windows_tools.WindowsToolError:
        return result

    if answer:
        result["status"] = STATUSES.get(answer[0], "unknown")

    return result
