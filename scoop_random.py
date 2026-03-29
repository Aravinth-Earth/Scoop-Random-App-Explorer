#!/usr/bin/env python3
"""
Scoop Random Explorer - Discover new apps from your scoop buckets

Usage:
    python scoop_random.py [bucket_name | --all]

Flow:
    1. Pick a random app from selected bucket(s)
    2. Open its homepage via `scoop home <app>`
    3. Decide: install (y/i), skip (n/next), or quit (q)
    4. Repeat until done or pool is exhausted
"""

import subprocess
import json
import random
import sys
import re
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
EXPLORED_FILE = SCRIPT_DIR / "explored_apps.json"


def ts() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg: str) -> None:
    print(f"[{ts()}] {msg}")


def run_scoop(args: list[str]) -> str:
    """Run a scoop command and return stdout."""
    result = subprocess.run(
        ["scoop.cmd"] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=True,
    )
    return result.stdout


def get_buckets() -> list[str]:
    """Get list of added buckets from scoop."""
    output = run_scoop(["bucket", "list"])
    buckets = []
    for line in output.splitlines():
        line = re.sub(r"\x1b\[[0-9;]*m", "", line).strip()
        if (
            not line
            or line.startswith("Name")
            or line.startswith("---")
            or line.startswith("Source")
        ):
            continue
        parts = line.split()
        if parts:
            buckets.append(parts[0])
    return buckets


def get_installed_apps() -> set[str]:
    """Get set of installed app names."""
    output = run_scoop(["list"])
    installed = set()
    for line in output.splitlines():
        line = re.sub(r"\x1b\[[0-9;]*m", "", line).strip()
        if (
            not line
            or line.startswith("Name")
            or line.startswith("---")
            or line.startswith("Installed")
        ):
            continue
        parts = line.split()
        if parts:
            installed.add(parts[0])
    return installed


def get_all_available_apps() -> dict[str, str]:
    """Get all available apps from scoop search. Returns dict mapping app_name -> bucket_name."""
    output = run_scoop(["search"])
    apps = {}
    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith("Results") or line.startswith("-"):
            continue
        parts = line.split()
        if len(parts) >= 3:
            apps[parts[0]] = parts[2]
    return apps


def load_explored() -> dict[str, list[str]]:
    """Load explored apps from file."""
    if EXPLORED_FILE.exists():
        with open(EXPLORED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_explored(data: dict[str, list[str]]) -> None:
    """Save explored apps to file."""
    with open(EXPLORED_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def mark_explored(app: str, bucket: str, explored: dict[str, list[str]]) -> None:
    """Mark an app as explored."""
    if bucket not in explored:
        explored[bucket] = []
    if app not in explored[bucket]:
        explored[bucket].append(app)
        save_explored(explored)


def get_candidates(
    target_buckets: list[str],
    installed: set[str],
    explored: dict[str, list[str]],
    all_apps: dict[str, str],
) -> list[tuple[str, str]]:
    """Get list of (app_name, bucket) tuples that are undiscovered."""
    candidates = []
    for app_name, bucket in all_apps.items():
        if bucket not in target_buckets:
            continue
        if app_name in installed:
            continue
        if app_name in explored.get(bucket, []):
            continue
        candidates.append((app_name, bucket))
    return candidates


def main():
    buckets = get_buckets()
    if not buckets:
        log("ERROR: No scoop buckets found!")
        sys.exit(1)

    installed = get_installed_apps()
    all_apps = get_all_available_apps()
    explored = load_explored()

    print()
    print("=" * 50)
    print("  Scoop Random Explorer")
    print("=" * 50)
    print()
    log(f"Buckets: {', '.join(buckets)}")
    log(f"Installed: {len(installed)}")

    total_explored = sum(len(v) for v in explored.values())
    log(f"Explored: {total_explored}")
    print()

    # Bucket selection
    target_buckets = None

    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == "--all":
            target_buckets = buckets[:]
        elif arg in buckets:
            target_buckets = [arg]
        else:
            log(f"ERROR: Unknown bucket '{arg}'")
            log(f"Available: {', '.join(buckets)}")
            sys.exit(1)
    else:
        print("Select bucket:")
        for i, b in enumerate(buckets, 1):
            print(f"  {i}. {b}")
        print(f"  0. all")
        print()

        try:
            choice = input("Choice (Enter=1): ").strip()
            if choice == "0" or choice.lower() == "all":
                target_buckets = buckets[:]
            elif choice == "":
                target_buckets = [buckets[0]]
            else:
                idx = int(choice) - 1
                target_buckets = [buckets[idx]]
        except (ValueError, IndexError):
            log("Invalid selection, using first bucket")
            target_buckets = [buckets[0]]

    log(f"Using: {', '.join(target_buckets)}")

    # Main loop
    while True:
        candidates = get_candidates(target_buckets, installed, explored, all_apps)

        # Stats
        bucket_apps = sum(1 for a, b in all_apps.items() if b in target_buckets)
        bucket_installed = sum(
            1 for a in installed if all_apps.get(a, "") in target_buckets
        )
        bucket_explored = sum(len(explored.get(b, [])) for b in target_buckets)
        remaining = len(candidates)

        print()
        print(
            f"  [Avail: {bucket_apps} | Installed: {bucket_installed} | Explored: {bucket_explored} | Remaining: {remaining}]"
        )
        print()

        if not candidates:
            log("No more apps to explore!")
            log("All apps in selected bucket(s) are installed or explored.")
            break

        app, bucket = random.choice(candidates)

        print("-" * 50)
        log(f"App: {app} ({bucket})")
        print("-" * 50)
        print()

        run_scoop(["home", app])

        response = input("Install? [y/i] / Skip [n/next] / Quit [q]: ").strip().lower()

        if response in ("y", "i", ""):
            log(f"Installing {app}...")
            run_scoop(["install", app])
            mark_explored(app, bucket, explored)
        elif response in ("n", "next"):
            mark_explored(app, bucket, explored)
            log(f"Skipped. {app} won't appear again.")
        elif response == "q":
            log("Goodbye!")
            break
        else:
            log("Unknown input, skipping...")
            mark_explored(app, bucket, explored)


if __name__ == "__main__":
    main()
