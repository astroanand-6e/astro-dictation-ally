# Documentation index

Astro's design record. Files are flat on purpose — they are cross-referenced
~436 times from code comments and each other, so they are grouped here rather
than moved into subdirectories.

## Start here
| Doc | What it covers |
|---|---|
| [PROJECT-SUMMARY.md](PROJECT-SUMMARY.md) | What Astro is and where it stands |
| [PRODUCT-SURFACES.md](PRODUCT-SURFACES.md) | The two-surface product shape (T-092) |
| [PROVENANCE.md](PROVENANCE.md) | What is forked vs. original, retained upstream names |
| [FRESH-INSTALL.md](FRESH-INSTALL.md) | Clean-room install runbook, measured |

## Computer-use agent
| Doc | What it covers |
|---|---|
| [CUA-BRAIN.md](CUA-BRAIN.md) | Brain model selection |
| [CUA-RUNTIME.md](CUA-RUNTIME.md) | Runtime path |
| [CUA-INTEGRATION.md](CUA-INTEGRATION.md) / [CUA-WIRING.md](CUA-WIRING.md) | Integration and app wiring |
| [AGENT-LOOP.md](AGENT-LOOP.md) | The turn loop |
| [MCP-SURFACE.md](MCP-SURFACE.md) | MCP client surface |
| [HARNESS-ARCHITECTURE.md](HARNESS-ARCHITECTURE.md) | Harness design |
| [ELEMENT-RESOLUTION.md](ELEMENT-RESOLUTION.md) | Label-to-element resolution |

## Perception and grounding
| Doc | What it covers |
|---|---|
| [PERCEPTION-DESIGN.md](PERCEPTION-DESIGN.md) | Screenshot-default / tree-on-demand hybrid |
| [PEEKABOO-PERCEPTION.md](PEEKABOO-PERCEPTION.md) | Peekaboo research |
| [SCREEN-CONTEXT.md](SCREEN-CONTEXT.md) | Rust capture + VLM client |
| [VLM-SERVER.md](VLM-SERVER.md) | VLM HTTP server |
| [LFM-GROUNDING.md](LFM-GROUNDING.md), [LFM-GROUNDING-REAL.md](LFM-GROUNDING-REAL.md) | Grounding failures — coordinate convention, not blindness |
| [GEMMA-VLM-EVAL.md](GEMMA-VLM-EVAL.md) | Gemma 4 12B — **negative result, NO-GO** |
| [LFM-VLM-EVAL.md](LFM-VLM-EVAL.md), [LFM-SMOKE-TEST.md](LFM-SMOKE-TEST.md) | LFM2.5-VL-3B viability |
| [APPLE-INTELLIGENCE.md](APPLE-INTELLIGENCE.md) | Apple Intelligence evaluation |

## Speech
| Doc | What it covers |
|---|---|
| [REPLY-BRAIN.md](REPLY-BRAIN.md) | Two-brain split; fp4 and MoE ruled out |
| [TTS-TRACK.md](TTS-TRACK.md), [TTS-BAKEOFF.md](TTS-BAKEOFF.md) | TTS provider selection |
| [TTS-HINGLISH.md](TTS-HINGLISH.md) | Code-switch TTS and fine-tuning path |
| [TTS-KOKORO-MEASURED.md](TTS-KOKORO-MEASURED.md) | Kokoro-82M, measured |
| [LILY-EVAL.md](LILY-EVAL.md) | Voice evaluation |

## Planning and ops
| Doc | What it covers |
|---|---|
| [CORPUS-PLAN.md](CORPUS-PLAN.md) | Training corpus plan |
| [BENCHMARK-PLAN.md](BENCHMARK-PLAN.md) | Benchmark methodology |
| [MEMORY-BUDGET.md](MEMORY-BUDGET.md) | Two-tier budget: M5 Pro 48 GB vs M4 16 GB |
| [CLICKY-INTEGRATION.md](CLICKY-INTEGRATION.md) | Clicky integration |
