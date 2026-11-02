# Upstream Handy survey — what Astro is missing

Astro was forked from [`cjpais/Handy`](https://github.com/cjpais/Handy) with its
fork history squashed into a single `Initial commit` (see `AGENTS.md`'s NOTICE
reference). A plain `git log` comparison against upstream therefore shows no
shared ancestry. This survey instead:

1. Used the sibling repo `/Users/anand/Github_project_portfolio/astro_dict_ally`
   (branch `astro`, with `main` tracking upstream and real fork history) to find
   the actual fork point: **`a70ac84` — "add more reliable paste (#1812)", 2026-07-31**.
2. Fetched `upstream` (`https://github.com/cjpais/Handy.git`) directly into this
   repo (read-only remote, not pushed) and diffed by content from that commit
   forward to `upstream/main` HEAD (`889fca0`, 2026-11-02).
3. Confirmed Astro's divergence areas by reading the actual files, not assuming:
   the code-switch ASR backend lives in `managers/transcription.rs` (2389 lines)
   and `managers/model.rs` (3338 lines); Astro never took upstream's
   `audio_toolkit` restructure (`a42131d`, "move to handy-recorder") — Astro's
   `audio_toolkit/` is still 4 flat files, no `audio/` or `vad/` subdirectories;
   the computer-use agent (`cua_driver.rs`, screen capture, grounding) has no
   upstream counterpart at all.

**140 commits** separate Astro's fork point from upstream's current HEAD.

## 1. Irrelevant to macOS-only Astro (25 commits, no action)

**Linux-only (17):** ydotool/wtype/xdotool dispatch, Wayland/GTK-layer-shell
overlay fixes, AppImage packaging, Omarchy-specific docs, Debian OpenSSL3
dependency declarations — `1607381`, `afe5a63`, `586a838`, `73ab851`, `8f9cf53`,
`fe5b23c`, `c7a68fe`, `99052ee`, `9bcb6d9`, `07a54e2`, `e449f69`, `eba5d9e`,
`d7fc6a0`, `96afb0c`, `2266b29`, `48a3d8e`, `2b3f7c8`.

**Windows-only (8):** NSIS installer, WebView2 accelerator keys, `VK_LOADER`
env default, Windows-specific CSS/mic-permission keys — `f81e7e7`, `8605699`,
`14cfed8`, `2c5c760`, `e29520d`, `3f24f4b`, `b1b2d9f`, `bf8756c`.

SKIP all 25. None touch code Astro ships.

## 2. Pure packaging / docs / i18n (~45 commits, no action)

Release tags (v0.9.5–v0.9.8), `transcribe-cpp`/`handy-keys` version bumps,
README/PR-template edits, sponsor logos, Nix/Cachix CI, translation-only diffs
(Indonesian, Catalan, Turkish fixes), the `js-yaml` bump. SKIP as a batch —
Astro tracks its own versioning and does not carry upstream's translation set.

## 3. Bug fixes and features worth real attention (~45 commits)

Legend: **divergence** = how far Astro's version of the touched file(s) has
drifted from upstream's shape at this commit.

| Commit | Subject | Category | Astro files touched | Divergence | Verdict |
|---|---|---|---|---|---|
| `889fca0` | preserve dictation when post-processing returns blank text | Bug fix | `actions.rs` | low | **TAKE** — real correctness bug (empty LLM response wipes the transcript); file is clean |
| `0ed36e1` | reuse one HTTP client for post-processing requests | Bug fix | `llm_client.rs` | low | **TAKE** — connection-pool fix in a stable file |
| `4223e7a` | preserve HTTP transport error causes | Bug fix | `llm_client.rs` | low | **TAKE** — better error surfacing |
| `2211da6` | request `stream: false` for post-processing | Bug fix | `llm_client.rs` | low | **TAKE** — avoids streaming-parser edge cases |
| `14ae9c6` | Anthropic Messages API format for Custom post-processing provider | Feature | `llm_client.rs`, `settings.rs`, PostProcessing UI | low | **TAKE** — native Claude/Anthropic support in post-processing, self-contained |
| `7bfb2e2` | disable ggml Metal on Intel macOS builds | Bug fix (macOS) | `Cargo.toml` | low | **TAKE** — crash/perf fix on the exact platform Astro ships; verify transcribe-cpp pin compatibility with the code-switch backend first |
| `29bd2c0` | list compute devices off the startup path | Bug fix | `lib.rs`, `managers/transcription.rs` | medium | **TAKE** — startup-latency fix; confirm Astro's startup path has the same blocking call |
| `f5c27e6` | reject shortcuts the Tauri backend cannot parse | Bug fix | `shortcut/tauri_impl.rs` | low | **TAKE** — defensive validation |
| `b38987a` | keep cancel shortcut from staying registered after a short recording | Bug fix | `shortcut/handy_keys.rs`, `mod.rs`, `tauri_impl.rs` | medium | **TAKE** — real race-condition fix; verify Astro's registration flow still matches |
| `a6eed75` | reject unknown reset binding IDs | Bug fix | `settings.rs`, `shortcut/mod.rs` | medium | **TAKE** |
| `141f981` | emit parseable names for compound shortcut keys | Bug fix | `shortcut/mod.rs`, `keyboard.ts` | medium | **TAKE** |
| `c6fa60d` | keep toggle parity when presses arrive mid-pipeline | Bug fix | `overlay.rs`, `signal_handle.rs`, transcription coordinator | low-medium | **TAKE** — `signal_handle.rs` is explicitly shared logic per `AGENTS.md` |
| `00d2554` | preserve held Secure Input shortcuts during reconciliation | Bug fix | `secure_input.rs` | low | **TAKE** |
| `37a26fd` | stop racing tray rebuilds on recording start/stop | Bug fix | `secure_input.rs`, `tray.rs` | low | **TAKE** |
| `5ec2276` | single-writer tray icon | Bug fix/refactor | `actions.rs`, `lib.rs`, `secure_input.rs`, `shortcut/mod.rs`, `tray.rs`, `utils.rs` | medium | NEEDS-DECISION — broad refactor across many files; only worth it if tray bugs are actually observed in Astro |
| `5a9451e` | stop blocking the main thread during paste | Bug fix | `actions.rs`, `clipboard.rs`, `input.rs` | low | **TAKE** — real UI-freeze fix outside Astro's divergence zone |
| `aefc131` | translate key for paste | Bug fix | `input.rs` | low | **TAKE** |
| `dc5bdc9` | unload model after recordings with no audio | Bug fix | `actions.rs` | low | **TAKE** — memory-leak-class fix |
| `258899a` | redact transcriptions from log in production builds | Bug fix (privacy) | `actions.rs`, `transcription.rs`, `utils.rs` | medium | **TAKE** — important for an on-device, privacy-sensitive product; verify Astro's logging doesn't already do this |
| `12f02e2` | input channel selection for multi-channel audio interfaces | Feature | `managers/audio.rs`, `commands/audio.rs`, `settings.rs` | medium | **TAKE** — real user-facing feature; `audio.rs` exists (monolithic but present) |
| `b4453a2` | move blocking cpal work off main thread + lock-free `is_recording` | Bug fix | `commands/audio.rs`, `managers/audio.rs` | medium | **TAKE** — concurrency fix directly applicable |
| `c62a5fc` | auto push-to-talk mode | Feature | `lib.rs`, `settings.rs`, `shortcut/handler.rs`, `mod.rs`, transcription coordinator | medium | **TAKE** — self-contained feature |
| `fbd4e15` | launch as accessory (hide dock icon) | Feature | `lib.rs` | low | **TAKE** — macOS-specific, small diff |
| `0902937` | use `SMAppService` so Login Items shows Handy | Feature/fix | `autostart.rs`, `lib.rs`, `shortcut/mod.rs` | low | **TAKE** — macOS-specific, `autostart.rs` untouched by the fork |
| `549cbde` | better visualization for mic-waiting state | Feature (polish) | `actions.rs`, `managers/audio.rs`, `overlay.rs` | medium | **TAKE** — cosmetic overlay improvement |
| `b50b52a` | appearance setting reaches overlay + macOS title bar | Bug fix | `lib.rs`, `shortcut/mod.rs`, CSS | low-medium | **TAKE** — macOS UI consistency |
| `330b2dd` | scrollbar styling on macOS with a non-Apple mouse | Bug fix (macOS) | `App.css` | low | **TAKE** — trivial, directly macOS-relevant |
| `417dc6a` / `20a6685` | fix stuck "Transcribing..." / show model loading in Live preview | Bug fix | `RecordingOverlay.tsx`/`.css` | low | **TAKE** — frontend-only |
| `57324065` | avoid duplicate history rows during live updates | Bug fix | `HistorySettings.tsx` | low | **TAKE** |
| `496a80c` | show copy success only after clipboard write | Bug fix | `HistorySettings.tsx`, clipboard utils | low | **TAKE** |
| `53db4cb` | expose setting names to screen readers | Bug fix (a11y) | `Slider.tsx`, `ToggleSwitch.tsx` | low | **TAKE** — trivial accessibility fix |
| `345caa8` | refresh custom sounds when opening sound selector | Bug fix | settings components | low | **TAKE** |
| `2cf157d` | custom-words: allow multi-word phrases | Bug fix | `audio_toolkit/text.rs`, `CustomWords.tsx` | low | **TAKE** |
| `7c31572` | reset settings scroll position when switching sections | Bug fix | `App.tsx` | low | **TAKE** — trivial UX fix |
| `9e534a3` | keep Hugging Face models in Data dir (portable mode) | Bug fix | `portable.rs` | low | **TAKE** if Astro uses the portable-mode path |
| `eb49dc0` / `8ef8dd4` | filler-word capitalization / stop removing "Ha" as filler | Bug fix | `audio_toolkit/text.rs` | medium | NEEDS-DECISION — check whether Astro's `text.rs` filler list was already extended for code-switching before applying |
| `7b2a28a` | don't re-emit hangover frames in VAD pre-roll | Bug fix | `audio_toolkit/vad/smoothed.rs` (doesn't exist in Astro) | high | NEEDS-DECISION — real bug, but must be hand-ported into Astro's VAD logic inside `managers/audio.rs` |
| `df21683` | stop losing tail audio when a recording ends | Bug fix | `audio_toolkit/audio/recorder.rs`, `vad/*` (missing) | high | NEEDS-DECISION — same symptom class likely affects Astro; needs manual port |
| `d54c88e` | make microphone callback real-time-safe | Bug fix | `audio_toolkit/audio/recorder.rs` (missing) | high | NEEDS-DECISION — worth doing regardless of upstream's file layout; check if Astro's callback already avoids blocking ops |
| `a4348be` | recover microphone stream after the capture worker dies | Bug fix | `audio_toolkit/audio/recorder.rs` (missing), `managers/audio.rs` | high | NEEDS-DECISION — reliability fix worth reimplementing in Astro's `audio.rs` |
| `c89b7bf` | fall back to default microphone after disconnect | Bug fix | same as above | high | NEEDS-DECISION — good candidate for manual port |
| `db003f3` | skip level meter/resampler while idle in always-on mode | Bug fix | `audio_toolkit/audio/recorder.rs` | high | SKIP for now — minor perf gain, high port cost |
| `09aaf4d` | fix Moonshine streaming giving wrong results | Bug fix | `managers/transcription.rs` | high | NEEDS-DECISION — only relevant if Astro still ships Moonshine; check the model catalog first |
| `e4ae0d4` | recover gracefully when model files are deleted outside Handy | Bug fix | `managers/model.rs` | high | NEEDS-DECISION — good defensive fix conceptually; `model.rs` is Astro's most-diverged file, manual port only |
| `a94b403` | retain access to legacy model cache (portable mode) | Bug fix | `managers/model.rs`, `portable.rs` | high | NEEDS-DECISION |
| `6fa8506` | fix language selector 'no' (Norwegian) not showing up | Bug fix | `managers/model.rs`, `transcription.rs`, `LanguageSelector.tsx` | high | NEEDS-DECISION — small UI bug but file is diverged; cheap to just re-check manually instead of porting |
| `1cd9266` / `988521f` | onboarding horizontal overflow / debug UI | Bug fix/Feature | onboarding components | medium | NEEDS-DECISION — Astro's onboarding may already differ (chat/avatar/harness surfaces) |
| `73c0958` | transcribe files into history | Feature | `managers/history.rs`, `transcription.rs`, new `transcription_jobs.rs`, UI | high (transcription.rs) but `history.rs` stable | NEEDS-DECISION — attractive feature; the history/UI half is portable, the transcription-job plumbing needs adaptation to Astro's `transcription.rs` |
| `4150a4a` | pass custom words via transcribe-cpp vocabulary API | Feature | new `engine_supervisor/*` (doesn't exist), `transcription.rs` | high | NEEDS-DECISION — depends on `c8262ab` below |
| `3985508` | bundle a VAD model with transcribe.cpp | Feature | `audio_toolkit/vad`, `managers/audio.rs`, model resources | high | NEEDS-DECISION — compare against Astro's own VAD/model setup |
| `0bb0428` | Chinese script selector + simplify internals | Feature | `model.rs`, `transcription.rs`, new `chinese_script.rs`, `settings.rs` | high | SKIP unless Astro supports Chinese transcription — niche |
| `5197faf` / `cfcb650` | remove ONNX / migrate ONNX users to GGUF | Feature/migration | `model.rs`, `commands/models.rs`, onboarding | high | NEEDS-DECISION — only relevant if Astro still ships ONNX-backed models; check the catalog first |
| `93c9ee0` | model catalog sourced from `@handy-computer/models` package | Feature/packaging | `catalog/catalog.json`, `catalog/mod.rs`, `model.rs`, `model_capabilities.rs` | high | SKIP — tied to upstream's own model distribution; Astro's code-switch models aren't in that package |
| `0e5e9ca` | new onboarding | Feature | nearly every onboarding file (new tree), `model.rs`, `settings.rs` | very high, mostly additive | SKIP / NEEDS-DECISION — check whether this is worth adopting before Astro's own onboarding (per `AGENTS.md`'s chat/avatar/harness surfaces) diverges further |
| `9e57a0d` | long-form chunking with VAD | Feature | `audio_toolkit` (missing chunking), new `engine_supervisor/*` (doesn't exist), `transcription.rs`, `cli.rs`, `settings.rs` | very high | NEEDS-DECISION — valuable (handles long recordings) but requires the worker-process architecture Astro never adopted; effectively a rewrite |
| `c8262ab` | isolate transcribe.cpp backend in its own worker process (`engine_supervisor`) | Feature/architecture | new `engine_supervisor/` module, `lib.rs`, `transcription.rs`, `main.rs` | very high | SKIP as a cherry-pick — biggest structural upstream change; would require re-architecting Astro's `transcription.rs` around it. Legitimate future investment, not a patch |
| `a42131d` | "move to handy-recorder" — `audio_toolkit` restructure | Refactor/Feature | entire `audio_toolkit` tree | very high | SKIP as a cherry-pick — this change itself is why `audio_toolkit` has diverged; adopting it later is a deliberate refactor project |
| `20ada47` | experimental Earshot VAD implementation | Feature | `audio_toolkit/vad/*` (missing) | high | SKIP — depends on the recorder restructure Astro doesn't have |
| `126bed7` | add language detection | Feature | huge: `audio_toolkit`, `catalog`, `managers/{audio,history,model,transcription}`, new `language_detection/` module, `settings.rs`, UI | very high | NEEDS-DECISION — conceptually valuable but collides directly with Astro's own code-switch language handling; evaluate "adopt upstream's detector vs. keep Astro's" as a product decision, not a merge |
| `d55ea7e` | drop the 'gpu' accelerator selector | Refactor | `transcription.rs`, `settings.rs`, `AccelerationSelector.tsx` | high | SKIP — tied to upstream's own accelerator UX decisions |
| `76736d5` | link portable update dialog to correct installer | Bug fix | update-checker | low | SKIP unless Astro ships the portable/update-checker flow |

## 4. Top 5 worth taking first

1. **`14ae9c6` — Anthropic Messages API support in the Custom post-processing provider.** Low divergence (`llm_client.rs` is clean), directly useful given Astro already leans on LLM post-processing, self-contained diff.
2. **`889fca0` — preserve dictation when post-processing returns blank text.** One-file correctness fix (`actions.rs`) preventing silent data loss; trivial to verify and apply.
3. **`5a9451e` — stop blocking the main thread during paste.** Real UI-freeze bug in files outside Astro's divergence zone (`actions.rs`, `clipboard.rs`, `input.rs`).
4. **`0ed36e1` + `4223e7a` + `2211da6` — `llm_client.rs` hardening bundle** (reuse HTTP client, preserve transport errors, disable streaming for post-processing). Three small, independent, low-risk fixes to the same stable file — cheap to batch into one PR.
5. **`7bfb2e2` — disable ggml Metal on Intel macOS builds.** Astro is macOS-first; this is a crash-class fix on the exact platform Astro ships to. Verify the transcribe-cpp version pin is compatible with Astro's code-switch backend before taking it.

## 5. Where divergence turns a cherry-pick into a rewrite

- **Code-switch ASR backend** (`managers/transcription.rs`, `managers/model.rs`,
  `settings.rs`): blocks or heavily complicates every upstream patch to
  language detection (`126bed7`), the ONNX→GGUF migration (`5197faf`/`cfcb650`),
  Chinese script support (`0bb0428`), the new model-catalog package
  (`93c9ee0`), and the `engine_supervisor` worker-process isolation (`c8262ab`,
  `4150a4a`, `9e57a0d`). Each of these five upstream initiatives needs a
  deliberate "adopt upstream's model or keep ours" decision — not a patch
  apply.
- **`audio_toolkit` restructure never taken** (`a42131d` "move to
  handy-recorder" plus the VAD-subdirectory split): this single upstream
  refactor is why roughly a dozen audio/VAD bug fixes (hangover-frame VAD
  pre-roll `7b2a28a`, tail-audio loss `df21683`, real-time-safe mic callback
  `d54c88e`, mic-disconnect fallback `c89b7bf`, capture-worker-death recovery
  `a4348be`, Earshot VAD `20ada47`) can't be cherry-picked at all — the files
  they patch don't exist in Astro. Each bug is legitimate and likely affects
  Astro too, but must be manually re-implemented against Astro's monolithic
  `managers/audio.rs` (811 lines).
- **Computer-use agent** (`cua_driver.rs`, screen capture, grounding) has no
  upstream counterpart — zero direct merge cost since no upstream commit
  touches these files — but it does mean Astro's `lib.rs`, `settings.rs`, and
  `tray.rs` carry extra wiring that any upstream patch touching those files
  (`5ec2276` single-writer tray icon, `0bb0428` Chinese script, `126bed7`
  language detection) will need manual reconciliation around.
- **Astro's own Rust manager additions** (`agent_store.rs`, `chat_client.rs`,
  `clicky_client.rs`, `http_asr_client.rs`, `tts_client.rs`, `vlm_client.rs`)
  don't directly conflict with upstream patches — upstream doesn't know about
  them — but `managers/mod.rs` wiring and `lib.rs` initialization order need
  care on every patch that touches manager registration (`73c0958`
  transcribe-files-into-history, `126bed7` language detection).

**Net picture:** of the ~45 real bug-fix/feature commits, roughly 20 are
clean, low-risk cherry-picks (mostly `llm_client.rs`, `actions.rs`,
`clipboard.rs`, `overlay.rs`, `shortcut/*`, and frontend-only files). The rest
split between "needs a manual port because the underlying file doesn't exist
in Astro's shape" (the audio_toolkit/VAD work) and "needs a product decision
because it overlaps Astro's own ASR/model work" (language detection, model
catalog, ONNX/GGUF migration, engine_supervisor isolation).

This is a survey only — nothing above has been merged or cherry-picked.
