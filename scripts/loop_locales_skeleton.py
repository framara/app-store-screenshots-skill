#!/usr/bin/env python3
"""Per-locale App Store capture loop — skeleton with the battle-tested helpers.

Adapt the NAVIGATE section per app/state. The helpers encode every gotcha we
hit shipping this for real: frame-targeted taps, layered-tree state
assertions, eaten-tap retries, split long-presses, swipe settle checks,
backgrounding before terminate, and iPad system-language reboots.

Requires: AXe (bundled with brew mobilebuildmcp at
/opt/homebrew/Cellar/mobilebuildmcp/<ver>/libexec/bundled/axe, or `brew install
cameroncooke/axe/axe`).
"""
import json, subprocess, sys, time

AXE = "axe"                       # or the bundled path inside mobilebuildmcp
UDID = "SIMULATOR-UDID-HERE"
APP = "com.example.app"
RAW = "./raw"                     # output: RAW/<locale>/NN-name.png
IS_IPAD = False                   # flips backgrounding + system-language logic
REGION = {"en": "en_US", "es": "es_ES", "fr": "fr_FR", "de": "de_DE",
          "it": "it_IT", "pt-BR": "pt_BR", "ja": "ja_JP", "ko": "ko_KR",
          "zh-Hans": "zh_CN", "zh-Hant": "zh_TW"}

def run(*a): return subprocess.run(a, capture_output=True, text=True, timeout=180)
def axe(*a): return run(AXE, *a, "--udid", UDID)
def shot(path): run("xcrun", "simctl", "io", UDID, "screenshot", path)
def tap(x, y): axe("tap", "-x", str(round(x, 1)), "-y", str(round(y, 1)))

def long_press(x, y, secs=1.5):
    """Guaranteed-duration hold: separate down/up events. The single-command
    --delay form sometimes registers as a tap."""
    axe("touch", "-x", str(round(x, 1)), "-y", str(round(y, 1)), "--down")
    time.sleep(secs)
    axe("touch", "-x", str(round(x, 1)), "-y", str(round(y, 1)), "--up")
    time.sleep(0.8)

def button_frames(tries=4):
    """All Button frames from the a11y tree. describe-ui returns invalid JSON
    mid-animation sometimes — retry, never treat a parse failure as 'empty'."""
    for _ in range(tries):
        out = run(AXE, "describe-ui", "--udid", UDID).stdout
        try:
            d = json.loads(out); break
        except Exception:
            time.sleep(1.2)
    else:
        return []
    res = []
    def walk(n):
        if n.get("type") == "Button" and n.get("frame"):
            f = n["frame"]
            res.append((f["x"], f["y"], f["width"], f["height"],
                        str(n.get("AXLabel") or "")))
        for c in n.get("children", []): walk(c)
    for r in (d if isinstance(d, list) else [d]): walk(r)
    return res

def center(b): return (b[0] + b[2] / 2, b[1] + b[3] / 2)

# --- State discriminators -----------------------------------------------
# The a11y tree contains ALL layers at once (home + game + sheets). Assert
# which screen is frontmost via GEOMETRY (labels localize!). Example: the
# home menu's wide card sits on-screen at home and gets pushed far off-screen
# in-game. Measure your app's equivalent with a probe run, then codify.

def home_card(fr):
    cards = [b for b in fr if b[2] > 350 and b[3] > 80]
    return min(cards, key=lambda b: b[1]) if cards else None

def on_home(fr):
    c = home_card(fr); return c is not None and c[1] < 900     # tune per app

def in_game(fr):
    c = home_card(fr); return c is not None and c[1] > 1000    # tune per app

def settled(timeout=8):
    """After a swipe, content decelerates — wait until two consecutive reads
    of a reference element's x agree before computing tap targets."""
    last = None
    for _ in range(int(timeout / 0.6)):
        fr = button_frames()
        if fr:
            cur = round(fr[0][0], 1)
            if last is not None and cur == last: return True
            last = cur
        time.sleep(0.6)
    return False

# --- Per-locale lifecycle -------------------------------------------------

def background_app():
    # State persists across relaunch ONLY if the app backgrounds first.
    # iPad sims have no home button: 'button home' is a SILENT NO-OP there.
    axe("button", "lock" if IS_IPAD else "home")
    time.sleep(2)

def switch_system_language(loc):
    # iPad status bar shows a date in the SYSTEM language — reboot per locale.
    run("xcrun", "simctl", "spawn", UDID, "defaults", "write",
        ".GlobalPreferences", "AppleLanguages", "-array", loc)
    run("xcrun", "simctl", "spawn", UDID, "defaults", "write",
        ".GlobalPreferences", "AppleLocale", "-string", REGION[loc])
    run("xcrun", "simctl", "shutdown", UDID); time.sleep(3)
    run("xcrun", "simctl", "boot", UDID); time.sleep(14)
    # the status-bar override does not survive reboot — re-apply it
    run("xcrun", "simctl", "status_bar", UDID, "override", "--time", "9:41",
        "--batteryState", "discharging", "--batteryLevel", "100", "--wifiBars", "3")

def relaunch(loc):
    background_app()
    run("xcrun", "simctl", "terminate", UDID, APP); time.sleep(1)
    if IS_IPAD:
        switch_system_language(loc)
    run("xcrun", "simctl", "launch", UDID, APP,
        "-AppleLanguages", f"({loc})", "-AppleLocale", REGION[loc])
    time.sleep(6 if IS_IPAD else 5)

# --- Main loop -------------------------------------------------------------

for L in (sys.argv[1:] or list(REGION)):
    print(f"=== {L} ===", flush=True)
    run("mkdir", "-p", f"{RAW}/{L}")
    relaunch(L)

    fr = button_frames()
    if not on_home(fr):
        print(f"  !! {L}: not on home after launch"); continue
    shot(f"{RAW}/{L}/00-home.png")

    # NAVIGATE: enter the next state. First taps after launch/transitions are
    # often eaten — always tap-verify-retry, never fire-and-forget.
    ok = False
    for _ in range(5):
        tap(*center(home_card(fr))); time.sleep(2.4)
        fr = button_frames()
        if in_game(fr): ok = True; break
    if not ok:
        print(f"  !! {L}: never entered game"); continue
    time.sleep(1.0)
    shot(f"{RAW}/{L}/01-board.png")

    # ... more states: open sheets by frame-targeting their buttons (match by
    # SIZE ranges measured in a probe run; labels are localized), screenshot,
    # dismiss, leaving the state intact for the next locale.

    print(f"  ok {L}", flush=True)
print("done")
