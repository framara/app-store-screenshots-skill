# Capturing real localized screenshots per locale

## Principle: build state once, re-shoot per locale

App state (runs, scores, banked results) persists across relaunches — but only
if the app gets a chance to save. So:

1. **Build each capture state ONCE** (play the game, bank the score, open the
   right sheets) in **English** — any automation that reads accessibility
   labels (solvers, content checks) must run in English because labels
   localize.
2. **Per locale**: background the app → terminate → relaunch with locale args
   → navigate to the same screens with locale-independent (frame-based)
   taps → screenshot.

```bash
# background FIRST or the in-progress state is lost on terminate:
axe button home --udid $UDID     # iPhone
axe button lock --udid $UDID     # iPad — 'home' is a SILENT NO-OP on iPads!
sleep 2
xcrun simctl terminate $UDID $BUNDLE_ID
xcrun simctl launch $UDID $BUNDLE_ID -AppleLanguages "(de)" -AppleLocale de_DE
```

Locale args pairs used: en/en_US es/es_ES fr/fr_FR de/de_DE it/it_IT
pt-BR/pt_BR ja/ja_JP ko/ko_KR zh-Hans/zh_CN zh-Hant/zh_TW.

## iPhone vs iPad locale differences

- iPhone status bar shows only the time → app-level `-AppleLanguages` is
  enough; the system language never appears.
- **iPad status bar shows the DATE in the SYSTEM language** ("Wed Jun 10" /
  "Miércoles 10 de junio"). Per locale you must also switch the system:
  ```bash
  xcrun simctl spawn $UDID defaults write .GlobalPreferences AppleLanguages -array de
  xcrun simctl spawn $UDID defaults write .GlobalPreferences AppleLocale -string de_DE
  xcrun simctl shutdown $UDID && xcrun simctl boot $UDID   # ~20 s
  # status_bar override does NOT survive reboot — re-apply it now
  ```
- `simctl launch` on an already-running app does NOT relaunch it (returns the
  existing pid, old language) — always terminate first.

## Status bar (set once per boot)

```bash
xcrun simctl status_bar $UDID override --time 9:41 \
  --batteryState discharging --batteryLevel 100 --wifiBars 3 --cellularBars 4
# batteryState 'charged' draws a green charging bolt — don't use it
```

Backgrounding via opening another app (e.g. Safari) leaves a "◀ Safari"
breadcrumb in the status bar of subsequent captures — use the home/lock
button instead.

## The per-locale loop skeleton (full version: `scripts/loop_locales_skeleton.py`)

```python
for locale in LOCALES:
    background_and_terminate()           # home btn (iPhone) / lock btn (iPad)
    switch_system_language(locale)       # iPad only, includes reboot
    launch(locale); sleep(5)
    frames = describe_ui_button_frames() # axe describe-ui, retry on bad JSON
    assert on_home(frames)               # see state discriminators below
    shot(f"{locale}/00-home.png")
    tap_center(resume_card(frames))      # FRAME-TARGETED, never fixed x/y
    retry_until(in_game)                 # first tap is often eaten
    shot(f"{locale}/01-board.png")
    ...
    print(f"ok {locale}")                # or '!! locale: reason' and continue
```

Run loops in the background, stream `ok/!!` lines, then fix and re-run ONLY
the failed locales.

## State discriminators & navigation rules (hard-won)

- `axe describe-ui` returns ALL layers at once (home + game + sheets). To tell
  home from in-game, use geometry: e.g. the home card's y < 900 on home but
  > 1000 (pushed off-screen) in game. Find an equivalent invariant per app.
- Identify buttons by FRAME SIZE, not label (labels localize): home rows were
  404 pt wide on both devices; sheet buttons ~150–260×52 (iPhone) vs ~258×54
  (iPad) — measure with a probe first, then codify with tolerant bounds
  (a 55-px lower bound silently excluded 54-px iPad buttons).
- The first tap after a cold launch or screen transition is frequently eaten:
  loop tap → wait → re-verify → retry (max 4–5).
- Long-press: `axe touch -x X -y Y --down`, `sleep 1.5`, `axe touch ... --up`
  as SEPARATE commands. The single-command `--delay` form sometimes registers
  as a tap (which, on a minesweeper mine, ends your run).
- After `axe swipe`, content decelerates for a while — wait, then read a
  reference element's position twice and require it to be identical before
  computing any new tap coordinates.
- Sheets/popovers: dismiss by dragging the grabber down
  (`axe swipe` from ~y of the grabber to near the bottom edge).
- If element-level a11y is missing on a custom-drawn view (Canvas), the app
  needs a debug a11y overlay — and verify it exposes the FULL visible grid;
  a clamped/budgeted overlay that silently truncates rows corrupts any logic
  that reasons about neighbors (we shipped this bug: the overlay capped at 600 elements and vanished on iPad's ~830-tile viewport).

## Verification is part of capture

After each loop, open 3–5 captures from different locales and LOOK at them
(decode to ~250 px wide). Every silent failure mode we hit — wrong screen
captured, Settings opened instead of a sheet, stale language — was caught by
eyes, not by exit codes.
