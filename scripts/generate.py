#!/usr/bin/env python3
"""Generate framed App Store screenshots from raw captures + captions.json.

Usage: python3 generate.py [--device iphone|ipad] [locale ...]
Defaults: iphone, all locales. iPhone canvas 1320x2868, iPad 2064x2752.
Requires: Google Chrome (headless rendering).

CUSTOMIZE PER APP: the STYLES dict (brand palette backgrounds), the GHOSTS
dict (decorative elements behind the device), the DEVICES table (per-shot
device tops, ghost score values), and captions.json (all copy + per-shot
config — see captions.example.json for the shape).

EXPECTED LAYOUT (siblings of this script's directory; rename via the DEVICES
'raw'/'out' keys):
    <parent>/v2-raw/<locale>/<shot>.png        raw iPhone captures
    <parent>/v2-raw-ipad/<locale>/<shot>.png   raw iPad captures
    <script dir>/captions.json                 copy + config
    <script dir>/<locale>/<iphone|ipad>/*.png  framed output
"""
import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CAP = json.load(open(os.path.join(BASE, "captions.json")))
CJK = {"ja", "ko", "zh-Hans", "zh-Hant"}

TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
:root {{ --ink:#211c15; --cream:#f4eee1; --accent:#f5a524; }}
html,body {{ width:{W}px; height:{H}px; overflow:hidden; }}
body {{ font-family:-apple-system,"SF Pro Display","Helvetica Neue","PingFang SC","PingFang TC","Hiragino Sans","Apple SD Gothic Neo",sans-serif;
       -webkit-font-smoothing:antialiased; position:relative; {body_css} }}
.grid-texture {{ position:absolute; inset:0;
  background-image:linear-gradient({grid} 1.5px,transparent 1.5px),linear-gradient(90deg,{grid} 1.5px,transparent 1.5px);
  background-size:110px 110px; background-position:-55px -55px;
  -webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,.9),rgba(0,0,0,.25) 55%,transparent 80%); }}
.copy {{ position:absolute; top:{copytop}px; left:{copyleft}px; right:{copyleft}px; z-index:3; }}
.eyebrow {{ display:flex; align-items:center; gap:22px; font-size:{eyesize}px; font-weight:700;
  letter-spacing:{eyetrack}; text-transform:uppercase; color:{eyecolor}; white-space:nowrap; }}
.eyebrow .dot {{ width:{dotsize}px; height:{dotsize}px; border-radius:50%; background:{dotcolor}; flex:none; }}
h1 {{ margin-top:56px; font-size:{hsize}px; line-height:1.04; font-weight:800; letter-spacing:{htrack}; }}
h1 span {{ display:block; white-space:nowrap; }}
{emcss}
.sub {{ margin-top:56px; font-size:{subsize}px; line-height:1.34; font-weight:500; max-width:{submax}px; color:{subcolor}; }}
.trust {{ margin-top:44px; font-size:{eyesize}px; font-weight:700; letter-spacing:.04em;
  color:{eyecolor}; opacity:.85; white-space:nowrap; }}
.device {{ position:absolute; left:50%; transform:translateX(-50%); top:{devtop}px; width:{devwidth}px; z-index:2; }}
.bezel {{ background:#15120e; border-radius:{bezrad}px; padding:{bezpad}px; box-shadow:{shadow}; }}
.screen-wrap {{ position:relative; border-radius:{scrrad}px; overflow:hidden; }}
.screen-wrap img {{ display:block; width:100%; }}
.island {{ position:absolute; top:26px; left:50%; transform:translateX(-50%);
  width:300px; height:90px; border-radius:46px; background:#000; z-index:4; }}
.ghost-dot {{ position:absolute; z-index:1; width:560px; height:560px; border-radius:50%;
  background:radial-gradient(circle at 38% 32%,#ffc35c,var(--accent) 70%); right:-140px; top:700px; opacity:.92; }}
.ghost-score {{ position:absolute; z-index:1; right:-60px; top:470px;
  font-size:560px; font-weight:800; letter-spacing:-.04em; color:rgba(255,255,255,.22); }}
.ghost-infinity {{ position:absolute; z-index:1; right:-80px; top:560px;
  font-size:620px; font-weight:800; color:rgba(245,165,36,.20); }}
</style></head>
<body>
  <div class="grid-texture"></div>
  <div class="copy">
    <div class="eyebrow"><span class="dot"></span>{eyebrow}</div>
    <h1>{headline}</h1>
    <div class="sub">{sub}</div>
    {trust}
  </div>
  {ghost}
  <div class="device"><div class="bezel"><div class="screen-wrap">
    {island}<img src="{img}">
  </div></div></div>
<script>
  // Shrink the headline until every line fits the copy column.
  const h1 = document.querySelector('h1');
  const max = h1.clientWidth;  // block spans report scrollWidth >= container only when text overflows
  let size = parseFloat(getComputedStyle(h1).fontSize);
  const fits = () => [...h1.querySelectorAll('span')].every(s => s.scrollWidth <= max);
  while (!fits() && size > 60) {{ size -= 4; h1.style.fontSize = size + 'px'; }}
  // Same guard for the eyebrow (long German/Italian strings).
  const eb = document.querySelector('.eyebrow');
  let es = parseFloat(getComputedStyle(eb).fontSize);
  while (eb.scrollWidth > max && es > 24) {{ es -= 2; eb.style.fontSize = es + 'px'; }}
  // Same for the trust line (it is nowrap and localizes long).
  const tr = document.querySelector('.trust');
  if (tr) {{
    let ts = parseFloat(getComputedStyle(tr).fontSize);
    while (tr.scrollWidth > max && ts > 22) {{ ts -= 2; tr.style.fontSize = ts + 'px'; }}
  }}
  // Long-locale subs can wrap an extra line and run under the device. For
  // cropped board shots (bottom bleed by design) push the device down to
  // clear the copy; full-device shots keep their fixed top.
  if ({autopush}) {{
    const dev = document.querySelector('.device');
    const copy = document.querySelector('.copy');
    const minTop = copy.offsetTop + copy.offsetHeight + 60;
    if (dev.offsetTop < minTop) dev.style.top = minTop + 'px';
  }}
</script>
</body></html>"""

STYLES = {
    "cream": dict(
        body_css="background:linear-gradient(180deg,#f6f0e3 0%,#efe7d4 100%); color:var(--ink);",
        grid="rgba(33,28,21,.055)", eyecolor="var(--ink)", dotcolor="var(--accent)",
        subcolor="rgba(33,28,21,.62)",
        shadow="0 90px 180px rgba(33,28,21,.38), 0 30px 60px rgba(33,28,21,.22)"),
    "yellow": dict(
        body_css="background:linear-gradient(175deg,#ffb842 0%,#f5a524 46%,#e08f0a 100%); color:#241a08;",
        grid="rgba(36,26,8,.07)", eyecolor="#241a08", dotcolor="#241a08",
        subcolor="rgba(36,26,8,.72)",
        shadow="0 100px 200px rgba(80,50,0,.45), 0 30px 70px rgba(80,50,0,.3)"),
    "ink": dict(
        body_css="background:radial-gradient(140% 90% at 50% 0%,#2b251c 0%,#1d1813 60%,#161310 100%); color:var(--cream);",
        grid="rgba(244,238,225,.045)", eyecolor="var(--accent)", dotcolor="var(--accent)",
        subcolor="rgba(244,238,225,.6)",
        shadow="0 0 0 2px rgba(244,238,225,.08), 0 90px 180px rgba(0,0,0,.6)"),
}
GHOSTS = {"dot": '<div class="ghost-dot"></div>',
          "score": '<div class="ghost-score">{score}</div>',
          "infinity": '<div class="ghost-infinity">&#8734;</div>',
          "none": ""}

# How the one accented <em> segment of a headline is treated. Pick ONE for the
# whole set; per-locale, <em> must wrap the segment that carries the meaning.
EM_STYLES = {
    "color":  "h1 em { font-style:normal; color:var(--accent); }",
    "marker": ("h1 em { font-style:normal; color:inherit; background:var(--accent);"
               " box-decoration-break:clone; -webkit-box-decoration-break:clone;"
               " padding:.02em .1em; margin:0 -.06em; border-radius:.06em; }"),
    "none":   "h1 em { font-style:normal; }",
}

DEVICES = {
    "iphone": dict(W=1320, H=2868, raw="v2-raw", out="iphone",
                   copytop=150, copyleft=100, copymax=1120, submax=1020,
                   eyesize=42, dotsize=26, subsize=58, score="146",
                   bezrad=152, bezpad=24, scrrad=128,
                   island='<div class="island"></div>',
                   wide=1064, full=860, sizeScale=1.0,
                   tops={}),
    "ipad":   dict(W=2064, H=2752, raw="v2-raw-ipad", out="ipad",
                   copytop=140, copyleft=130, copymax=1800, submax=1700,
                   eyesize=54, dotsize=34, subsize=76, score="671",
                   bezrad=92, bezpad=34, scrrad=56,
                   island='',
                   wide=1560, full=1130, sizeScale=1.45,
                   tops={"01-hero": 990, "02-choice": 1150, "03-daily": 1190,
                         "04-endless": 990, "05-share": 1150, "06-unlock": 1150,
                         "07-fair": 990}),
}

args = sys.argv[1:]
device = "iphone"
if args and args[0] == "--device":
    device = args[1]; args = args[2:]
DEV = DEVICES[device]
RAW = os.path.join(os.path.dirname(BASE), DEV["raw"])
locales = args or list(CAP["locales"])
jobs = []
for loc in locales:
    outdir = os.path.join(BASE, loc, DEV["out"])
    srcdir = os.path.join(BASE, "src", device, loc)
    os.makedirs(outdir, exist_ok=True); os.makedirs(srcdir, exist_ok=True)
    for shot, cfg in CAP["shots"].items():
        c = CAP["locales"][loc][shot]
        st = STYLES[cfg["style"]]
        size = round((CAP["cjkSize"] if loc in CJK else CAP["baseSize"])[shot] * DEV["sizeScale"])
        headline = "".join(f"<span>{line}</span>" for line in c["h"])
        # Optional per-locale trust line (rating, install count, award, press,
        # or an honest product claim). Must be TRUE — see design-principles.md.
        trust = f'<div class="trust">{c["trust"]}</div>' if c.get("trust") else ""
        html = TEMPLATE.format(
            eyebrow=c["eyebrow"], headline=headline, sub=c["sub"], trust=trust,
            emcss=EM_STYLES[cfg.get("accent", "color")],
            img=os.path.join(RAW, loc, cfg["raw"]),
            ghost=GHOSTS[cfg["ghost"]].replace("{score}", DEV["score"]),
            devtop=DEV["tops"].get(shot, cfg["deviceTop"]),
            devwidth=DEV["full"] if cfg.get("full") else DEV["wide"], hsize=size,
            autopush="false" if cfg.get("full") else "true",
            W=DEV["W"], H=DEV["H"], copytop=DEV["copytop"], copyleft=DEV["copyleft"],
            copymax=DEV["copymax"], submax=DEV["submax"], bezrad=DEV["bezrad"],
            eyesize=DEV["eyesize"], dotsize=DEV["dotsize"], subsize=DEV["subsize"],
            bezpad=DEV["bezpad"], scrrad=DEV["scrrad"], island=DEV["island"],
            htrack="-0.025em" if loc not in CJK else "0",
            eyetrack=".32em" if loc not in CJK else ".18em", **st)
        src = os.path.join(srcdir, f"{shot}.html")
        open(src, "w").write(html)
        jobs.append((src, os.path.join(outdir, f"{shot}.png")))

for src, out in jobs:
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size={DEV['W']},{DEV['H']}",
                    "--virtual-time-budget=3000", f"--screenshot={out}", f"file://{src}"],
                   capture_output=True, timeout=120)
    print(os.path.relpath(out, BASE), flush=True)
print(f"rendered {len(jobs)} frames")
