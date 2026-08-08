"""
===============================================================================
Project : SafeAI
Module  : Main Application

Description:
Main entry point for SafeAI.

===============================================================================
"""

from system_info import get_system_information
from process_scanner import get_process_information
from risk_engine import calculate_risk


def main():

    print("=" * 70)
    print("                 SafeAI Cybersecurity Assistant")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # System Information
    # -------------------------------------------------------------------------

    system_information = get_system_information()

    print("\nSystem Information Loaded.")

    # -------------------------------------------------------------------------
    # Process Information
    # -------------------------------------------------------------------------

    processes = get_process_information()

    print(f"Processes Scanned : {len(processes)}")

    # -------------------------------------------------------------------------
    # Demonstration
    # -------------------------------------------------------------------------

    if processes:

        result = calculate_risk(processes[0])

        print("\nSample Risk Analysis")

        print(result)

    print("\nSafeAI Scan Completed.")


if __name__ == "__main__":
    main()