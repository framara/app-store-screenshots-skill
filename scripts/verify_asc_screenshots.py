#!/usr/bin/env python3
"""Verify App Store Connect screenshots after an upload — MANDATORY step.

The `asc screenshots upload` fan-out ABORTS all remaining locales on the
first asset delivery failure while still exiting 0, and `--resume` only
finishes the failed locale. This script is how you find what actually landed.

Usage: python3 verify_asc_screenshots.py <VERSION_ID> <N_SHOTS> [DISPLAY_TYPE ...]
Example: python3 verify_asc_screenshots.py <APP_STORE_VERSION_UUID> 7 APP_IPHONE_67 APP_IPAD_PRO_3GEN_129

Requires the `asc` CLI (rorkai/App-Store-Connect-CLI), authenticated.
"""
import json, subprocess, sys

VERSION_ID = sys.argv[1]
N_SHOTS = int(sys.argv[2])
DISPLAY_TYPES = sys.argv[3:] or ["APP_IPHONE_67", "APP_IPAD_PRO_3GEN_129"]

def run(*a):
    return subprocess.run(a, capture_output=True, text=True, timeout=120).stdout

locs = {x["attributes"]["locale"]: x["id"]
        for x in json.loads(run("asc", "localizations", "list",
                                "--version", VERSION_ID, "--output", "json"))["data"]}
bad = []
for loc, lid in sorted(locs.items()):
    try:
        d = json.loads(run("asc", "screenshots", "list",
                           "--version-localization", lid, "--output", "json"))
    except Exception:
        bad.append((loc, "unreadable")); continue
    summary = {}
    for s in d.get("sets", []):
        dt = s["set"]["attributes"]["screenshotDisplayType"]
        shots = s.get("screenshots") or []
        names = [x["attributes"]["fileName"] for x in shots]
        states = {x["attributes"].get("assetDeliveryState", {}).get("state")
                  for x in shots}
        summary[dt] = (len(shots), names[0] if names else "-",
                       names == sorted(names), states)
    for dt in DISPLAY_TYPES:
        n, first, ordered, states = summary.get(dt, (0, "-", False, set()))
        if not (n == N_SHOTS and ordered and states == {"COMPLETE"}):
            bad.append((loc, dt, f"count={n} first={first} ordered={ordered} states={states}"))

print(f"locales checked: {len(locs)}")
if bad:
    print("PROBLEMS — re-upload these (stage just the gap locales, --replace):")
    for b in bad: print("  ", b)
    sys.exit(1)
print(f"ALL OK: {N_SHOTS} shots, sorted, COMPLETE, on {', '.join(DISPLAY_TYPES)}")
