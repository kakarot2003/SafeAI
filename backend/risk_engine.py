"""
===============================================================================
Project     : SafeAI
Module      : Risk Assessment Engine
Version     : 0.5.0

Author      : Ankit Raj
Mentor      : CG

Description :
Analyzes process information and assigns a risk level based on
predefined security rules.

Purpose :
Provide explainable risk assessments that can be used by the
AI Engine, Desktop Dashboard, and Reporting Module.

===============================================================================
"""

# =============================================================================
# FUNCTIONS
# =============================================================================

def calculate_risk(process_information):
    """
    Calculate the security risk of a process.

    Parameters
    ----------
    process_information : dict
        Dictionary containing process information.

    Returns
    -------
    dict
        Risk analysis result.
    """

    path = process_information.get("path", "").lower()

    risk = "MEDIUM"
    score = 50
    reasons = []
    recommendation = "Review this process."

    if "windows\\system32" in path:
        risk = "LOW"
        score = 5
        reasons.append("Running from Windows System32 directory.")
        recommendation = "No action required."

    elif "program files" in path:
        risk = "LOW"
        score = 10
        reasons.append("Running from Program Files.")
        recommendation = "No action required."

    elif "temp" in path:
        risk = "HIGH"
        score = 85
        reasons.append("Running from a temporary directory.")
        recommendation = "Investigate this process."

    elif "downloads" in path:
        risk = "MEDIUM"
        score = 60
        reasons.append("Running from Downloads folder.")
        recommendation = "Verify the executable."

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


def display_risk_report(result):
    """
    Display risk analysis.
    """

    print("=" * 60)
    print("            SafeAI Risk Assessment Report")
    print("=" * 60)

    print(f"Risk           : {result['risk']}")
    print(f"Score          : {result['score']}")

    print("\nReasons:")
    for reason in result["reasons"]:
        print(f" • {reason}")

    print(f"\nRecommendation : {result['recommendation']}")

    print("=" * 60)


def main():
    """
    Test the Risk Assessment Engine.
    """

    sample_process = {
        "name": "Code.exe",
        "path": r"C:\Users\Ankit\AppData\Local\Programs\Microsoft VS Code\Code.exe"
    }

    result = calculate_risk(sample_process)

    display_risk_report(result)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    main()