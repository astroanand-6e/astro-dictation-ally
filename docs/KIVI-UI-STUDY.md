# Kivi UI study — what to take, what to leave

Scope: Sarvam AI's Kivi.app (`/Applications/Kivi.app`, v2026.10.27.1521, native
Swift/SwiftUI/AppKit) studied **in place, read-only, no build, no launch**.
Everything below is sourced from files inside `Kivi.app/Contents/` — each
claim names the file it came from. No asset, font file, sound file, or motion
file from Kivi was copied into this repo; none is committed here.

---

## 1. What Kivi actually is, structurally

- Native app: `Contents/MacOS/Kivi` (96.6 MB) + `Contents/Frameworks/KiviKit.framework`
  + `Sparkle.framework` (`Contents/Frameworks/`). **Sparkle = a self-updater**
  — Kivi ships its own auto-update channel outside the Mac App Store.
- `Contents/Resources/renderer.html` is **not a UI webview**, contrary to the
  dispatch's assumption. It is a sandboxed Mermaid-diagram renderer
  (`<script src="mermaid.min.js">`, CSP `connect-src 'none'`, 34 lines, a
  single `#diagram` div). It renders flowchart/diagram output (likely for an
  "explain this" or agent-output feature) as an SVG inside a transparent
  `WKWebView`, nothing more. Flagging the correction rather than
  over-interpreting it as described in the brief.
- The real UI is compiled SwiftUI — read via `strings` on the binary (symbol
  and view-model names survive stripping in Swift metadata) and via
  `assetutil` on `Assets.car` (19.2 MB, 243 image/vector assets, 1 named
  color, built with "Xcode 26.3", target `macosx 14.0`).

## 2. Visual design system (from `Assets.car` + `theme`/binary strings)

- **Fonts bundled**: Matter (Light/Regular/Medium/SemiBold/Bold + Mono),
  SeasonMix (5 weights), Space Grotesk (incl. variable), Plus Jakarta Sans,
  Petrona (+ Italic), Kalice-Regular. **Licensing, verified by what's
  bundled, not assumed**: `OFL-petrona.txt` and `OFL-plusjakartasans.txt` are
  present (SIL Open Font License — open). **No license file ships for
  Matter, SeasonMix, Space Grotesk, or Kalice** — treat all four as
  commercial/proprietary unless proven otherwise; none should be copied.
  Kalice specifically is used for display/marketing type — the onboarding
  motion file (§4) tags two of its biggest text reveals `"Kalice Regular
  56"`.
- **Only one named Color asset** in `Assets.car`
  (`folio-overlay-cream`, RGB 0.957/0.937/0.867 — a warm cream, used on a
  "folio" share-card background per the `folio-art-*`/`folio-wordmark-cream`
  asset names). The rest of Kivi's palette is not in the asset catalog —
  it's defined as SwiftUI `Color` literals in compiled code, so it isn't
  recoverable without decompiling further than this study goes. **Do not
  infer Kivi's palette from this one swatch.**
- **Iconography is sparse and purposeful**, not a large generic icon set:
  `MenuBarLogo`, `KiviWordmark-dots`/`-letters`, `Brand-instagram/linkedin/
  whatsapp/x` (share-card social icons), five `Fx-*` micro-glyphs
  (heart/note/petal/question/sparkle/zz — reaction/mood glyphs), and
  `google-sign-in`.

## 3. The mascot + "world" system — the actual differentiator

This is the single biggest finding and it's not a color or spacing choice —
it's a retention/identity mechanic built into the asset catalog itself:

- **A kiwi-bird mascot** with 11 named poses: `Sticker-kiwi-{chai, confused,
  headphones, heart, laptop, phone, reading, singer, sleepy, welcome,
  wink, writing}`. These read as a sticker/emoji set a user picks or earns
  (WhatsNew.json, §5, confirms: *"Pick a sticker and a world for your corner
  of Kivi"*).
- **Six "world" environments**, each with 7 asset variants (front/plate ×
  day/night, plus 2-3 "mark" variants `a`/`b`/`edit`): `desert`, `kite`,
  `lotus`, `meadow` (which gets an extra `mark-c`), `night`, `sea`. This is a
  personalization surface — the user's home screen/profile background
  changes by time-of-day (day/night pairs) and by chosen theme (the six
  names), not just light/dark mode.
- **Shareable stats cards**: `StatsArt-{night,paper}-{all-time, time-saved,
  top-app, words-today}` — eight pre-built card backgrounds for exporting
  personal usage stats (words dictated, time saved, most-used app) as
  shareable images, in two visual styles. Combined with the `Brand-*` social
  icons, this is a built-for-sharing growth loop: your dictation stats
  become a social post.
- Net effect: Kivi's "home" screen is not a settings page, it's a
  **personalized, decorated space** (mascot + world + stats), designed to be
  looked at daily and occasionally screenshotted/shared.

## 4. Onboarding choreography (`onboarding-motion.json`)

Not a Lottie file (the dispatch's assumption) — it's a bespoke
keyframe-timeline export (`"version": "2026-09-20-v3"`, `[seconds, value,
easing]` tuples, Figma node IDs as track IDs like `1617:99`), paired 1:1 with
the named character-pose assets in `Assets.car`. Three scenes, named
in-file:

1. **"Welcome / 12 FPS / peek → curious → hug"** — a character animates
   through poses `curious-05`→`curious-06`→`little-hug-08/09/12/13` while two
   lines of Kalice-set copy kinetically reveal ("...turn into text,"
   / "...everywhere.") and a "begin" CTA fades in last. Mascot emotion leads,
   copy follows, CTA is the final beat — not the first thing shown.
2. **"Mic connected → Accessibility"** — a single permission card literally
   *morphs* into the next one (`"One shared card / expands into
   Accessibility"`), a connecting-cable illustration draws across 6 frames
   (`Cable / drawing 1 of 6` → `6 of 6`) linking mic → accessibility
   visually, and once granted the state is explicitly modeled as
   `"Permission granted / status, not a button"` — i.e. the granted state
   is deliberately non-interactive, not a disabled/greyed button.
3. **"Hey Kivi / three live examples"** — introduces a wake-word feature
   (confirmed independently in binary strings: `"Hey Kivi and voice edit"`,
   `HeyKiviOpeningDictationPresentation`) via three worked examples rather
   than a text explainer.

Astro's own `AccessibilityOnboarding.tsx` already independently arrived at
the same "granted = status, not a button" pattern (a `PermissionStatus` enum
with a non-interactive `granted` render) — this is confirmation the existing
design is right, not a gap to fix. See §9 for the one place it still used
ad-hoc color instead of its own semantic token.

## 5. Product surface, from `WhatsNew.json`

Kivi's own words for its latest release (2026.10.26): *"A new shareable
homepage, and cleaner app pages throughout"*, *"Pick a sticker and a world
for your corner of Kivi"*, *"The help icon everywhere to guide you through
using Kivi"*, and — notably — *"Kivi never restarts while you're talking"*
listed as a headline bug fix, i.e. reliability during an active recording is
marketed as a feature, not assumed table-stakes.

## 6. Feature surface beyond dictation (binary strings, `strings -a`)

Symbol names confirm Kivi is broader than a dictation box:

- **History is a first-class, searchable surface with its own Q&A mode**:
  `HistoryAskViewModel`, `HistoryAskResultsList`, `HistoryAnswerSheet`,
  `HistoryAnswerRenderer`/`-Skeleton`/`-InlineText`, `HistoryFinderField`,
  `HistorySearchPlan`, `HistoryDayGroup`/`-List`/`-Separator`,
  `HistoryTakeInspector`/`-FilterPopover`. This reads as "ask a question
  over your own dictation history" (semantic search + an LLM answer over
  past transcripts), not just a scrollback list.
- **Voice editing of the last dictation**: `"Editing last dictation"`,
  `"Bring words from another dictation app"`, `EmbeddedTranscriptAppearance`,
  `EmbeddedTranscriptBox` — a transcript stays live and editable inline
  after dictation finishes, and there's an explicit import path from a
  competing dictation app's data (`DataImportViewModel`).
- **Clipboard history as a parallel store**: `ClipboardHistoryStore` —
  separate from dictation history.
- **Per-app hotkey/flow awareness**: `FlowSettings`, `FnHotkeyPolicy`,
  `GlobalPasteHotKey`, `HotkeyTalkStrip`, `KiviPasteReadback` — consistent
  with the per-app icon bundle (Claude, Xcode, Mail, Safari, Slack, Notion,
  Zoom, Linear, Warp, Zed, Ghostty, WhatsApp, Telegram, etc.) the dispatch
  flagged: Kivi's hotkey/paste behavior and its History's "top app" stat
  (`StatsArt-*-top-app`) are both keyed off which app you were dictating
  into.
- **The recording indicator is a compact strip with explicit named
  sub-states**, not a generic spinner: `KRecordBusy`, `KRecordGhostSmall`,
  `KRecordIcon`/`-IconView`, `KRecordKeysText`, `KRecordKindDot`,
  `KRecordPrimarySmall`, `KRecordQuietClose`, `KRecordSmallButton` — i.e. a
  "ghost"/quiet variant exists for low-attention states, distinct from the
  primary active-recording look. This matches Astro's own
  `RecordingOverlay.tsx` pill→panel philosophy (already built) rather than
  suggesting something new to copy.

## 7. Telemetry — confirmed, and the competitive wedge

`Contents/Resources/` contains `PostHog_PostHog.bundle` and
`PostHog_PHPLCrashReporter.bundle` — PostHog is a product-analytics SDK
(event tracking) and PHPLCrashReporter is its companion crash-reporting
library. Binary strings independently confirm an `AnalyticsViewModel` class.
**Kivi sends usage analytics and crash reports off-device.** Astro sends
none — no analytics SDK, no crash reporter, nothing in `src-tauri/Cargo.toml`
or `package.json` resembling one, and this card's boundaries explicitly
forbid adding any. This is a real, statable difference: Astro's dictation,
history, and clipboard content never leave the machine; Kivi's usage
patterns (and, per `AnalyticsViewModel`'s pairing with a crash reporter,
likely crash context) do.

## 8. Sound design (`*.wav` filenames only — files not opened/copied)

Seven distinct cues: `start`, `stop`, `complete`, `error`, `blocked`,
`notify`, `soften` (plus `.bak` originals for `start`/`stop`/`complete`,
suggesting recent sound-design iteration). Seven *semantically distinct*
states get sound, including a specific **"blocked"** cue (e.g. secure-input
field, permission not granted — a state Astro currently only shows visually)
and a **"soften"** cue (likely a de-emphasis/cancel sound, softer than
"error"). Astro's current audio feedback is binary (success/fail-ish); a
distinct "blocked" cue is a cheap, concrete gap worth a future card —
**not implemented here**, since it needs an actual sound asset and
`rodio` wiring, both out of this card's frontend-only scope.

---

## 9. What's worth taking into Astro (interaction pattern, not asset)

| Kivi pattern | What transfers | Where in Astro |
|---|---|---|
| "Permission granted = status, not a button" | Already implemented independently in `AccessibilityOnboarding.tsx` | No change needed — confirmed correct, not copied |
| Semantic status color over ad-hoc hex | Astro's own `theme.css` already declares `--color-success` for exactly this; it just wasn't used consistently | **Fixed this pass**: `AccessibilityOnboarding.tsx`'s three `emerald-400`/`emerald-500` usages replaced with the existing `success` token (already registered in `App.css`'s `@theme inline`) |
| Mascot/emotion leads, CTA arrives last in onboarding motion | General sequencing idea (not the asset) | Noted for a future onboarding-polish card; not implemented here (needs real motion work + a build to verify) |
| Named, distinct sub-states for the recording indicator (busy/ghost/quiet-close) | Astro's `RecordingOverlay.tsx`/notch widget already model distinct named states (recording/working/agent/idle) — same idea, already present | No change needed |
| A "blocked" sound distinct from "error" | Concrete, cheap future improvement | Not implemented (needs an asset + Rust/`rodio` wiring, out of frontend-only scope) |
| History as a Q&A surface over past transcripts, not just a list | Noted as a product idea Astro doesn't have — out of scope for a UI study | Flagged for product, not UI, discussion |

## 10. Where Astro should deliberately differ, not match

- **No telemetry, ever.** §7's PostHog finding is real; Astro's zero-analytics
  stance is a stronger privacy claim than Kivi can make, and should be said
  plainly in product copy ("nothing you dictate — or how you use the app —
  ever leaves this Mac"), not just left implicit.
- **Fully on-device, no cloud dependency for core dictation**, vs. Kivi's
  `connect-src` usage elsewhere in the app (the one sandboxed webview found,
  `renderer.html`, blocks network itself, but that says nothing about the
  rest of a 96 MB native binary with PostHog wired in — assume Kivi's core
  pipeline does call out).
- **No forced personalization gate.** Kivi's mascot/world/sticker system
  (§3) is a strong retention hook but also friction before first use. Astro
  should not copy the mechanic itself (it has no existing art direction for
  it, and building one is a content/brand project, not a UI port) — the
  lesson to take is narrower: a personalized "home" surface is worth
  designing for *eventually*, distinct from a settings page, not that
  Astro needs its own kiwi-equivalent mascot.
- **No proprietary font dependency.** Kivi's Matter/SeasonMix/Kalice stack is
  unlicensed-for-reuse (§2); Astro's existing system-font stack
  (`-apple-system`, per `docs/UI-REDESIGN.md` §2.1) is the right call to keep
  — confirmed again by this study, not revisited.
- **Keep the existing Surface A/B separation** (`docs/PRODUCT-SURFACES.md`).
  Kivi's History-as-Q&A (§6) blurs "look at what I said" and "ask about what
  I said" into one surface; Astro's team already decided, for good reason,
  to keep dictation and assistant surfaces apart. Not something to undo here.

---

## 11. Boundaries honored

- No file from `Kivi.app` was copied, extracted-and-committed, or embedded —
  `assetutil`'s JSON output and `strings` output were read in a scratch
  directory and never written into this repo.
- No font `.otf`/`.ttf`, `.wav`, or the motion-timeline
  `onboarding-motion.json` was copied.
- `/Applications/Kivi.app` was not modified, launched, or scripted (`open`/
  `osascript` were not used; nothing in this app was ever executed).
- Real Astro changes: 3 one-line Tailwind-class edits in
  `src/components/onboarding/AccessibilityOnboarding.tsx`
  (`bg-emerald-500/20`→`bg-success/20`, `text-emerald-400`→`text-success` ×2),
  verified with `bunx tsc --noEmit` and `bunx eslint` (both clean). No `.rs`
  touched, no build run, no permission prompt triggered.
