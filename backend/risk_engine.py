"""
===============================================================================
Project     : SafeAI
Module      : Risk Assessment Engine
Version     : 0.5.0

Author      : Ankit Raj
Mentor      : CG

Description :
Evaluates process information and assigns a security risk level
based on predefined rules.

===============================================================================
"""


def calculate_risk(process_information):
    """
    Calculate the risk level for a process.

    Parameters
    ----------
    process_information : dict

    Returns
    -------
    dict
    """

    path = process_information.get("path", "").lower()

    risk = "MEDIUM"
    score = 50
    reasons = []
    recommendation = "Review this process."

    if "windows\\system32" in path:
        risk = "LOW"
        score = 5
        reasons.append("Running from Windows System32.")
        recommendation = "No action required."

    elif "program files" in path:
        risk = "LOW"
        score = 10
        reasons.append("Running from Program Files.")
        recommendation = "No action required."

    elif "temp" in path:
        risk = "HIGH"
        score = 85
        reasons.append("Running from Temp directory.")
        recommendation = "Investigate immediately."

    elif "downloads" in path:
        risk = "MEDIUM"
        score = 60
        reasons.append("Running from Downloads folder.")
        recommendation = "Verify this executable."

    elif path == "" or path == "unknown":
        risk = "MEDIUM"
        score = 55
        reasons.append("Executable path unavailable.")
        recommendation = "Further inspection recommended."

    return {
        "risk": risk,
        "score": score,
        "reasons": reasons,
        "recommendation": recommendation
    }