# Concept design — what makes a screenshot convert

Phase 0 material: decide the *concept* before any capture, caption or CSS.
The pipeline in this skill renders whatever you feed it.

**These are one studio's heuristics, not rules.** Use them to generate and
pressure-test ideas; skip any that don't fit the app. The user's direction and
the app's own visual identity override everything here. The one non-negotiable
is honesty: never invent ratings, counts, awards or press.

Source: "The 7 Principles Behind App Store Screenshots That Print $$$",
Scrnsht Studio (Pierre-Olivier, [@scrnshtstudio](https://x.com/scrnshtstudio)),
Aug 2026 — plus a teardown of the seven reference sets they shipped with it.
Reference images live in `references/examples/`; open them, don't just read
the prose. Each one is three consecutive App Store panels from a real listing.

---

## 1. Screen 1 is the value prop — and it comes from research, not design

The first screenshot answers "why should I install this?" in one glance. It is
the only panel most users see: the App Store shows 1–2 panels above the fold in
search results, so panel 1 carries the conversion.

Do not start in the design file. Start with: who is the user, what pain are
they in, how is this app different from the three alternatives they are also
looking at right now. The value prop is a research output.

`examples/01-value-prop-fortelling.jpg` — panel 1 is "Beat **writer's** block",
nothing else. No device mock at all: a marker-highlighted headline over a
collage of the app's character cards. The product only appears in panel 2.

**Applied to this pipeline:** shot 01's caption is written first and everything
else — palette, arc, which app state to capture — follows from it. If you can't
state the value prop in one line before capture, the capture is premature.

## 2. Sell the outcome, not the feature

Nobody wants an AI calorie tracker; they want to lose weight. Nobody wants a
meditation app; they want to feel calmer. Ask "what is the user hoping to
achieve?" and make that the through-line of every panel — messaging, visuals
and story all reinforcing the same outcome.

`examples/02-outcome-cheatday.jpg` — a calorie-tracking app that never says
"calorie tracking". Panel 1: "Eat what you love **anywhere**" over a photo of
hands holding a burger, app UI chips (645 cal · Low Fiber) floated on top of
the photo. The feature is nutrition lookup; the outcome is eating out without
guilt.

**Applied to this pipeline:** the headline names the outcome; the sub is
allowed to name the feature. Never the other way round.

## 3. One screenshot = one message

Every panel has exactly one primary message; everything else exists to support
it. Secondary information is fine as long as one idea clearly dominates. If
the user remembers one thing per panel, the panel worked.

`examples/03-one-message-elevenreader.jpg` — panel 1 "Listen to anything"
(cutout of a person in headphones + floating playback controls), panel 2
"Thousands of voices you'll love" (voice chips with avatars), panel 3
"100K+ audiobooks & ebooks" (a wall of real book covers). Three messages,
three panels, zero overlap.

**Applied to this pipeline:** the arc table in `captions.md` assigns one role
per shot. If two shots argue the same point, cut one — 5 strong panels beat 7
padded ones.

## 4. Make the idea obvious — people look before they read

Find the visual hook *before* writing the headline. If a concept only works
once the copy is read, there is usually a stronger visual idea still
undiscovered.

**The hide-the-copy test:** blank every headline, eyebrow and sub. Can you
still roughly tell what the app does? If not, the visual is doing no work.
Copy should sharpen an already-clear idea, not carry it.

`examples/04-visual-hook-walkblock.jpg` — an app that blocks apps until you
walk. Panel 1 draws a figure walking a path with a step counter at 6,487 and
"Target to unlock: 8,000"; panel 3 shows Instagram/TikTok/X rows with lock
badges. The mechanic reads with the headlines covered.

**Applied to this pipeline:** run this test on the *raw captures* before
framing. A capture that needs a caption to be legible is the wrong capture —
change the app state, zoom the crop, or add a ghost/overlay element.

## 5. Humanize the experience

Eyes go to people. When someone is comparing four apps, a face, a hand or a
real-life situation grabs attention faster than another UI mock, and it lets
the viewer picture themselves using the app rather than inspecting it.
Human-centered concepts consistently outperformed UI-only ones in Scrnsht's
projects.

`examples/05-human-cosmostune.jpg` — panel 1 is a full-bleed portrait of a
woman with earphones, eyes closed; the UI is nowhere in that panel. Note also
the headline continuing across panels ("Rewire your" / "mind") — a deliberate
reward for swiping.

`examples/02-outcome-cheatday.jpg` uses hands instead of a face — cheaper to
source, same effect.

**Applied to this pipeline:** the human layer is a compositor asset (a cutout
PNG behind or beside the device), not something the simulator can capture.
Budget for it in Phase 0 — licensed stock, a real user photo, or an
illustration. Games are the honest exception: the board *is* the product, and
the human element usually enters as an avatar or hand in the ghost layer.

## 6. Build trust — every panel, small signals

The unspoken question is always "can I trust this?". Trust is assembled from
small signals: star rating, review count, download count, awards, press
mentions, research backing, recognizable logos. They are usually treated as an
afterthought and they change how the whole listing is perceived.

Do not fake them or inflate claims. If you have none yet, honesty and clarity
are themselves trust signals.

`examples/06-trust-parrot.jpg` is the master class — six distinct signals
across three panels: "Join 300K+" with laurels, a Y Combinator badge, a
"Backed by USC research" seal, a cited expert quote with photo and date, a
"Also studied at Yale & Harvard" logo row, and a comparison table putting
"other app" (fake AI chat, boring exercises) against "with parrot" (real
speakers, backed by science).

Observed signal vocabulary across all seven sets:

| Signal | Seen in | Form |
|---|---|---|
| Star rating + count | ElevenReader, WalkBlock, Keepbox | "4.9 · 9K ratings" in a small pill or laurel |
| Laurel wreath | Fortelling, CosmosTune, Parrot, WalkBlock | wreath glyphs bracketing a number |
| User count | Cheat Day, Parrot, CosmosTune, Keepbox | "125K+ users worldwide", "+1k Happy Parents" |
| Apple editorial | Fortelling ("Apps we love"), ElevenReader ("App of the Day") | Apple logo + award text |
| Press mention | Cheat Day | "Featured on LIFEHACKER" + wordmark |
| Testimonial | WalkBlock, CosmosTune, Cheat Day, ElevenReader | ★★★★★ + one quoted line + first name |
| Institutional / research | Parrot | seal, cited paper, university logos |
| Recognizable brand logos | WalkBlock, CosmosTune, Cheat Day | app icons or restaurant logos in a row |

**Applied to this pipeline:** treat the trust line as first-class caption data
(`trust` in `captions.json`), localized like everything else, and reserve a
band for it in the template — not as a decoration you bolt on at the end.
For a game with no ratings yet, the honest closer is a claim about the product
("No ads. No subscriptions.").

## 7. Keep copy simple — short copy buys big type

Founders overload headlines. The best copy is the shortest: simpler words scan
faster, are easier to remember, and — the real payoff — **shorter copy lets the
headline be much bigger**. On the App Store, size is attention. A bold
oversized headline beats a paragraph squeezed into two lines.

Use the words users would use. Don't be clever or technical.

`examples/07-simple-copy-keepbox.jpg` — "#1 Kids Art Gallery App" /
"Scan their **drawings**" / "Keep them **forever**". Two to four words per
panel, type set enormous, one marker-highlighted word each, and a one-line
trust footer under every panel.

**Applied to this pipeline:** the auto-fit pass in `generate.py` shrinks
headlines that don't fit. **Auto-fit firing is a copy smell, not a layout
success** — if a locale renders below its base size, shorten the line instead
of accepting the shrink. Check the rendered sizes, not just that nothing
overflowed.

---

## Composition patterns worth stealing

Observed across the seven reference sets. Most are cheap additions to the
existing template.

**Accent on exactly one segment.** Every single set marks one word per
headline — accent color (WalkBlock "unlock"), italic/script face (Fortelling
"writer's"), or a marker-highlight block behind the word (Keepbox "drawings",
Cheat Day "anywhere"). One per panel, never two.

**Trust band as a fixed slot.** Cheat Day, Keepbox, WalkBlock and ElevenReader
all reserve the bottom ~10% of every panel for a rating, count or quote. It
reads as a system, not an afterthought.

**Floating UI chips.** Extract a real element from the app's UI (a stat pill, a
nutrition chip, a playback control) and float it over a photo or illustration.
Sells the feature without showing a whole screen — Cheat Day and ElevenReader
both do this in panel 1.

**Not every panel needs a device.** Of 21 panels across the seven sets, roughly
a third have no phone frame: collages, full-bleed photos, cover grids, cutouts.
Panel 1 especially is often frameless — the device mock costs ~60% of the
canvas and buys little when the message is emotional.

**Device treatments that vary.** Full mock, cropped bleed off the bottom edge,
zoomed-in UI detail with no bezel at all (Fortelling panel 3, Cheat Day panel
3). Vary the treatment across the set so the strip doesn't read as seven copies
of one layout.

**Headline position varies.** Top when the copy leads, bottom when the visual
leads (Cheat Day panel 3, CosmosTune panel 1, Fortelling panel 2). Alternating
gives the strip rhythm.

**Cross-panel continuation.** CosmosTune splits one headline across panels 1–2.
Cheap to do, rewards the swipe. Only safe when the panel order is guaranteed —
and it is, on the App Store.

**Comparison table.** "Other app" (greyed, struck) vs "with us" (accented,
checkmarked). Parrot panel 3. Strong for a crowded category; risky if the
comparison is unfair or nameable — keep the competitor generic.

## Concept review — before capture, and again before upload

1. Cover all copy. Is the app's purpose still roughly readable? (#4)
2. Read panel 1 alone. Does it state an outcome a stranger would want? (#1, #2)
3. Name each panel's single message in one sentence. Any duplicates or
   panels needing two sentences? (#3)
4. Is there a human, or a reason there isn't? (#5)
5. Are there trust signals, and is every one true? None is fine if nothing true exists yet. (#6)
6. Longest headline in the set — can it lose a word? Did auto-fit shrink any
   locale below base size? (#7)
7. If you use accents, is each one on the meaning-carrying word? Does the strip vary
   layout, device treatment and headline position?
