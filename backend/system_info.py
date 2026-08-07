"""
===============================================================================

Project     : SafeAI
Module      : System Information Engine
Version     : 0.5.0

Author      : Ankit Raj
Mentor      : CG

Description :
Collects hardware and operating system information.

Purpose :
Provide reusable system information for the
Risk Engine, AI Engine, API and Desktop UI.

===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

import platform
import psutil

# =============================================================================
# FUNCTIONS
# =============================================================================

def get_system_information():
    """
    Collect system information.

    Returns
    -------
    dict
        A dictionary containing system information.
    """

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    battery = psutil.sensors_battery()

    system_information = {
        "operating_system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),

        "cpu_usage": psutil.cpu_percent(interval=1),

        "ram_total": round(memory.total / (1024 ** 3), 2),
        "ram_available": round(memory.available / (1024 ** 3), 2),
        "ram_usage": memory.percent,

        "disk_usage": disk.percent,

        "battery": battery.percent if battery else "Not Available",
        "charging": battery.power_plugged if battery else "Not Available"
    }

    return system_information


def display_system_information(system_information):
    """
    Display system information.
    """

    print("=" * 60)
    print("          SafeAI System Information Engine")
    print("=" * 60)

    print(f"Operating System : {system_information['operating_system']}")
    print(f"Release          : {system_information['release']}")
    print(f"Version          : {system_information['version']}")
    print(f"Machine          : {system_information['machine']}")
    print(f"Processor        : {system_information['processor']}")

    print()

    print(f"CPU Usage        : {system_information['cpu_usage']} %")

    print()

    print(f"Total RAM        : {system_information['ram_total']} GB")
    print(f"Available RAM    : {system_information['ram_available']} GB")
    print(f"RAM Usage        : {system_information['ram_usage']} %")

    print()

    print(f"Disk Usage       : {system_information['disk_usage']} %")

    print()

    print(f"Battery          : {system_information['battery']}")
    print(f"Charging         : {system_information['charging']}")


def main():
    """
    Main program.
    """

    system_information = get_system_information()

    display_system_information(system_information)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    main()