# The frame compositor (HTML/CSS → headless Chrome)

Reference implementation: `scripts/generate.py` in this repo
(~200 lines, no dependencies beyond Chrome). Copy it into the app's repo and
edit the `DEVICES` table + `STYLES` + ghosts.

## Architecture

```
captions.json   per-shot config + per-locale copy        (edit freely)
generate.py     template + DEVICES table + render loop   (stable)
<loc>/<device>/NN-shot.png                               (output, exact store px)
```

`python3 generate.py [--device iphone|ipad] [locale ...]` regenerates any
subset in seconds — copy/design changes never require recapturing.

## Template structure (one HTML page per frame)

- `body` = canvas at exact store size, brand background (solid/gradient per
  shot "style"), optional faint grid texture echoing the app, masked to fade.
- `.copy` block: eyebrow (dot + small caps), `h1` with one `<span>` per
  headline line (`display:block; white-space:nowrap`), `.sub`.
- `.device`: absolutely positioned mock — dark bezel div, rounded screen-wrap
  with `overflow:hidden`, the raw capture as `<img width:100%>`, plus a drawn
  Dynamic Island div on iPhone (sim captures don't include it).
- Ghost elements behind the device (z-index 1): oversized accent circle,
  translucent score (must match the captured score!), ∞ glyph, etc.
- Background styles get per-style shadow colors (warm shadow on yellow, rim
  light on ink) — one `STYLES` dict.

## The two JS passes (run inside the page before screenshot)

**Auto-fit** — shrink headline until every line fits:
```js
const h1 = document.querySelector('h1');
const max = h1.clientWidth;        // MEASURE — never hardcode!
let size = parseFloat(getComputedStyle(h1).fontSize);
const fits = () => [...h1.querySelectorAll('span')].every(s => s.scrollWidth <= max);
while (!fits() && size > 60) { size -= 4; h1.style.fontSize = size + 'px'; }
```
⚠️ Block-level spans report `scrollWidth >= container width` even when the
text fits. Comparing against a hardcoded constant that is 4 px smaller than
the real container made every headline shrink to the floor — measure
`clientWidth` at runtime.

**Auto-push** — long-locale subs wrap an extra line and slide under the
device; push the device down below the copy, but ONLY for cropped shots
(full-device shots have fixed tops so they can't slip off-canvas):
```js
if (AUTOPUSH) {
  const dev = document.querySelector('.device');
  const copy = document.querySelector('.copy');
  const minTop = copy.offsetTop + copy.offsetHeight + 60;
  if (dev.offsetTop < minTop) dev.style.top = minTop + 'px';
}
```

## Rendering

```bash
chrome --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=$W,$H \
  --virtual-time-budget=3000 --screenshot=$OUT file://$HTML
```
`--virtual-time-budget` guarantees the JS passes run before capture.

Fonts: `-apple-system, "SF Pro Display", ..., "PingFang SC", "PingFang TC",
"Hiragino Sans", "Apple SD Gothic Neo"` — headless Chrome on macOS resolves
the native stacks, so Latin and CJK both render Apple-grade with zero font
files.

## Review checklist after a full render

1. `sips -g pixelWidth -g pixelHeight` on every PNG — exact store size.
2. Eyeball EN, the longest Latin locale (de or it), and one CJK locale on
   EVERY shot type (cropped, full-device, 3-line headline).
3. Ghost numbers match the capture's visible numbers per device.
4. Nothing overlaps: sub vs device, eyebrow width, island vs content.
