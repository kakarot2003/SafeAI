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

    for process in psutil.process_iter(["pid", "name", "exe"]):
        try:
            try:
                cpu_usage = process.cpu_percent(interval=None)
            except Exception:
                cpu_usage = 0.0

            try:
                memory_usage = round(process.memory_info().rss / (1024 * 1024), 2)
            except Exception:
                memory_usage = 0.0

            process_information = {
                "pid": process.info["pid"],
                "name": process.info["name"] or "Unknown Process",
                "path": process.info["exe"] or "Unknown",
                "cpu": cpu_usage,
                "memory": memory_usage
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

    print(
        f"{'PID':<8}"
        f"{'Process Name':<30}"
        f"{'CPU%':<10}"
        f"{'RAM(MB)':<10}"
        f"{'Executable Path'}"
    )

    print("-" * 60)

    for process in processes:
        print(
        f"{process['pid']:<8}"
        f"{process['name']:<30}"
        f"{process['cpu']:<10}"
        f"{process['memory']:<10}"
        f"{process['path']}"
    )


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