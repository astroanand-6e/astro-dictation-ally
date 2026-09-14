# Astro

Local-first **code-switch dictation** and **computer-use agent** for macOS.
Everything runs on-device: no audio, screenshots, or text leave the machine.

Astro exists because mainstream dictation fails on how bilingual people
actually speak — Hinglish and Gujlish, switching language mid-sentence. It
targets that case directly, and measures itself on it.

> Status: `0.2.0-alpha`, pre-release. Built on a fork of
> [Handy](https://github.com/cjpais/Handy) (MIT) — see [NOTICE](NOTICE).

## Two surfaces

| Surface | What it does |
|---|---|
| **Dictation** | Push-to-talk transcription tuned for code-switched speech |
| **Computer use** | A local VLM drives the Mac: sees the screen, resolves UI elements, acts under a confirmation gate |

## Architecture

```
src/                 React UI — dictation, chat, avatar, harness surfaces
src-tauri/           Rust core — audio, CUA turn loop, model lifecycle, IPC
  resources/cua-driver/   computer-use driver binary (built, not committed)
server/              Python model services, each an HTTP server
  asr/  tts/  s2s/  vlm/  harness/  element_resolution/  finetune/
eval/                Code-switch benchmark: corpus, scorer, dashboard
docs/                Design and research record (see docs/README.md)
```

The Rust core discovers `server/` by walking up from the executable for
`server/asr/serve_http.py`. **That path is load-bearing — do not move `server/`.**

## Setup

Requires macOS 10.15+, [Bun](https://bun.sh), Rust, and Python 3.11+.

```bash
bun install
./server/setup.sh          # creates server/.venv and installs model deps
bun run tauri dev
```

## Building on macOS — read this first

Use the build script, not `tauri build` directly:

```bash
bun run build:macos
```

macOS keys Accessibility and Microphone grants to the app's **code signature**.
An ad-hoc signature changes on every build, which silently revokes those grants
and kills the global hotkey until you re-grant them. `scripts/build-macos.sh`
resolves a stable signing identity from your own keychain to prevent that.
See [BUILD.md](BUILD.md).

Do not change the bundle identifier (`com.anand.astro`). It is what the
system's permission grants are attached to.

## Evaluation

Astro's central claim is code-switch accuracy, so it ships its own benchmark
rather than quoting generic WER. `eval/` holds the corpus triage, a
code-switch-aware scorer with an explicit orthography policy, and a local
dashboard.

```bash
cd eval && python -m pip install -r requirements.txt
python score.py --help
```

## Branches

| Branch | Role |
|---|---|
| `main` | **Production.** Protected: no direct pushes, PR with green CI required. Tagged releases cut from here. |
| `dev` | **Default.** Day-to-day integration branch; feature branches merge here. |

Feature work branches off `dev` and merges back into `dev`. Promote to
production by opening a PR from `dev` into `main` once CI is green:

```bash
gh pr create --base main --head dev --title "Release: <summary>"
```

## Documentation

[docs/README.md](docs/README.md) indexes the full design and research record,
including negative results that were kept on purpose.

## License

MIT — see [LICENSE](LICENSE). Portions © 2025 CJ Pais under MIT
([LICENSE.handy](LICENSE.handy)); attribution in [NOTICE](NOTICE).
