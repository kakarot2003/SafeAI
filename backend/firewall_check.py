"""
===============================================================================
Project     : SafeAI
Module      : Firewall Check

Description :
Finds out whether the Windows firewall is on, and can turn it on.

===============================================================================
"""


import change_log
import windows_tools


PROFILES = ("Domain", "Private", "Public")

# ActiveStore is the setting in force, including any set by an organization.
READ_PROFILES = """
try { $profiles = Get-NetFirewallProfile -PolicyStore ActiveStore }
catch { $profiles = Get-NetFirewallProfile }
$profiles | ForEach-Object {
    @{ name = [string]$_.Name; enabled = ([string]$_.Enabled -eq 'True') }
}
"""

# Windows Server has no Security Center, so an error means "none found".
READ_OTHER_FIREWALLS = """
try {
    Get-CimInstance -Namespace root/SecurityCenter2 -ClassName FirewallProduct |
        ForEach-Object { [string]$_.displayName }
} catch { }
"""

SET_PROFILES = """
Set-NetFirewallProfile -Name $data.profiles -Enabled $data.enabled
"""


def get_disabled_profiles():
    """Return the names of the network types where the firewall is off."""

    profiles = {
        item["name"]: item["enabled"]
        for item in windows_tools.query(READ_PROFILES)
    }

    if set(profiles) != set(PROFILES):
        raise windows_tools.WindowsToolError("Unexpected firewall profiles")

    return [name for name in PROFILES if not profiles[name]]


def check_firewall():
    """
    Check the firewall.

    Returns
    -------
    dict
        "status" is "ok", "problem", "review" (another firewall is installed)
        or "unknown". "items" lists what was found.
    """

    if not windows_tools.is_windows():
        return {"check": "firewall", "status": "unknown", "items": []}

    try:
        disabled = get_disabled_profiles()

        if not disabled:
            return {"check": "firewall", "status": "ok", "items": []}

        others = windows_tools.query(READ_OTHER_FIREWALLS)
    except windows_tools.WindowsToolError:
        return {"check": "firewall", "status": "unknown", "items": []}

    if others:
        return {"check": "firewall", "status": "review", "items": others}

    return {"check": "firewall", "status": "problem", "items": disabled}


def set_profiles(profiles, enabled):
    """Turn the firewall on or off, and confirm that it worked."""

    if not profiles or not set(profiles) <= set(PROFILES):
        raise ValueError("Unknown firewall profile")

    windows_tools.run_as_administrator(
        SET_PROFILES,
        {"profiles": profiles, "enabled": "True" if enabled else "False"},
    )

    disabled = set(get_disabled_profiles())
    worked = disabled.isdisjoint(profiles) if enabled else (
        disabled.issuperset(profiles)
    )

    if not worked:
        raise windows_tools.WindowsToolError("The firewall did not change")


def turn_on_firewall(profiles):
    """Turn the firewall on for the given network types."""

    change = change_log.add_change(
        "firewall", "Windows firewall", {"profiles": profiles}
    )

    try:
        set_profiles(profiles, True)
    except windows_tools.NotApprovedError:
        change_log.remove_change(change["id"])
        raise


def undo_firewall(change):
    """Turn the firewall back off where SafeAI turned it on."""

    set_profiles(change["details"]["profiles"], False)
    change_log.remove_change(change["id"])
