# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0-alpha] — 2026-09-10
First release from the standalone `astro-dictation-ally` repository,
reorganized out of the Handy fork.

### Added
- Two product surfaces: dictation, and a computer-use agent (T-092)
- Local model services: ASR, TTS, speech-to-speech, and VLM HTTP servers
- Computer-use stack: turn loop with retry/backoff and token budgeting,
  tool-call parser, visual protocol, element resolution
- Native ScreenCaptureKit + AXUIElement capture, replacing shell-out
- Kokoro-82M TTS with a language-span segmenter
- Code-switch evaluation harness with a live results dashboard
- Chat, avatar, and harness UI surfaces
- Settings reorganized by domain: `asr/`, `capture/`, `output/`, `tts/`

### Fixed
- Stable macOS code signing, so rebuilds no longer drop Accessibility and
  Microphone grants
- ASR server adoption now verifies identity before adopting a port
- LFM2.5-VL-3B context window corrected to a measured 128,000

### Notes — negative results, kept deliberately
- Gemma 4 12B rejected as the CUA brain; axis-swap ruled out as a confound
- fp4 quantization and MoE both ruled out for the reply brain
- Grounding measured at 32% in-box and 0% on small targets — open blocker
