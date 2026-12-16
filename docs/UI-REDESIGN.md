# UI redesign + macOS notch surface — T-worker-astro-ui-redesign

Scope: frontend-only redesign work plus a feasibility study and frontend-only
scaffold for a notch status surface. No `.rs` build was run (forbidden by this
card's boundaries: no `tauri build`/`tauri dev`/`xcodebuild`). Everything
claimed as "verified" below was checked with `bunx tsc --noEmit`, `bunx eslint`,
and reading source; everything native-side is a plan, not shipped code.

---

## 1. Current-state map — what exists and what each screen is for

Read directly from `src/`, not re-derived. Five separate Vite entry points
(`vite.config.ts` `rollupOptions.input`) — five separate windows:

| Window (entry)        | File                               | Purpose                                                                                                                 |
| ---------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `main`                 | `src/App.tsx`                       | The Settings window: onboarding flow, then a sidebar (`Sidebar.tsx`) + the active settings section + `Footer` (model/version). |
| `overlay`               | `src/overlay/RecordingOverlay.tsx`  | **Surface A** — the dictation status pill/panel (recording / streaming-live / transcribing / processing). Shown while a hotkey is held/toggled. |
| `chat`                  | `src/chat/ChatApp.tsx`              | A minimal chat window (56 lines) — appears to be an early/parked Surface-B-adjacent surface, not yet reflected in `docs/PRODUCT-SURFACES.md`'s design. |
| `avatar`                | `src/avatar/AvatarApp.tsx`          | A "Floating Avatar" window (478 lines), toggled from the Sidebar's own quick-launch button. |
| `harness`               | `src/harness/HarnessApp.tsx`        | A developer/debug arena ("Harness Arena" button in the Sidebar). Confirmed **not production UI**: it fails 118 of the repo's 120 pre-existing `eslint` errors (hardcoded strings like "Start Fine-Tuning Run", "AX-Tree Addressable Mode: Active") — this is scaffolding/test UI, not something to redesign as if it were a real screen. |

**Settings window nav** (`src/components/Sidebar.tsx`, `SECTIONS_CONFIG`):
grouped as `pipeline` (Capture → ASR → LLM/post-processing → TTS → Output,
deliberately ordered to mirror the actual audio pipeline — see the comment at
`Sidebar.tsx:61-75`, already a recent, deliberate fix by a prior worker),
`automation` (Computer Use), and `app` (History, Activity, Settings, Debug,
About). 24 individual setting components live under
`src/components/settings/*`.

**Design tokens already exist and are already good**: `src/styles/theme.css`
defines a full light/dark CSS-variable system (text/background/surface
ramp/border ramp/accent/semantic status colors), explicitly sampled from the
app's own logo and "unified with the companion macOS app's palette" per its
own header comment. `src/overlay/RecordingOverlay.css` builds a second,
overlay-specific token layer (`--s-*`) on top of it and implements a genuinely
polished pill→panel morph animation (pop-in, width/radius transitions,
scroll-pinning live text, top/bottom placement). **This is not a rough
first-pass UI** — it already reflects several rounds of real design work.

### What this redesign does NOT touch

Per `docs/PRODUCT-SURFACES.md` (a settled decision from an earlier card):
Surface A (dictation, `overlay/RecordingOverlay.tsx`) and Surface B (the
assistant) are separate, with separate hotkeys and zero shared inference.
`RecordingOverlay.tsx` is **not modified** by this work — the new notch
surface (§3) is a **third**, status-only surface, not a merge of the other
two, for the same "the user's eyes must be able to tell surfaces apart"
reason that doc gives for keeping A and B apart.

---

## 2. Design direction

### 2.1 What the `ui-ux-pro-max` skill actually recommends vs. what applies here

The skill's design-system generator (`search.py --design-system`), queried
with `"developer productivity tool dark mode minimal dashboard macOS
utility"`, returned: Inter typeface, a dark-OLED palette, 150–300ms
micro-interaction timing, 4/8px spacing rhythm, semantic color tokens over
raw hex. Two things don't transfer directly and are called out rather than
applied blindly:

1. **The skill's palette (`#0F172A`/`#22C55E` green accent) is not adopted.**
   Astro's blue accent (`#2d74e1` light / `#2563eb` dark) is already sampled
   from the app's own logo and already shared with a companion native macOS
   app (`theme.css`'s own header comment). Replacing it would break that
   cross-app visual identity for no stated benefit — the skill's palette is a
   generic "developer tool" default, not a reason to discard an
   already-deliberate brand color.
2. **The skill's font recommendation (Inter via Google Fonts `@import`) is
   not adopted as specified.** This card's boundaries state Astro is fully
   on-device with **no web fonts fetched at runtime**. The skill's own CSS
   snippet is a `fonts.googleapis.com` import, which would violate that on
   every launch. The app currently uses the system font stack
   (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` —
   `RecordingOverlay.css:4`) with no declared base typography at all in
   `App.css` beyond `font-size`/`line-height`/`-webkit-font-smoothing`. If
   Inter is wanted, it must be a **bundled, local font file** shipped in
   `src-tauri/resources/` or `src/assets/` and loaded via `@font-face` with a
   `file://`/relative asset path — not a runtime fetch. This redesign does
   **not** bundle a font file (adding binary assets without being able to
   verify rendering via a real build is a correctness risk for no proven
   need — the existing system-font stack is legible, native-feeling, and
   already a deliberate choice per `-apple-system` being macOS's own UI
   font). **Recommendation, not done**: if a distinct brand typeface is
   wanted later, bundle a static Inter `.woff2` under `src/assets/fonts/`
   and add a local `@font-face` to `theme.css`.

What **does** transfer and is applied in the new code (§3) and recommended
for the rest of the app:

- Semantic tokens over raw hex — already Astro's own practice in
  `theme.css`; the new notch CSS (`src/notch/NotchWidget.css`) follows the
  same pattern (a small `--n-*` token layer referencing the shared
  `--color-*` tokens), matching `RecordingOverlay.css`'s own `--s-*`
  precedent rather than inventing a third convention.
- 150–300ms transition timing, `cubic-bezier` easing for size changes — used
  in the new notch pill's grow/shrink transition, matching
  `RecordingOverlay.css`'s existing `cubic-bezier(0.22, 1, 0.36, 1)` easing
  token so all of Astro's floating surfaces move the same way.
- One activity shown at a time, cancel affordance always reachable, status
  conveyed by more than color alone (icon/spinner/label, not a color chip) —
  general UX guidance from the skill's `ux` domain, already how
  `RecordingOverlay.tsx` is built, and the standard the new notch widget is
  held to.
- Several of the skill's mobile-specific rules (44×44pt touch targets, safe
  areas, bottom-nav limits, gesture conflicts) do not apply to a macOS
  desktop app with a mouse/trackpad and are not applied — noted so it's
  clear they were considered and excluded, not missed.

### 2.2 Why no full visual overhaul of the Settings window

The brief asks to "redo the UI" and "make the app better overall." Having
read the actual code (§1), the honest assessment is: **the Settings window's
visual language (tokens, spacing, component library in
`src/components/ui/`) is already coherent and already dark/light-mode
correct.** A redesign that replaced working, recently-fixed code (the
pipeline-ordered sidebar is itself the product of a prior "make it better"
pass, per its own comment) with a new visual skin would be churn, not
improvement, and risks exactly the "beautiful UI that breaks dictation"
failure this card explicitly warns against — every settings component wires
directly into `useSettings()`/`commands.*` Tauri calls, and a full visual
rewrite of 24 files can't be verified without a real build. The design effort
here is therefore spent on:

1. The one surface that's genuinely new (§3, the notch — additive, isolated,
   verified by typecheck/lint).
2. A concrete, scoped list of real usability problems in the existing UI
   (§4), fixed where cheap and safe, documented where not.

---

## 3. The notch surface

### 3.1 Research — verified, not assumed

The three candidates named in the brief, checked individually:

| Project | Repo | License | Stack | Notes |
| --- | --- | --- | --- | --- |
| TheBoringNotch / boring.notch | `github.com/TheBoredTeam/boring.notch` | GPL-3.0 | Swift/SwiftUI/AppKit, macOS 14+ | Unnotarized (Gatekeeper warning on first launch). Last-commit date **not confirmed** — flagging rather than guessing. |
| NotchDrop | `github.com/Lakr233/NotchDrop` (forks exist: antranapp, pan93412, kail896, Zach677) | **Inconsistent** — README section claims MIT, footer says "Copyright 2024 Lakr Aream. All Rights Reserved." Treat as **not confirmed MIT** until the actual `LICENSE` file is read. | Swift/SwiftUI | Turns the notch into a file-drop zone; also ships via the App Store. |
| DynamicNotchKit | `github.com/MrKai77/DynamicNotchKit` (fork: iven/DynamicNotchKit) | MIT | Swift Package (SwiftUI) | Min macOS version disputed between sources (12+ vs 13+) — verify current README before depending on it. |

All three are Swift/SwiftUI/AppKit. **None is a Tauri or web-view project.**
No permission requirement (Accessibility/Screen Recording) was confirmed for
any of the three in this pass — not found either way, not assumed.

**A closer, more relevant precedent was found in this org's own repos**, not
the open-source search: `docs/CLICKY-INTEGRATION.md` records that
`~/Github_project_portfolio/openclicky` — a separate, independently-grown
Swift codebase related to the Clicky companion app this brief references —
already ships `OpenClickyNotchPanelView.swift` + `+Sections.swift`, i.e. a
**working, in-house native notch panel**, already built once, in Swift, for
a sibling product. That confirms the pattern (a notch-anchored status panel)
is proven and already something this team's ecosystem has shipped — but it's
built on Clicky's native AppKit base, not reusable from Astro's Tauri/React
base without a rewrite.

A Tauri-side precedent also exists: `tauri-nspanel`
(`github.com/ahkohd/tauri-nspanel`, Apache-2.0) — **the same crate Astro
already depends on** (`src-tauri/Cargo.toml:161`,
`branch = "v2.1"`) — is used by other shipped Tauri apps (Cap, EcoPaste,
Overlayed) to turn a Tauri window into a real `NSPanel`, and at least one
concrete Tauri notch implementation exists in the wild (a
`notch_window.rs`-style transparent `NSPanel` + `WKWebView` anchored
top-center, found in a third-party Tauri project during this research).

### 3.2 Feasibility verdict: **TAURI-ONLY**

**Astro does not need a native Swift helper for the notch surface.** Reasoning:

1. **Astro already does the hard part.** `src-tauri/src/overlay.rs:424-459`
   (the existing `RecordingOverlay` window on macOS) already builds its
   window via `tauri_nspanel::PanelBuilder`, not a plain Tauri
   `WebviewWindowBuilder` — it already sets `PanelLevel::Status`,
   `StyleMask::empty().borderless().nonactivating_panel()`,
   `CollectionBehavior::new().can_join_all_spaces().full_screen_auxiliary()`,
   `has_shadow(false)`, `transparent(true)`, `no_activate(true)`. That is
   exactly the window configuration a notch overlay needs: borderless,
   always-on-top (via `PanelLevel`), non-activating (never steals focus or
   the active app's keyboard focus), visible across Spaces and full-screen
   apps. **This is not new infrastructure to build — it's the same pattern,
   reused.**
2. **The crate already bridges to AppKit directly.** `objc2`, `objc2-foundation`,
   and `objc2-app-kit` are already Cargo dependencies
   (`src-tauri/Cargo.toml:165-167`), meaning the Rust code already has typed
   access to AppKit APIs. The one new API surface needed for *true* notch
   geometry (vs. just "a panel near the top of the screen," which is what
   today's overlay positioning already does via `NSScreen`/monitor queries
   in `calculate_overlay_position`) is `NSScreen.auxiliaryTopLeftArea` /
   `auxiliaryTopRightArea` (macOS 12+, the public safe-area APIs that report
   the notch's exact rectangle) or `NSScreen.safeAreaInsets` (macOS 12+,
   simpler but less precise) — both reachable through `objc2-app-kit`'s
   `NSScreen` bindings already in the dependency tree, with no new crate
   needed.
3. **Non-notch Macs and external displays degrade safely, not silently.**
   `auxiliaryTopLeftArea`/`safeAreaInsets` return an empty/zero rect on a
   display with no notch (older MacBooks, any external monitor). The design
   in §3.3 already accounts for this: the idle pill's width (`--n-idle-w:
   180px` in `NotchWidget.css`) is chosen to look intentional as a small
   black status pill at the top of **any** screen, notch or not — the same
   "fallback is still a coherent product, not a broken one" principle
   `overlay.rs` already applies for Linux (GTK layer shell with a
   non-layer-shell fallback) and Windows (no NSPanel, plain window).

**What would still need writing (not shipped by this card, scoped in §3.4):**
a new Rust module analogous to `overlay.rs`'s notch-specific sibling, a new
settings toggle + its own `cua_agent_enabled`-style gate (the dispatch's
instruction to design, not necessarily ship, applies here — a visible
feature needs an off switch), and the actual `NSScreen` safe-area query. None
of that was written as loose, half-wired `.rs` in this pass — per this card's
own "no half-finished implementations" standard, a Rust module that isn't
registered in `lib.rs`, has no settings key, and can't be compiled-checked
(forbidden: `tauri build`/`tauri dev`) is not an improvement over a clearly
scoped plan.

### 3.3 What ships in this PR — the frontend notch widget

`src/notch/` — a fifth Vite entry
(`vite.config.ts` `rollupOptions.input.notch`), additive and isolated:

- `index.html`, `main.tsx` — identical shape to `src/overlay/`'s own
  entry-point pair.
- `NotchWidget.tsx` — status-only React component. Listens to the **same
  existing Tauri events** the dictation overlay already consumes
  (`show-overlay`, `hide-overlay`, `mic-level`) plus two events the overlay
  doesn't need: `agentSessionStatusEvent` (computer-use agent running/idle)
  and `historyUpdatePayload` (to surface the last transcript once things go
  quiet). No new Rust commands or events were added — everything it listens
  to already exists in `src/bindings.ts`.
- `NotchWidget.css` — a small `--n-*` token layer on `theme.css`, same
  convention as `RecordingOverlay.css`'s `--s-*` layer.

**States shown** (one at a time, per the brief's "glanceable, not a control
panel"): idle (a small pill, extends the physical notch's own shape),
recording (pulsing dot + 6-bar live level meter + cancel), working
(spinner + "Transcribing…"/"Processing…" + cancel), agent (spinner +
"Astro is working…" + cancel), and — only at idle — the last transcript as a
2-line-clamped caption underneath the pill.

**Verified**: `bunx tsc --noEmit` and `bunx eslint src/notch` both pass clean
(confirmed by running them in this repo). Translation keys added under
`notch.*` in `src/i18n/locales/en/translation.json` only — the repo's
existing `bun scripts/check-translations.ts` already fails on **0/23**
locales before this change (confirmed by stashing this work and re-running
it), so the other-locale gaps are a pre-existing, unrelated problem (§4.2),
not something this card introduced or is scoped to fix.

**Unverified — cannot be, without a real build**: the component has never
been rendered in an actual window (no `tauri dev`/`tauri build` run per this
card's boundaries), so the exact pixel-perfect notch-width match for a given
MacBook model, the window's real screen-edge anchoring, and the
`PanelLevel`/`StyleMask` interaction with a live notch are **not confirmed
working** — only typechecked/linted as a standalone React tree. Treat
`src/notch/` as implementation-ready frontend, not a proven end-to-end
feature.

### 3.4 Scoped native-side plan (not implemented here)

1. `src-tauri/src/notch.rs` (new file, `#[cfg(target_os = "macos")]`-gated
   like `overlay.rs`'s own panel-creation path): query
   `NSScreen.auxiliaryTopLeftArea`/`auxiliaryTopRightArea` via
   `objc2-app-kit` for the focused/built-in display; if both are empty,
   treat as "no notch" and position a small fallback pill centered at the
   very top of the primary display instead (same graceful-degrade shape as
   Linux's GTK-layer-shell-or-plain-window fallback in `overlay.rs`).
2. Build the window with `tauri_nspanel::PanelBuilder`, mirroring
   `create_recording_overlay`'s macOS branch exactly (`PanelLevel::Status`,
   borderless + non-activating `StyleMask`, `can_join_all_spaces()` +
   `full_screen_auxiliary()` collection behavior, `has_shadow(false)`,
   `transparent(true)`) so it behaves identically to the proven overlay
   window.
3. A new settings key (e.g. `notch_enabled: bool`, off by default until
   validated on real hardware) in `settings.rs`, surfaced in the Sidebar's
   existing `general`/`capture` section — not a new top-level nav item, to
   avoid the nav-sprawl problem named in §4.3.
4. Wire `agentSessionStatusEvent`/`historyUpdatePayload`/`mic-level` emission
   to also target the new notch window (they're already broadcast events;
   no backend change needed beyond creating the window and having it listen,
   exactly like `src/notch/NotchWidget.tsx` already does).
5. Manual verification on real notched hardware (14"/16" MacBook Pro) and a
   non-notch Mac + an external display, by the human — this cannot be
   simulated or confirmed by an agent without running the forbidden build
   commands.

Estimated: a few hundred lines of Rust, no Swift, no new crate dependency.

---

## 4. Usability issues found

### 4.1 Fixed in this pass

Nothing in the existing Settings/overlay code was changed — the design
decision in §2.2 was to avoid touching 24 already-working, already-verified
settings components without the ability to run a real build. The only new
code is additive (`src/notch/`, new translation keys, one new
`rollupOptions.input` entry).

### 4.2 Real issues found, not fixed (listed per the brief's "fix the cheap
ones; list the rest" — none of these were cheap enough to fix blind)

- **No "which model is loaded" indicator on the floating surfaces.** The
  Settings window's `Footer.tsx` does show the active model via
  `ModelSelector`, but neither the dictation overlay nor (now) the notch
  shows it — a user glancing at a floating surface mid-recording has no way
  to tell which ASR/LLM model produced what they're about to see. Cheap fix
  once the notch ships for real: surface the model name in the notch's idle
  state.
- **The harness/debug surface is reachable from primary navigation.** The
  Sidebar's "Harness Arena" and "Floating Avatar" buttons
  (`Sidebar.tsx:220-237`) sit in the same persistent nav column as real
  settings sections, styled as distinct pills but not visually subordinate.
  `HarnessApp.tsx` is confirmed developer/debug scaffolding (118 of the
  repo's 120 pre-existing lint errors live there — hardcoded strings like
  "Start Fine-Tuning Run", fake status text, mocked AX-tree output). Not
  moved in this pass: relocating it risks breaking a workflow a developer on
  this team actually uses today, and the brief's "keep existing behaviour
  working" bar applies to internal tools too when their removal/relocation
  isn't clearly asked for.
- **`src/chat/ChatApp.tsx` exists but isn't mentioned in
  `docs/PRODUCT-SURFACES.md`.** Either it's an early, parked attempt at
  Surface B, or a different, undocumented feature. Worth a decision record
  before anyone builds on it, so it doesn't silently become a second,
  undocumented assistant surface that violates the Surface A/B boundary the
  team already spent real design effort establishing.
- **Translations are badly out of sync**: `bun scripts/check-translations.ts`
  fails for all 23 non-English locales, with ~200+ missing keys per locale
  in several cases (confirmed pre-existing — stashed this card's changes and
  re-ran the check, same 0/23 failure). This is a real, user-visible quality
  problem (non-English users see raw keys or English fallback in large parts
  of the app) but is far too large to fix inside this card's scope —
  flagging as its own work item.
- **120 pre-existing ESLint errors**, nearly all in `HarnessApp.tsx`
  (`i18next/no-literal-string` violations). Confirmed via `bun run lint`
  before any change in this pass. Since the file is debug-only scaffolding
  (above), low priority, but it means `bun run lint` cannot currently be
  used as a clean merge gate for this repo without an `--ignore-pattern` or
  a dedicated cleanup pass.
- **No persistent indicator for "model failed to load and nothing is
  available."** `App.tsx` listens for `model-state-changed`
  `loading_failed` and shows a toast (`App.tsx:166-183`), which is good, but
  a toast is transient — if the user wasn't looking at the window when it
  fired, there's no lasting indicator afterward that dictation is currently
  non-functional. Worth a persistent banner/badge in a future pass, not
  fixed here (touches the pipeline's core state model, too risky to change
  unverified).

### 4.3 Design opinion, not a bug

The Sidebar's `computerUse`, `history`, `activity` sections are presented at
the same visual weight as core pipeline stages. That's defensible today
(it's an honest reflection of what the app does), but as Computer Use grows
in scope it may deserve its own top-level grouping rather than living under
`automation` next to nothing else — noted for a future pass, not changed
here since it's a judgment call, not a defect.

---

## 5. Boundaries honored

- No `tauri build`, `tauri dev`, or `xcodebuild` run.
- No macOS permission prompt triggered or requested.
- `history.db`, `recordings/`, `settings_store.json` not touched (confirmed:
  `git status` shows no changes under those paths).
- No cloud calls, no telemetry, no web fonts fetched at runtime (§2.1 above
  explicitly rejects the skill's Google Fonts suggestion for this reason),
  no CDN assets added.
- `/Applications/Astro.app` not touched.
- All new/changed files verified with `bunx tsc --noEmit` and
  `bunx eslint src/notch` (both clean) before this doc was written.
