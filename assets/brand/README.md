# Astro brand assets

Astro is a local-first macOS dictation and computer-use app: audio and screen
data never leave the device, it understands code-switched Hindi/Gujarati/
English, and it can drive the Mac on the user's behalf. The mark below is
built to say "closed system" before anything else — that's the one claim
the product actually needs to make.

## What was wrong with the old icon

`src-tauri/icons/icon.png` (and everything derived from it: `logo.png`, the
`Square*Logo.png` Windows tiles, `icon.icns`) is a hand-illustrated cartoon
astronaut mascot — red baseball cap, blue hoodie, gold chain, camera pouch.
Specific problems, not just taste:

- **No vector source exists anywhere in the repo.** The only source-of-truth
  is a 512px PNG. `scripts/prepare-logo.py` exists purely to claw transparency
  back out of flattened art via a border-connected flood fill — that script's
  entire 160 lines are a workaround for not having a mask or vector master.
- **It doesn't mean anything.** It's wordplay on "Astro" (the name), not a
  claim about the product. Nothing in it says on-device, private, dictation,
  or computer-use.
- **It fails at small sizes.** The gold chain links, cap-bill curve, and
  visor highlight are all finer than a few pixels; at 16-32px (Dock, Finder
  list view, menu bar) they alias into noise rather than disappearing cleanly.
- **It cannot go monochrome.** The design is only legible through its four
  flat colors. There's no sensible menu-bar/template version of it — you'd
  have to draw a different mark, not just recolor this one.
- **It reads as a toy.** Astro asks for microphone access, full accessibility
  control, and to type and click on the user's behalf. A clip-art mascot
  undercuts the trust that ask requires.

## The three concepts (`concepts/`)

1. **`concept-1-closed-ring.svg` — Sealed Loop (recommended, see below).**
   A ring with one gap, plugged by a single dot. Nothing in the ring is open;
   the one point of contact is sealed shut. This is a direct visual claim
   about the architecture, not a picture of a microphone or a lock icon.

2. **`concept-2-caret-cursor.svg` — Caret into Cursor.**
   A text-insertion caret (what dictation produces) resolves into a pointer
   arrow (what computer-use produces), drawn as one continuous mark instead
   of two icons side by side. This is the most literal to Astro's actual two
   capabilities. That said, it did not survive the 16px test — see below.

3. **`concept-3-orbit.svg` — Contained Orbit.**
   A satellite loops a dashed path that never leaves the frame, around a
   fixed central point. Plays on "Astro" as orbit/astronomy without drawing
   a rocket, and reinforces "stays local" the same way concept 1 does, but
   through motion/containment rather than a sealed boundary.

All three were rendered at 512px and actually re-rasterised to 16px with
`rsvg-convert` (not eyeballed from the SVG) — see `preview/*-16.png`. At 16px:
concept 1 holds up as a clean ring with a legible notch; concept 3's dashes
start to fuse into noise; concept 2's cursor silhouette collapses into an
ambiguous flag/pin shape, losing the exact "caret + cursor" reading it's
built on.

## Recommendation: Concept 1, Sealed Loop

**Ship concept 1.** The single strongest reason: it's the only one of the
three where the *shape itself* is the privacy claim, not an illustration of
a feature. The brief is explicit that "privacy-by-architecture is the
product's whole identity" — concept 1 draws that identity directly (a
closed boundary, sealed once), where concepts 2 and 3 draw specific features
(the two capabilities, the astro/orbit pun). It also won the 16px test
outright, which matters more than it sounds: this mark's job is to be
recognized in a 16px Dock tile and an 18px menu bar far more often than seen
large.

## App icon (`icon/`)

- `astro-icon-master.svg` — the actual 1024×1024 master. Full-bleed square,
  background `#12142B` edge to edge. **Do not pre-mask this file.** Following
  this repo's existing convention (the current `icon.png` is also an
  unmasked square), macOS applies its own continuous-corner mask and shadow
  to unmasked third-party icons at draw time; baking a squircle in ourselves
  would double-mask.
- `astro-icon-squircle-preview.svg` — the same art clipped to an approximate
  squircle (rounded rect, `rx=230` on a 1024 canvas, ≈22.5%), for looking at
  before shipping. This is a presentation aid, not an input to `iconutil`.
  It is **not** pixel-identical to Apple's true continuous-corner
  superellipse — if that fidelity matters later, regenerate through Xcode's
  Icon Composer from the flat glyph instead of this approximation.
- `astro-glyph.svg` — the ring+dot alone, ink-on-transparent, for anywhere
  the mark is needed outside the app-icon context (docs, a favicon, an
  in-app mark on a light surface).
- Safe area: the glyph's outer edge sits at a radius of 300 units from
  center on the 1024 canvas (center ± 300, i.e. the glyph occupies the
  middle ~59% of the canvas). That is comfortably inside any corner mask
  macOS will apply.

### Generating the `.icns`

```bash
bash assets/brand/scripts/render-icons.sh
```

Requires `rsvg-convert` (`brew install librsvg`) and `iconutil` (macOS,
built in). It writes a 10-file `.iconset` (16/32/128/256/512, each with a
`@2x`) and the assembled `.icns` into `assets/brand/build/`, which is
git-ignored — rebuild it, don't commit it. The script does **not** touch
`src-tauri/icons/`; wiring the new mark into the live app (which changes
what's on the user's Dock right now) is a separate, deliberate step for
whoever picks this up next, not a side effect of running a render script.

Tested: ran the script end-to-end, confirmed `iconutil` produced a valid
96.7KB `.icns` (type `ic12`) from the 10-size iconset, and re-rendered the
master at 1024/128/16px to inspect by eye at each size — included as
`preview/icon-*.png`.

## Menu-bar / notch variant (`menubar/`)

`astro-menubar-template.svg` is a **separate design**, not a scaled-down app
icon — a detailed mark turns to mush at 16-18px, so this is deliberately
reduced to one flat black shape: the ring built as a single `evenodd` path
(outer circle minus inner circle, no stroked line) plus the seal dot.

- Single color, `#000000`, full opacity where drawn, fully transparent
  elsewhere. No background.
- This is a macOS **template image**. Ship it as `astro-menubarTemplate.png`
  / `astro-menubarTemplate@2x.png` (the `Template` suffix is what makes
  AppKit auto-tint it for light/dark menu bars and for selected/pressed
  state) — or, if wiring through Tauri's tray-icon API, pass it as a
  template icon explicitly rather than a regular colored tray icon.
- Rendered and actually inspected at 16px, 18px, and 36px (2x) — see
  `preview/menubar-*.png`. All three hold up as a clean, legible ring; the
  plug/seal detail is subtle at 16px by design (it's meant to read instantly
  as a simple mark at a glance in the menu bar, not be studied).

## Colors

| Role | Hex | Use |
|---|---|---|
| Ink | `#12142B` | App-icon background; glyph fill on light surfaces |
| Paper | `#F7F8FC` | Ring, on the ink background |
| Signal (accent) | `#F2B84B` | The seal dot only — one warm point against two cool/neutral tones. Use sparingly; it is a signal, not a palette. |

Menu-bar/template assets ignore this table entirely: they are pure
`#000000` + alpha, per Apple's template-image requirement, and must never
carry color.

## Typeface

None of the delivered marks use text or a wordmark — the brief calls for
"no text in the icon," and that's followed here. The existing product name
set in `src/lib/constants/brand.ts` (`APP_NAME = "Astro"`) and whatever the
UI already uses for the wordmark (`AstroLogo.tsx` currently renders it as
live text in the UI's own font, not an embedded typeface) are unaffected by
this delivery — no new font was introduced, open-licensed or otherwise.

## Clear space and what not to do

- Keep clear space around the mark equal to at least the seal dot's diameter
  on every side. Don't crowd it against a window edge or other chrome.
- Don't recolor the ring or dot per-surface (e.g. "make it red for errors").
  If a state needs a color, show it elsewhere (a badge, a separate
  indicator) — the mark itself stays Ink/Paper/Signal.
- Don't add the ring-and-dot glyph on top of the full-color app icon
  background a second time (e.g. as a watermark) — one instance of the mark
  per surface.
- Don't stretch the ring into an ellipse to fit a non-square space. Scale
  the whole glyph uniformly, or pick a different layout (the glyph alone,
  via `astro-glyph.svg`) instead of distorting it.
- Don't use the color app icon as a menu-bar icon, or the monochrome
  template as the app icon — they're drawn differently on purpose (see
  above) and swapping them breaks legibility in both directions.
- Don't put a drop shadow, bevel, or gradient on the mark. It's flat by
  design; a shadow is macOS's job for the app icon, and the menu bar
  doesn't support one at all.
