# Writing and localizing captions

## Anatomy of one shot's copy

```
● DAILY CHALLENGE                    ← eyebrow: 1–3 words, small caps, accent dot
Minesweeper                          ← headline line 1   (explicit line breaks,
with no edges                        ← headline line 2    stored as an array)
The farther out you sweep, the more  ← sub: one sentence, wraps freely,
every tile is worth.                    carries the explanation
```

- Headline = the claim. Sub = the proof/detail. Eyebrow = the category.
- Accent color on ONE headline segment max (`<em>` in the data), e.g. the
  final line of a 3-line stack: "One board. / Everyone. / *Every day.*"
- Voice: calm, direct, short, no exclamation marks, no em dashes, no hype
  adjectives. Read each headline aloud; if it sounds like an ad, cut it.
- Numbers shown in ghost elements (oversized translucent score, ∞ glyph) must
  match what the device capture actually displays.

## The narrative arc that worked (adapt per app)

| # | Role | BG | SAPPER example |
|---|---|---|---|
| 1 | Hook: the twist, mid-action | cream | "Minesweeper with no edges" |
| 2 | The core decision | yellow | "Push your luck, or cash out" |
| 3 | The retention ritual | ink | "One board. Everyone. Every day." |
| 4 | The second mode | cream | "Or sweep forever" |
| 5 | Social/share | ink | "Every run draws a map" |
| 6 | Monetization, honestly | yellow | "Buy it, or earn it" |
| 7 | Trust closer | cream | "No ads. No subscriptions." |

Backgrounds rotate through the brand palette with no adjacent repeats.

## Localization = transcreation, not translation

- **Brand name stays Latin** in every locale.
- **Mode/feature names must match the app's own String Catalog glossary**
  (SAPPER: Endless = es *Infinito*, fr *Sans fin*, de *Endlos*, it *Senza
  fine*, pt-BR *Infinito*, ja エンドレス, ko 엔드리스, zh-Hans 无限, zh-Hant 無限).
  Open `Localizable.xcstrings` and reuse, never invent.
- Formality must match the app: SAPPER uses French *tu*, German *du*.
- **Decide line breaks per locale explicitly.** "Or sweep / forever" works in
  English; German needs "Oder räum / endlos weiter". Store headlines as arrays
  of lines, one decision per locale per shot.
- Idioms transcreate: en "Looks good on you" → pt-BR "Ficou bom em você";
  en "Every run draws a map" → ja "進んだ跡が、地図になる。"
- CJK: shorter headlines, smaller base size (the glyphs are dense), reduced
  eyebrow tracking (.18em vs .32em). Periods 。 count as characters — budget
  for them.
- Punctuation per script: Chinese comma 「，」, Japanese 「、」「。」 — don't
  paste Latin punctuation into CJK lines.
- Languages that will stress the layout: German + Italian (longest words),
  French (longest subs). Spot-check those plus one CJK on EVERY shot type
  after rendering.

## Data shape (captions.json)

```json
{
  "shots": {
    "01-hero": { "raw": "01-board.png", "style": "cream", "ghost": "dot",
                  "deviceTop": 935 },
    "02-choice": { "raw": "02-cashout.png", "style": "yellow",
                   "ghost": "score", "deviceTop": 1000, "full": true }
  },
  "baseSize": { "01-hero": 168, "02-choice": 148 },
  "cjkSize":  { "01-hero": 120, "02-choice": 116 },
  "locales": {
    "de": {
      "01-hero": { "eyebrow": "Tägliches Rätsel",
                   "h": ["Minesweeper", "ohne Ränder"],
                   "sub": "Je weiter du kommst, desto mehr ist jede Kachel wert." }
    }
  }
}
```

One file is the single source of truth for all copy; the compositor reads it.
Store-only ASC locales (no app translation) reuse the English entries.
