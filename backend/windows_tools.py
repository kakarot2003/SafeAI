"""
===============================================================================
Project     : SafeAI
Module      : Windows Tools

Description :
The only module that talks to PowerShell and the Windows registry.

Values are always sent to PowerShell as encoded data, never pasted into a
script. Program names come from the computer being checked, so a hostile name
must not be able to run as a command.

===============================================================================
"""


import base64
import json
import os
import subprocess
import sys

try:
    import winreg
except ImportError:  # Not running on Windows.
    winreg = None


NOT_APPROVED = 1223  # Windows error code for "cancelled by the user".


class WindowsToolError(Exception):
    """A Windows command could not be completed."""


class NotApprovedError(WindowsToolError):
    """The user did not give administrator permission."""


def is_windows():
    """Tell whether SafeAI is running on Windows."""

    return sys.platform == "win32"


def encode_script(script):
    """Encode a script for PowerShell's -EncodedCommand option."""

    return base64.b64encode(script.encode("utf-16-le")).decode("ascii")


def encode_data(data):
    """Encode data so that a script can load it safely."""

    return base64.b64encode(json.dumps(data).encode("utf-8")).decode("ascii")


def run_script(script, input_text="", timeout=120):
    """Run a PowerShell script and return the finished process."""

    folder = os.environ.get("SystemRoot", r"C:\Windows")
    powershell = os.path.join(
        folder, "System32", "WindowsPowerShell", "v1.0", "powershell.exe"
    )

    # PowerShell 7 sets PSModulePath to modules this version cannot load.
    environment = {
        name: value for name, value in os.environ.items()
        if name.upper() != "PSMODULEPATH"
    }

    try:
        return subprocess.run(
            [powershell, "-NoProfile", "-NonInteractive",
             "-EncodedCommand", encode_script(script)],
            input=input_text, capture_output=True, text=True, errors="replace",
            timeout=timeout, env=environment,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise WindowsToolError(str(error)) from error


def query(script, data=None, timeout=120):
    """
    Run a script that only reads, and return its results as a list.

    The script can use $data, which holds the data argument.
    """

    wrapper = f"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$utf8 = [Text.Encoding]::UTF8
$text = [Console]::In.ReadToEnd().Trim()
$data = $utf8.GetString([Convert]::FromBase64String($text)) | ConvertFrom-Json
$result = @(& {{ {script} }})
$json = ConvertTo-Json -InputObject $result -Compress -Depth 4
[Convert]::ToBase64String($utf8.GetBytes($json))
"""

    process = run_script(wrapper, encode_data(data), timeout)

    if process.returncode != 0:
        raise WindowsToolError(process.stderr.strip()[-500:])

    try:
        return json.loads(base64.b64decode(process.stdout.strip()))
    except ValueError as error:
        raise WindowsToolError("Unreadable PowerShell output") from error


def run_as_administrator(script, data=None, timeout=600):
    """
    Run a script after Windows asks the user for administrator permission.

    Returns the exit code. The script can use $data.
    """

    elevated = f"""
$ErrorActionPreference = 'Stop'
$json = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{encode_data(data)}'))
$data = $json | ConvertFrom-Json
try {{ {script} }} catch {{ exit 1 }}
"""

    launcher = f"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$options = '-NoProfile -NonInteractive -EncodedCommand {encode_script(elevated)}'
$program = Join-Path $PSHOME 'powershell.exe'
try {{
    $process = Start-Process -FilePath $program -ArgumentList $options `
        -Verb RunAs -WindowStyle Hidden -Wait -PassThru
}} catch {{ exit {NOT_APPROVED} }}
exit $process.ExitCode
"""

    code = run_script(launcher, timeout=timeout).returncode

    if code == NOT_APPROVED:
        raise NotApprovedError("Administrator permission was not given")

    return code


# Windows Server has no Security Center, so an error means "none found".
READ_SECURITY_PRODUCTS = """
try {
    Get-CimInstance -Namespace root/SecurityCenter2 -ClassName $data |
        ForEach-Object { [string]$_.displayName }
} catch { }
"""


def get_security_products(kind):
    """Return installed "FirewallProduct" or "AntiVirusProduct" names."""

    return query(READ_SECURITY_PRODUCTS, kind)


def open_settings(page):
    """Open a page of the Windows Settings app, such as 'windowsdefender'."""

    os.startfile(f"ms-settings:{page}")


# -----------------------------------------------------------------------------
# Registry. "user" is the current user, "machine" is every user.
# -----------------------------------------------------------------------------

def get_hive(scope):
    """Return the registry hive for a scope."""

    return {
        "user": winreg.HKEY_CURRENT_USER,
        "machine": winreg.HKEY_LOCAL_MACHINE,
    }[scope]


def read_registry_values(scope, key):
    """Return {name: value} for a registry key, or {} if it is missing."""

    access = winreg.KEY_READ | winreg.KEY_WOW64_64KEY
    values = {}

    try:
        with winreg.OpenKey(get_hive(scope), key, 0, access) as handle:
            for index in range(winreg.QueryInfoKey(handle)[1]):
                name, value, _ = winreg.EnumValue(handle, index)
                values[name] = value
    except FileNotFoundError:
        return {}

    return values


def read_registry_subkeys(scope, key):
    """Return the values of every key inside a registry key, as a list."""

    access = winreg.KEY_READ | winreg.KEY_WOW64_64KEY

    try:
        with winreg.OpenKey(get_hive(scope), key, 0, access) as handle:
            count = winreg.QueryInfoKey(handle)[0]
            names = [winreg.EnumKey(handle, index) for index in range(count)]
    except FileNotFoundError:
        return []

    return [read_registry_values(scope, f"{key}\\{name}") for name in names]


def write_registry_bytes(scope, key, name, value):
    """
    Save a binary registry value, or remove it when value is None.

    Machine-wide values need administrator permission.
    """

    if scope == "machine":
        write_machine_bytes(key, name, value)
        return

    access = winreg.KEY_WRITE | winreg.KEY_WOW64_64KEY

    with winreg.CreateKeyEx(get_hive(scope), key, 0, access) as handle:
        if value is not None:
            winreg.SetValueEx(handle, name, 0, winreg.REG_BINARY, value)
            return

        try:
            winreg.DeleteValue(handle, name)
        except FileNotFoundError:
            pass


def write_machine_bytes(key, name, value):
    """Save or remove a machine-wide binary value as administrator."""

    script = """
$base = [Microsoft.Win32.RegistryKey]::OpenBaseKey('LocalMachine', 'Registry64')
$key = $base.CreateSubKey($data.key)
if ($null -eq $data.value) { $key.DeleteValue($data.name, $false) }
else { $key.SetValue($data.name, [byte[]]$data.value, 'Binary') }
"""

    data = {
        "key": key,
        "name": name,
        "value": None if value is None else list(value),
    }

    if run_as_administrator(script, data) != 0:
        raise WindowsToolError("The registry value could not be changed")
