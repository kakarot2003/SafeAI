"""
===============================================================================
Project     : SafeAI
Module      : Process Intelligence Engine
Version     : 0.5.0

Author      : Ankit Raj
Mentor      : CG

Description :
Collects information about running processes and performs an
initial risk assessment.

===============================================================================
"""

import psutil

from risk_engine import calculate_risk


def get_process_information():
    """
    Collect information about running processes.

    Returns
    -------
    list
        List containing process information.
    """

    process_list = []

    for process in psutil.process_iter(["pid", "name", "exe"]):

        try:

            process_information = {
                "pid": process.info["pid"],
                "name": process.info["name"] or "Unknown Process",
                "path": process.info["exe"] or "Unknown"
            }

            risk_result = calculate_risk(process_information)

            process_information["risk"] = risk_result["risk"]
            process_information["score"] = risk_result["score"]
            process_information["recommendation"] = risk_result["recommendation"]

            process_list.append(process_information)

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    return process_list


def display_process_information(processes):
    """
    Display process information.
    """

    print("=" * 90)
    print("                 SafeAI Process Intelligence Engine")
    print("=" * 90)

    print(
        f"{'PID':<8}"
        f"{'Process Name':<30}"
        f"{'Risk':<10}"
        f"{'Score':<8}"
    )

    print("-" * 90)

    for process in processes:

        print(
            f"{process['pid']:<8}"
            f"{process['name']:<30}"
            f"{process['risk']:<10}"
            f"{process['score']:<8}"
        )

    print("-" * 90)
    print(f"Total Processes Scanned : {len(processes)}")


def main():

    processes = get_process_information()

    display_process_information(processes)


if __name__ == "__main__":
    main()