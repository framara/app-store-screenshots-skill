# Sizes, simulators, and ASC display types

## Capture simulators (native screenshot = exact store size, never resize)

| Store class | Simulator | Native screenshot | Logical pt | ASC display type |
|---|---|---|---|---|
| iPhone 6.9" | iPhone 17 Pro Max | **1320 × 2868** | 440 × 956 @3x | `APP_IPHONE_67` *and* `APP_IPHONE_69` both accept it |
| iPad 13" | iPad Pro 13" (M4/M5) | **2064 × 2752** | 1032 × 1376 @2x | `APP_IPAD_PRO_3GEN_129` (also `APP_IPAD_PRO_129`) |

These two classes are all ASC requires for a universal app today — the 6.9"
set covers smaller iPhones, the 13" set covers smaller iPads.

⚠️ **Upload to whichever display type the listing ALREADY has sets under**
(check `asc screenshots list --version-localization <id>`). 1320×2868 is valid
under both `IPHONE_67` and `IPHONE_69` — uploading to the one the listing does
not use creates a *second* parallel set instead of replacing. Example: SAPPER's live sets were `APP_IPHONE_67` + `APP_IPAD_PRO_3GEN_129`.

Full dimension matrix: `asc screenshots sizes --all --output json`.

## Frame canvas = the same store sizes

The compositor renders HTML at exactly 1320×2868 (iPhone) / 2064×2752 (iPad):

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1320,2868 \
  --virtual-time-budget=3000 --screenshot=out.png file://frame.html
```

Validate every output:
```bash
sips -g pixelWidth -g pixelHeight *.png   # all must match exactly
```

## Device mock values that looked right (shipped values, copy as starting point)

| | iPhone canvas (1320×2868) | iPad canvas (2064×2752) |
|---|---|---|
| Device width, cropped board shot | 1064 px | 1560 px |
| Device width, full-device sheet shot | 860 px | 1130 px |
| Bezel: radius / padding / screen radius | 152 / 24 / 128 px | 92 / 34 / 56 px |
| Dynamic Island (drawn over capture) | 300×90 px, top 26, r 46 | none |
| Device top, board shots | 935 px | 990 px |
| Device top, 3-line-headline shot | 1150 px | 1190 px |
| Device top, full-device shots | 1000–1010 px | 1150 px |

Cropped shots bleed off the canvas bottom by design; full-device shots must
fully fit (that's why auto-push never applies to them).

## Type scale (values that shipped (SAPPER))

| Element | iPhone | iPad |
|---|---|---|
| Eyebrow | 42 px, tracking .32em (CJK .18em), 26 px dot | 54 px, 34 px dot |
| Headline base (per shot) | 138–168 px | ×1.45 of iPhone value |
| Headline CJK base (ja/ko/zh) | 112–120 px | ×1.45 |
| Sub-caption | 58 px / 1.34 | 76 px |
| Copy margins | top 150, sides 100 | top 140, sides 130 |

Headlines always get a JS auto-fit pass on top of these (see compositor ref).
