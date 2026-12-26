"""
===============================================================================
Project     : SafeAI
Module      : Suspicious Program Check

Description :
Rates running programs using their location, signature and name.

SafeAI never calls a program malware and never deletes it. It explains the
risk and offers a Microsoft Defender scan.

===============================================================================
"""


import os

import process_scanner
import windows_tools
from risk_engine import calculate_risk


READ_SIGNATURES = """
foreach ($path in $data) {
    $status = 'UnknownError'
    $signer = ''
    try {
        $signature = Get-AuthenticodeSignature -LiteralPath $path
        $status = [string]$signature.Status
        if ($signature.SignerCertificate) {
            $signer = $signature.SignerCertificate.GetNameInfo('SimpleName', $false)
        }
    } catch { }
    @{ path = $path; status = $status; signer = $signer }
}
"""

# -DisableRemediation makes Defender report without removing anything.
SCAN_FILE = """
& $data.scanner -Scan -ScanType 3 -File $data.path -DisableRemediation | Out-Null
exit $LASTEXITCODE
"""


def get_signatures(paths):
    """Return {path: {"status", "signer"}} as reported by Windows."""

    if not paths:
        return {}

    results = windows_tools.query(READ_SIGNATURES, sorted(paths), timeout=300)

    return {item["path"]: item for item in results}


def group_by_program(processes):
    """Combine processes that run the same file. Skips unknown paths."""

    programs = {}

    for process in processes:

        if process["path"] == "Unknown":
            continue

        program = programs.setdefault(process["path"], {
            "name": process["name"],
            "path": process["path"],
            "pids": [],
            "connections": 0,
        })

        program["pids"].append(process["pid"])
        program["connections"] += process["connections"]

    return list(programs.values())


def check_programs():
    """
    Check running programs.

    Returns
    -------
    dict
        "status" is "ok", "review", "problem" or "unknown". "items" lists
        MEDIUM and HIGH programs, riskiest first. "not_checked" counts the
        processes whose location Windows does not share.
    """

    if not windows_tools.is_windows():
        return {"check": "programs", "status": "unknown", "items": []}

    processes = process_scanner.get_process_information()
    programs = group_by_program(processes)

    try:
        signatures = get_signatures([item["path"] for item in programs])
    except windows_tools.WindowsToolError:
        return {"check": "programs", "status": "unknown", "items": []}

    for program in programs:
        signature = signatures.get(program["path"], {})
        program["signature"] = signature.get("status", "UnknownError")
        program["signer"] = signature.get("signer", "")
        program.update(calculate_risk(program))

    items = sorted(
        (item for item in programs if item["risk"] != "LOW"),
        key=lambda item: -item["score"],
    )

    status = "ok"

    if items:
        status = "problem" if items[0]["risk"] == "HIGH" else "review"

    return {
        "check": "programs",
        "status": status,
        "items": items,
        "not_checked": sum(item["path"] == "Unknown" for item in processes),
    }


def scan_with_defender(path):
    """
    Ask Microsoft Defender to scan one file without removing anything.

    Returns
    -------
    str
        "clean" (no known threat), "attention" (a threat was found or the
        scan did not finish) or "unavailable".
    """

    # A 32-bit Python sees the 32-bit folder in ProgramFiles, so
    # ProgramW6432, which is always the real one, comes first.
    folder = os.environ.get("ProgramW6432") or os.environ.get(
        "ProgramFiles", r"C:\Program Files")
    scanner = os.path.join(folder, "Windows Defender", "MpCmdRun.exe")

    if not os.path.isfile(scanner):
        return "unavailable"

    code = windows_tools.run_as_administrator(
        SCAN_FILE, {"scanner": scanner, "path": path}
    )

    return "clean" if code == 0 else "attention"
