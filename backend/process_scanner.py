"""
===============================================================================
Project     : SafeAI
Module      : Process Intelligence Engine

Description :
Collects facts about running programs and rates each one.

===============================================================================
"""


import ntpath
import time

import psutil

from risk_engine import calculate_risk


CPU_SAMPLE_SECONDS = 0.5


def get_connection_counts():
    """Return {pid: number of open connections to other computers}."""

    counts = {}

    try:
        connections = psutil.net_connections(kind="inet")
    except psutil.Error:
        return counts

    for connection in connections:

        if connection.status != psutil.CONN_ESTABLISHED or not connection.raddr:
            continue

        address = connection.raddr.ip

        if address == "::1" or address.startswith(("127.", "::ffff:127.")):
            continue

        counts[connection.pid] = counts.get(connection.pid, 0) + 1

    return counts


def get_path(executable):
    """Return a program's path, or "Unknown" if there is no real file."""

    # Parts of Windows such as "Registry" report a name instead of a path.
    if not executable or not (
        ntpath.isabs(executable) or executable.startswith("/")
    ):
        return "Unknown"

    return executable


def get_process_information():
    """
    Collect information about running processes.

    Returns
    -------
    list
        One dictionary per process.
    """

    processes = list(psutil.process_iter(["pid", "name", "exe"]))

    # psutil measures CPU usage between two calls, so the first only starts it.
    for process in processes:
        try:
            process.cpu_percent()
        except psutil.Error:
            continue

    time.sleep(CPU_SAMPLE_SECONDS)

    connections = get_connection_counts()
    processors = psutil.cpu_count() or 1
    process_list = []

    for process in processes:

        try:
            process_information = {
                "pid": process.info["pid"],
                "name": process.info["name"] or "Unknown Process",
                "path": get_path(process.info["exe"]),
                "cpu_usage": round(process.cpu_percent() / processors, 1),
                "ram_usage": round(process.memory_percent(), 1),
                "connections": connections.get(process.info["pid"], 0),
            }
        except psutil.Error:
            continue

        process_information.update(calculate_risk(process_information))
        process_list.append(process_information)

    return process_list


def display_process_information(processes):
    """Display process information, riskiest first."""

    print(
        f"{'PID':<8}{'Process Name':<32}{'CPU %':<8}{'RAM %':<8}"
        f"{'Risk':<10}{'Score':<8}"
    )
    print("-" * 74)

    for process in sorted(processes, key=lambda item: -item["score"]):

        print(
            f"{process['pid']:<8}{process['name'][:30]:<32}"
            f"{process['cpu_usage']:<8}{process['ram_usage']:<8}"
            f"{process['risk']:<10}{process['score']:<8}"
        )

    print("-" * 74)
    print(f"Total Processes Scanned : {len(processes)}")


if __name__ == "__main__":
    display_process_information(get_process_information())
