"""
===============================================================================
Project     : SafeAI
Module      : Process Intelligence Engine
Version     : 0.4.0

Author      : Ankit Raj
Mentor      : CG

Description :
Collects information about running processes.

Purpose :
Provide reusable process information for the
Risk Engine, AI Engine, API and Desktop UI.

===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

import psutil


# =============================================================================
# FUNCTIONS
# =============================================================================

def get_process_information():
    """
    Collect process information.

    Returns
    -------
    list
        A list of dictionaries containing process information.
    """

    process_list = []

    for process in psutil.process_iter(["pid", "name"]):

        try:

            process_information = {
                "pid": process.info["pid"],
                "name": process.info["name"]
            }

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

    print("=" * 60)
    print("          SafeAI Process Intelligence Engine")
    print("=" * 60)

    print(f"{'PID':<10}{'Process Name'}")

    print("-" * 60)

    for process in processes:

        print(f"{process['pid']:<10}{process['name']}")


def main():
    """
    Main program.
    """

    processes = get_process_information()

    display_process_information(processes)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    main()