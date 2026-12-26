"""
===============================================================================
Project     : SafeAI
Module      : Windows Update Check

Description :
Finds missing Windows updates and updates that are waiting for a restart.
Optional updates and Defender's daily definitions are not counted. The fix is
guided, because installing updates can restart the computer.

===============================================================================
"""


import windows_tools


# Defender's definitions change several times a day.
DEFINITION_UPDATES = "e0789628-ce08-4437-be74-2495b842f43b"

READ_RESTART = """
[bool](New-Object -ComObject Microsoft.Update.SystemInfo).RebootRequired
"""

READ_UPDATES = """
$searcher = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher()
$found = $searcher.Search("IsInstalled=0 and IsHidden=0 and BrowseOnly=0")
if ($found.ResultCode -ne 2) { throw 'The search did not finish' }
foreach ($update in $found.Updates) {
    $categories = @($update.Categories | ForEach-Object { $_.CategoryID })
    if ($categories -notcontains $data) { [string]$update.Title }
}
"""


def check_updates():
    """
    Check Windows updates.

    Returns
    -------
    dict
        "status" is "ok", "problem" or "unknown". "restart" tells whether a
        restart is waiting. "items" lists the names of missing updates.
    """

    result = {
        "check": "updates", "status": "unknown", "items": [], "restart": False
    }

    if not windows_tools.is_windows():
        return result

    try:
        result["restart"] = windows_tools.query(READ_RESTART)[0]
        result["items"] = windows_tools.query(
            READ_UPDATES, DEFINITION_UPDATES, timeout=300)
    except (IndexError, windows_tools.WindowsToolError):
        # A waiting restart is worth reporting even if the search failed.
        result["status"] = "problem" if result["restart"] else "unknown"
        return result

    needs_action = result["restart"] or result["items"]
    result["status"] = "problem" if needs_action else "ok"

    return result
