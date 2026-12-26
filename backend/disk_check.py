"""
===============================================================================
Project     : SafeAI
Module      : Disk Space Check

Description :
Finds out whether the Windows drive is nearly full, and which personal
folders use the most space. SafeAI only reads sizes and never deletes files.

===============================================================================
"""


import os
import stat
import time

import psutil

import windows_tools


GIGABYTE = 1024 ** 3
MAX_SECONDS = 20
PERSONAL_FOLDERS = (
    "Downloads", "Desktop", "Documents", "Pictures", "Videos", "Music",
)

# OneDrive shows files that are online only. They use no space here.
ONLINE_ONLY = 0x1000 | 0x400000
LINK = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


def is_nearly_full(free, total):
    """Tell whether a drive needs attention. Sizes are in bytes."""

    return free < 10 * GIGABYTE or (
        free < 50 * GIGABYTE and free < total * 0.10
    )


def get_folder_size(folder, deadline):
    """
    Add up the files in a folder without following links.

    Returns (bytes, finished). "finished" is False if time ran out.
    """

    total = 0
    waiting = [folder]

    while waiting:

        if time.monotonic() > deadline:
            return total, False

        try:
            with os.scandir(waiting.pop()) as entries:
                for entry in entries:
                    details = entry.stat(follow_symlinks=False)
                    attributes = getattr(details, "st_file_attributes", 0)

                    if entry.is_dir(follow_symlinks=False):
                        if not attributes & LINK:
                            waiting.append(entry.path)
                    elif not attributes & ONLINE_ONLY:
                        total += details.st_size
        except OSError:
            continue

    return total, True


def get_largest_folders():
    """Return personal folders and the temporary folder, largest first."""

    home = os.path.expanduser("~")
    folders = {name: os.path.join(home, name) for name in PERSONAL_FOLDERS}

    if os.environ.get("TEMP"):
        folders["Temporary files"] = os.environ["TEMP"]

    deadline = time.monotonic() + MAX_SECONDS
    sizes = []

    for name, path in folders.items():
        size, finished = get_folder_size(path, deadline)
        sizes.append({"name": name, "size": size, "finished": finished})

    return sorted(sizes, key=lambda item: -item["size"])


def check_disk():
    """
    Check free space on the Windows drive.

    Returns
    -------
    dict
        "status" is "ok", "problem" or "unknown". "free" and "total" are in
        bytes. "items" lists the largest folders if the drive is nearly full.
    """

    result = {
        "check": "disk", "status": "unknown", "items": [],
        "free": 0, "total": 0,
    }

    if not windows_tools.is_windows():
        return result

    try:
        usage = psutil.disk_usage(os.environ.get("SystemDrive", "C:") + "\\")
    except OSError:
        return result

    result.update(status="ok", free=usage.free, total=usage.total)

    if is_nearly_full(usage.free, usage.total):
        result.update(status="problem", items=get_largest_folders())

    return result
