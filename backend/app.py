"""
===============================================================================
Project     : SafeAI
Module      : Main Application

Description :
Main entry point for SafeAI. Checks the computer, explains what it found and
offers to fix it. Nothing is changed until the user agrees.

===============================================================================
"""


import argparse
import sys

import antivirus_check
import app_check
import change_log
import disk_check
import encryption_check
import firewall_check
import program_check
import remote_access_check
import startup_check
import update_check
import windows_tools
from messages import get_text


MAX_PROGRAMS_SHOWN = 10
MAX_UPDATES_SHOWN = 5
MAX_FOLDERS_SHOWN = 3
MAX_APPS_SHOWN = 15
BROWSERS = ("chrome", "edge", "firefox")


def clean(text):
    """Remove hidden characters that a program could use to fake output."""

    return "".join(letter if letter.isprintable() else "?" for letter in text)


def ask_yes(question):
    """Ask a yes/no question. Anything except yes means no."""

    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def ask_number(question, limit):
    """Ask for a number from 1 to limit. Returns None if skipped."""

    answer = input(f"{question} ").strip()

    if answer.isdecimal() and 1 <= int(answer) <= limit:
        return int(answer)

    return None


def attempt(action, *arguments):
    """Run a change and tell the user whether it worked."""

    try:
        action(*arguments)
    except windows_tools.NotApprovedError:
        print(get_text("change.not_approved"))
    except (OSError, ValueError, KeyError, windows_tools.WindowsToolError):
        print(get_text("change.failed"))
    else:
        print(get_text("change.done"))


def show_heading(result):
    """Show a check's title, result and lesson."""

    name = result["check"]

    print("\n" + "=" * 70)
    print(get_text(f"{name}.title"))
    print("=" * 70)
    print(get_text(f"{name}.{result['status']}"))

    if result["status"] in ("problem", "review"):
        print("\n" + get_text("lesson", text=get_text(f"{name}.lesson")))


def show_firewall(result, can_fix):
    """Show the firewall result and offer to turn it on."""

    show_heading(result)

    for item in result["items"]:
        is_profile = result["status"] == "problem"
        print("  - " + (get_text(f"firewall.{item}") if is_profile else clean(item)))

    if can_fix and result["status"] == "problem":
        if ask_yes("\n" + get_text("firewall.ask")):
            attempt(firewall_check.turn_on_firewall, result["items"])


def offer_settings(question, page):
    """Offer to open the Windows page where the user can fix something."""

    if ask_yes("\n" + get_text(question)):
        windows_tools.open_settings(page)


def show_antivirus(result, can_fix):
    """Show the virus protection result and offer to open its settings."""

    show_heading(result)

    for item in result["items"]:
        is_known = result["status"] == "problem"
        print("  - " + (get_text(f"antivirus.{item}") if is_known
                        else clean(item)))

    if can_fix and result["status"] == "problem":
        offer_settings("antivirus.ask", "windowsdefender")


def show_updates(result, can_fix):
    """Show missing updates and offer to open Windows Update."""

    show_heading(result)

    if result["restart"]:
        print("  - " + get_text("updates.restart"))

    for item in result["items"][:MAX_UPDATES_SHOWN]:
        print("  - " + clean(item))

    hidden = len(result["items"]) - MAX_UPDATES_SHOWN

    if hidden > 0:
        print("  - " + get_text("updates.more", count=hidden))

    if can_fix and result["status"] == "problem":
        offer_settings("updates.ask", "windowsupdate")


def show_remote_access(result, can_fix):
    """Show remote access and offer to turn it off."""

    show_heading(result)

    if result["remote_desktop"]:
        print("  - " + get_text("remote.desktop"))

    for item in result["items"]:
        print("  - " + get_text("remote.app", name=item))

    if not can_fix:
        return

    if result["remote_desktop"] and ask_yes("\n" + get_text("remote.ask")):
        attempt(remote_access_check.turn_off_remote_desktop)

    if result["items"]:
        offer_settings("remote.ask_apps", "appsfeatures")


def format_size(size):
    """Convert bytes into gigabytes for display."""

    return f"{size / disk_check.GIGABYTE:.1f} GB"


def show_disk(result, can_fix):
    """Show free space and offer to open the storage settings."""

    show_heading(result)

    if result["total"]:
        print("  - " + get_text(
            "disk.free", free=format_size(result["free"]),
            total=format_size(result["total"])))

    for item in result["items"][:MAX_FOLDERS_SHOWN]:
        key = "disk.folder" if item["finished"] else "disk.folder_partial"
        print("  - " + get_text(
            key, name=item["name"], size=format_size(item["size"])))

    if can_fix and result["status"] == "problem":
        offer_settings("disk.ask", "storagesense")


def show_apps(result, can_fix):
    """Show apps worth a look and offer to open the list of apps."""

    show_heading(result)

    for item in result["items"][:MAX_APPS_SHOWN]:
        publisher = clean(item["publisher"]) or get_text("apps.no_publisher")
        installed = item["installed"] or get_text("apps.no_date")
        print(f"  - {clean(item['name'])} ({publisher}, {installed})")

    hidden = len(result["items"]) - MAX_APPS_SHOWN

    if hidden > 0:
        print("  - " + get_text("apps.more", count=hidden))

    if can_fix and result["items"]:
        offer_settings("apps.ask", "appsfeatures")


def show_encryption(result, can_fix):
    """Show drive encryption and explain how to turn it on safely."""

    show_heading(result)

    if result["status"] == "ok":
        print(get_text("encryption.key"))

    if can_fix and result["status"] in ("problem", "review"):
        print("\n" + get_text("encryption.steps"))
        offer_settings("encryption.ask", "deviceencryption")


def show_popups():
    """Ask about fake virus pop-ups and explain how to stop them."""

    print("\n" + "=" * 70)
    print(get_text("popups.title"))
    print("=" * 70)

    if not ask_yes(get_text("popups.ask")):
        return

    print("\n" + get_text("popups.advice"))
    print("\n" + get_text("lesson", text=get_text("popups.lesson")) + "\n")

    for number, browser in enumerate(BROWSERS, 1):
        print(f"  {number}. " + get_text(f"popups.{browser}"))

    number = ask_number("\n" + get_text("popups.browser"), len(BROWSERS))
    browser = BROWSERS[number - 1] if number else "other"
    print("\n" + get_text(f"popups.{browser}_steps"))


def show_startup(result, can_fix):
    """Show startup programs and offer to turn some off."""

    show_heading(result)
    items = list(result["items"])

    while items:

        print()
        for number, item in enumerate(items, 1):
            print(f"  {number}. {clean(item['name'])}")
            print(f"     {clean(item['command'])}")

        if not can_fix:
            return

        number = ask_number("\n" + get_text("startup.ask"), len(items))

        if number is None:
            return

        attempt(startup_check.turn_off_startup, items.pop(number - 1))


def show_programs(result, can_fix):
    """Show programs worth a look and offer a Defender scan."""

    show_heading(result)
    items = result["items"][:MAX_PROGRAMS_SHOWN]

    for number, item in enumerate(items, 1):

        print(f"\n  {number}. {clean(item['name'])} "
              f"({item['risk']}, {item['score']}/100)")
        print(f"     {clean(item['path'])}")

        for reason in item["reasons"]:
            text = get_text(f"reason.{reason}", signer=clean(item["signer"]))
            print(f"     - {text}")

        if item["connections"]:
            print("     - " + get_text("programs.connected"))

    hidden = len(result["items"]) - len(items)

    if hidden:
        print("\n" + get_text("programs.more", count=hidden))

    if result.get("not_checked"):
        print("\n" + get_text(
            "programs.not_checked", count=result["not_checked"]))

    while can_fix and items:

        number = ask_number("\n" + get_text("programs.ask"), len(items))

        if number is None:
            return

        scan_program(items[number - 1])


def scan_program(item):
    """Scan one program with Defender and explain the answer."""

    print(get_text("scan.started"))

    try:
        answer = program_check.scan_with_defender(item["path"])
    except windows_tools.NotApprovedError:
        print(get_text("change.not_approved"))
        return
    except windows_tools.WindowsToolError:
        answer = "attention"

    print(get_text(f"scan.{answer}"))

    if answer != "clean" and ask_yes(get_text("scan.open")):
        windows_tools.open_settings("windowsdefender")


def undo_changes():
    """Let the user undo changes that SafeAI made."""

    actions = {
        "firewall": firewall_check.undo_firewall,
        "startup": startup_check.undo_startup,
        "remote": remote_access_check.undo_remote_desktop,
    }

    while True:

        changes = change_log.load_changes()

        if not changes:
            print(get_text("undo.none"))
            return

        print("\n" + get_text("undo.title"))
        for number, change in enumerate(changes, 1):
            text = get_text(f"undo.{change['kind']}", name=clean(change["name"]))
            print(f"  {number}. {change['time']}  {text}")

        number = ask_number("\n" + get_text("undo.ask"), len(changes))

        if number is None:
            return

        change = changes[number - 1]
        attempt(actions[change["kind"]], change)


def main():
    """Run SafeAI."""

    parser = argparse.ArgumentParser(description=get_text("app.description"))
    parser.add_argument(
        "--scan-only", action="store_true", help=get_text("app.scan_only"))
    parser.add_argument(
        "--undo", action="store_true", help=get_text("app.undo"))
    options = parser.parse_args()

    if not windows_tools.is_windows():
        print(get_text("app.windows_only"))
        return

    if options.undo:
        undo_changes()
        return

    # Do not stop if the screen cannot show a letter in a program's name.
    sys.stdout.reconfigure(errors="replace")

    can_fix = not options.scan_only

    print(get_text("app.welcome"))

    show_antivirus(antivirus_check.check_antivirus(), can_fix)
    show_firewall(firewall_check.check_firewall(), can_fix)
    show_remote_access(remote_access_check.check_remote_access(), can_fix)
    show_startup(startup_check.check_startup(), can_fix)

    print("\n" + get_text("programs.wait"))
    show_programs(program_check.check_programs(), can_fix)

    show_apps(app_check.check_apps(), can_fix)
    show_disk(disk_check.check_disk(), can_fix)
    show_encryption(encryption_check.check_encryption(), can_fix)

    if can_fix:
        show_popups()

    print("\n" + get_text("updates.wait"))
    show_updates(update_check.check_updates(), can_fix)

    print("\n" + get_text("app.finished"))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
