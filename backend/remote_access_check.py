"""
===============================================================================
Project     : SafeAI
Module      : Remote Access Check

Description :
Finds ways for someone else to control this computer: Windows Remote Desktop,
and remote-control apps that are installed or running. These apps are
legitimate, but fake tech support callers often ask people to install them.

===============================================================================
"""


import psutil

import change_log
import windows_tools


REMOTE_DESKTOP = r"SYSTEM\CurrentControlSet\Control\Terminal Server"
REMOTE_DESKTOP_POLICY = (
    r"SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services"
)
SWITCH = "fDenyTSConnections"  # 0 means that Remote Desktop is on.

SET_REMOTE_DESKTOP = """
$path = 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Terminal Server'
Set-ItemProperty -Path $path -Name fDenyTSConnections -Value ([int]$data) -Type DWord
"""

UNINSTALL = r"Microsoft\Windows\CurrentVersion\Uninstall"
INSTALLED_APPS = [
    ("machine", "SOFTWARE\\" + UNINSTALL),
    ("machine", "SOFTWARE\\WOW6432Node\\" + UNINSTALL),
    ("user", "SOFTWARE\\" + UNINSTALL),
]

# name shown to the user: text found in the app's name or file name
REMOTE_APPS = {
    "Ammyy Admin": ("ammyy", "aa_v3"),
    "AnyDesk": ("anydesk",),
    "Chrome Remote Desktop": ("chrome remote desktop", "remoting_host"),
    "GoTo": ("gotoassist", "gotomypc", "goto resolve"),
    "LogMeIn": ("logmein",),
    "RemotePC": ("remotepc",),
    "RustDesk": ("rustdesk",),
    "ScreenConnect": ("screenconnect", "connectwise control"),
    "Splashtop": ("splashtop",),
    "Supremo": ("supremo",),
    "TeamViewer": ("teamviewer",),
    "UltraViewer": ("ultraviewer",),
    "VNC": ("tightvnc", "ultravnc", "realvnc", "tigervnc", "vnc server",
            "winvnc", "vncserver"),
    "Zoho Assist": ("zoho assist", "zohoassist", "zohomeeting"),
}


def is_remote_desktop_on():
    """Tell whether Windows accepts Remote Desktop connections."""

    policy = windows_tools.read_registry_values(
        "machine", REMOTE_DESKTOP_POLICY)
    local = windows_tools.read_registry_values("machine", REMOTE_DESKTOP)

    # An organization's policy wins. A missing value means off.
    return policy.get(SWITCH, local.get(SWITCH, 1)) == 0


def get_app_names():
    """Return the names of installed apps and running programs."""

    names = []

    for scope, key in INSTALLED_APPS:
        for values in windows_tools.read_registry_subkeys(scope, key):
            names.append(str(values.get("DisplayName") or ""))

    # Some remote-control apps run without being installed.
    for process in psutil.process_iter(["name"]):
        names.append(process.info["name"] or "")

    return names


def find_remote_apps(names):
    """Return the remote-control apps found in a list of names."""

    names = [name.lower() for name in names]

    return [
        app for app, words in REMOTE_APPS.items()
        if any(word in name for word in words for name in names)
    ]


def check_remote_access():
    """
    Check remote access.

    Returns
    -------
    dict
        "status" is "ok", "review" or "unknown". "remote_desktop" tells
        whether Remote Desktop is on. "items" lists remote-control apps.
    """

    result = {
        "check": "remote", "status": "unknown", "items": [],
        "remote_desktop": False,
    }

    if not windows_tools.is_windows():
        return result

    try:
        result["remote_desktop"] = is_remote_desktop_on()
        result["items"] = find_remote_apps(get_app_names())
    except OSError:
        return result

    found = result["remote_desktop"] or result["items"]
    result["status"] = "review" if found else "ok"

    return result


def set_remote_desktop(enabled):
    """Turn Remote Desktop on or off, and confirm that it worked."""

    windows_tools.run_as_administrator(
        SET_REMOTE_DESKTOP, 0 if enabled else 1)

    if is_remote_desktop_on() != enabled:
        raise windows_tools.WindowsToolError("Remote Desktop did not change")


def turn_off_remote_desktop():
    """Stop Windows from accepting Remote Desktop connections."""

    change = change_log.add_change("remote", "Remote Desktop", {})

    try:
        set_remote_desktop(False)
    except windows_tools.NotApprovedError:
        change_log.remove_change(change["id"])
        raise


def undo_remote_desktop(change):
    """Turn Remote Desktop back on."""

    set_remote_desktop(True)
    change_log.remove_change(change["id"])
