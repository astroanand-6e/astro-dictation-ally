# ASR-NEXT: streaming encoder + small understanding-capable decoder — architecture decision

Human's sketch, verbatim: "a new astro model with sam audio and qwen-3 or nemotron like
streaming architecture with a lil and enough decoder base maybe if it can even understand
a bit." Read as: a streaming audio encoder feeding a **small LLM decoder**, sized so it can
do a little language understanding beyond pure transcription (not just emit tokens).

This is a decision document only. Nothing was trained, no multi-GB weights were
downloaded, no WER was computed, per the task's boundaries. `docs/HARNESS-PLAN.md` does
not exist in this repo — not read because there is nothing to read.

## 1. What exists — verified today (2026-11-01)

| Name in the sketch | Verdict | What it actually is | Source |
|---|---|---|---|
| **"SAM audio" (Meta)** | **EXISTS, but is not an ASR encoder** | Meta shipped **SAM Audio** 2025-12-16: a sound **source-separation / segmentation** model (isolate a sound from a mix via text/click/time prompts). Encoder is **PE-AV** (Perception Encoder Audiovisual, built on Meta's Perception Encoder vision model extended to audio); the separation head is a flow-matching diffusion transformer. It does not transcribe speech and has no text decoder at all. Weights and code are public (Apache-licensed PE family; SAM Audio itself check license on release before reuse). | [Meta AI blog](https://ai.meta.com/blog/sam-audio/), [arXiv 2512.18099](https://arxiv.org/pdf/2512.18099) |
| **Qwen3-ASR** | **EXISTS** | A real streaming-capable encoder+small-LLM-decoder ASR family: **AuT audio encoder** (12.5 Hz token rate, dynamic flash-attention windows 1s–8s, so it can run chunked/streaming or offline from the same checkpoint) feeding a **Qwen3 decoder** (0.6B and 1.7B variants) through a learned projector. TTFT as low as ~92ms is reported for the 0.6B variant. Apache-2.0. Covers 52 languages/dialects for ASR, "finely" tunes 30 of them (Hindi reported among the 30 by third-party summaries, not independently confirmed against the primary model card); **Gujarati coverage not found anywhere, treat as unsupported until checked**. | [arXiv 2601.21337 (Qwen3-ASR Technical Report)](https://arxiv.org/html/2601.21337) |
| **NVIDIA Nemotron streaming ASR** | **EXISTS, genuinely streams, but has no LLM decoder** | `nvidia/nemotron-3.5-asr-streaming-0.6b` is the multilingual (40 locale) extension of the English-only `nvidia/nemotron-speech-streaming-en-0.6b`. Built on the same **FastConformer** encoder lineage as Parakeet/Canary (NVIDIA's own docs: "different names reflect release branding, not architectural differences"). Genuinely streams via configurable chunk sizes (80/160/560/1120ms) — this is real partial-text streaming, not chunked-offline pretending. Decoder is an RNNT/TDT head, **not a language model** — it transcribes, it does not "understand." Hindi (hi-IN) is in the 19-locale "transcription-ready" tier; **Gujarati not found in any tier list located in this pass**. License reported as **OpenMDW-1.1** by secondary sources, not confirmed on NVIDIA's own card — verify before committing to it commercially. | [NeMo ASR checkpoints docs](https://docs.nvidia.com/nemo/speech/3.0.0/asr/asr_checkpoints.html), [community wiki summary](https://brent-newsom-nvidia.github.io/AIPS-Boom/wiki/Nemotron-ASR-Streaming) |
| Parakeet / Canary (NVIDIA) | EXISTS, same family as above | Same FastConformer encoder as Nemotron Speech; Canary adds chunked/streaming inference per NeMo's featured-models page. No LLM decoder on the public checkpoints. | NeMo docs |

**Verdict on the premise:** "SAM audio" is the wrong building block — it is a sound-editing
model with no speech or text decoder, not an ASR encoder. The two architectures that
actually match "streaming encoder + small LM decoder" are **Qwen3-ASR** (AuT encoder +
Qwen3 decoder, already real) and, as a decoder-less contrast case, **Nemotron/Parakeet**
(FastConformer encoder + RNNT head, no understanding). The human's instinct about Nemotron
and Qwen3 streaming shapes is correct; the instinct about SAM audio is not.

**What is already sitting in this machine's HF cache** (`~/.cache/huggingface/hub`, checked
by directory listing only, sizes not opened): `handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`,
`handy-computer/Qwen3-ASR-0.6B-gguf`, `handy-computer/parakeet-tdt-1.1b-gguf`,
`handy-computer/cohere-transcribe-03-2026-gguf`. Astro's own `src-tauri/src/managers/model.rs`
`EngineType` enum already lists `Parakeet`, `Canary`, and documents `TranscribeCpp` as
covering "Whisper, Parakeet, Voxtral, Qwen3-ASR, Nemotron, …" via GGUF through
`transcribe-cpp` (llama.cpp's Metal backend) — i.e. **both Qwen3-ASR and Nemotron streaming
are already wired into Astro's existing engine catalog as GGUF options**, separate from the
MLX path the current `astro-codeswitch` (Gemma E4B 4-bit) backend uses. This is new, and
changes the shape of the project: it is not "go find and integrate a model," it is
"evaluate and possibly promote a catalog entry that already loads."

Also cached: an unrelated 35B Qwen3.6 MoE text model and a 26B Gemma MoE (both from prior
reply-brain/CUA-brain research, not ASR candidates) — ignored here as out of scope.

## 2. Candidates, compared

| | Qwen3-ASR-0.6B | Qwen3-ASR-1.7B | Nemotron-3.5-ASR-Streaming-0.6B | Current incumbent: Gemma-E4B 4-bit (astro-codeswitch) |
|---|---|---|---|---|
| Params | 0.6B (AuT encoder + Qwen3-0.6B decoder) | 1.7B (AuT encoder + Qwen3-1.7B decoder) | 0.6B (FastConformer encoder + RNNT/TDT head) | ~4.5–8B effective (E4B naming), 5.18 GB resident today |
| License | Apache-2.0 (commercial OK) | Apache-2.0 (commercial OK) | OpenMDW-1.1, **unconfirmed on primary card** | N/A — unpublished local quant (wispr-local), not reproducible/redistributable |
| Genuinely streams? | Yes — chunked via 1–8s flash-attention windows, same checkpoint serves streaming or offline, ~92ms TTFT reported | Yes, same mechanism, larger model | Yes — real partial-text streaming, 80ms–1120ms configurable chunks, this is the family's whole design point | **No** — current Astro ASR server is offline/batch (`HTTP /transcribe`, whole-utterance POST), confirmed in HANDOFF.md |
| Has an LM decoder ("a little understanding")? | **Yes** — decoder is an actual Qwen3 LLM, not a CTC/RNNT head | Yes, bigger | **No** — RNNT/TDT head, transcription only | Yes (it's a full Gemma LLM used as an ASR decoder already) |
| MLX / Metal on Apple Silicon | **No MLX conversion found**; runs via GGUF through `transcribe-cpp` (llama.cpp, Metal backend) — already in Astro's `EngineType::TranscribeCpp` catalog, already GGUF-cached locally | Not cached locally; same GGUF/transcribe-cpp path presumed available, not verified | Same — GGUF via `transcribe-cpp`, already cached locally as `handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf` | MLX native, via a separate Python HTTP server (not transcribe-cpp) |
| 4-bit memory footprint | ~0.3–0.4 GB (rough: 0.6B params × ~0.5–0.6 B/param at Q4, not measured) | ~0.9–1.1 GB (same scaling, not measured) | ~0.3–0.4 GB (not measured) | 5.18 GB (measured, `docs/CUA-BRAIN.md` §4) |
| Hindi/Gujarati/code-switch finetune path | Base model covers Hindi (30-language "fine" tier, third-party-reported); **community Hinglish finetunes already exist** for the architecturally-equivalent Nemotron family (see next column) — the same LoRA pattern transfers directly, since Qwen3-ASR's decoder is a standard Qwen3 LM; Gujarati unconfirmed | Same, larger | **Hindi covered** (hi-IN, 19-locale "transcription-ready" tier); **community Hinglish finetunes exist today** — `smajji/nemotron-hinglish-v1`, `addyo07/nemotron-3.5-0.6b-hinglish` — proof this architecture is finetunable by individuals on their own hardware; Gujarati not found in any locale tier located | Already finetuned by the human (`astroanand/astro-code-switch`) for exactly this: Hindi/Gujarati/English code-switch |

Not carried forward as a 4th candidate: Moonshine streaming (already cached, English-only,
no code-switch path, no LM decoder — same "no understanding" gap as Nemotron, with a worse
language story); SAM Audio (ruled out in §1, wrong model class entirely); Qwen3-Omni full
multimodal stack (too large for the memory budget below, not needed when Qwen3-ASR already
isolates the speech-to-text path).

## 3. Recommendation

**Prototype Qwen3-ASR-0.6B as the new Astro ASR backbone, finetuned on the existing
code-switch data, before building anything bespoke.**

**Single reason it wins:** it is the only candidate that is simultaneously (a) genuinely
streaming, (b) backed by a real LLM decoder capable of more than transcription, (c) Apache-2.0
(no license risk, unlike Nemotron's unconfirmed OpenMDW-1.1 or the current incumbent's
unpublished/unreproducible quant), and (d) already present in Astro's own engine catalog and
local HF cache — this is evaluation work, not integration work, because `transcribe-cpp`
already knows how to load it.

**Single biggest risk:** Gujarati coverage is unconfirmed for Qwen3-ASR's base pretraining.
If the base model has effectively zero Gujarati exposure, finetuning has to teach it a
language from a much smaller prior than Hindi — that is a materially harder and slower
finetune than adapting a model that already speaks the language passably, and could cost
more data/compute than the "cheap experiment" framing below assumes. This has to be checked
before committing days of finetuning time to it.

This recommendation explicitly does **not** resolve whether the decoder's "understanding"
is actually useful for Astro's product (pure dictation does not need an LLM to understand
anything, it needs it to transcribe correctly) — that is a product question for the human,
not an architecture question this doc can answer. The understanding capability is a
byproduct of Qwen3-ASR's design, not something this doc justifies needing.

## 4. What it would take to train it

- **Data already in hand:** `astroanand/astro-code-switch` (the human's existing Gemma-E4B
  finetune, same domain) and the 71-row read-aloud gold set at
  `eval/readaloud/session_2026-09-30/` (E1-exempt, reference text pre-dates audio — usable
  for eval, not enough rows alone to finetune a new model from scratch). 631 clips from the
  original corpus (2026-08-11..2026-09-01) exist but were transcribed by the current
  incumbent, not hand-verified — using them as finetune targets risks training the new model
  to imitate the old model's errors rather than ground truth, since Gate E1 (hand
  transcription of the 27-clip disagreement set) is still unresolved per `ROADMAP.md`. This
  is the same open blocker that already stood in front of the human's finetuning pivot
  (god's memory, 2026-09-30 entry); it applies here too, not newly.
- **GPU hours:** LoRA-finetuning a 0.6B model on a few hundred to low-thousands of utterances
  is small by LLM standards — community Hinglish finetunes of the architecturally-equivalent
  Nemotron-3.5-0.6B exist and were plausibly done on a single consumer GPU or even Apple
  Silicon via MLX/PyTorch-MPS, though neither finetune's actual compute budget was published
  anywhere found in this pass. No hour figure can be stated with a source; treat "a few GPU-
  hours on a single card, likely feasible on the M5 Pro dev machine itself" as an estimate,
  not a citation.
- **Does the human's hardware suffice?** Yes for finetuning a 0.6B model — this is far
  smaller than the 12B-class VLM finetuning questions elsewhere in this repo's docs. The
  M5 Pro (48GB) in `docs/MEMORY-BUDGET.md` Tier A has no difficulty here; even Tier B's 16GB
  M4 should manage a 0.6B LoRA finetune, though no document in this repo has measured
  fine-tuning (as opposed to inference) memory on either machine.
- **Must he rent compute?** Likely not for this model size. Renting would only become
  relevant if the recommendation were the 1.7B variant with a large from-scratch data need,
  or if Gujarati turns out to require pretraining-scale data rather than a LoRA adapter.
- **Scope honesty:** evaluating whether Qwen3-ASR-0.6B's base Hindi/Gujarati/code-switch
  quality is even usable as a starting point, then LoRA-finetuning and re-evaluating against
  the 71-row gold set, is realistically **a multi-day to two-week project for one person**,
  not a weekend, once you count: wiring it into `transcribe-cpp`'s existing GGUF path (likely
  small, the engine type already exists), building/adapting a LoRA finetune script for this
  architecture (new work — `server/finetune/finetune_astro.py` currently targets the Gemma
  LoRA shape, not Qwen3-ASR's encoder+decoder split), and re-running eval. It is not a
  months-long pretraining project, because no part of this recommendation proposes training
  an encoder or a decoder from scratch — both already exist, trained, and licensed for
  commercial use.

## 5. Cheapest experiment under 1 hour that would falsify the recommendation

Load `handy-computer/Qwen3-ASR-0.6B-gguf` (already in the local HF cache — no download
needed) through Astro's existing `transcribe-cpp` engine (already supports it per
`model.rs`'s `EngineType::TranscribeCpp` doc comment) and run it, **zero finetuning**, against
10–15 hand-picked Hindi/Gujarati/English code-switch clips from the existing 631-clip corpus
or the 71-row read-aloud set. Listen to the output by eye/ear the way `REPLY-BRAIN.md`'s
own cheapest-experiment pattern does (no schema, no server, no WER computation — this task
is explicitly barred from computing WER).

- **If the base model's Gujarati output is gibberish or silently drops to English/Hindi**,
  the biggest risk in §3 is confirmed immediately and the recommendation should be
  downgraded to "Hindi/English only, keep Gemma-E4B for Gujarati" before any finetuning time
  is spent.
- **If the base model's code-switch behavior is reasonable even unfinetuned**, that is a far
  stronger signal than anything in this document, because it would mean the 0.3–0.4GB model
  is already in the neighborhood of the 5.18GB incumbent's quality before any training —
  which is the whole bet this recommendation is making.

This experiment needs no GPU rental, no new code beyond pointing the existing engine at the
existing cached file, and directly tests the one assumption (Gujarati coverage) this entire
recommendation rests on.

## References

- Meta SAM Audio: [ai.meta.com/blog/sam-audio](https://ai.meta.com/blog/sam-audio/), [arXiv 2512.18099](https://arxiv.org/pdf/2512.18099) — accessed 2026-11-01.
- Qwen3-ASR Technical Report: [arXiv 2601.21337](https://arxiv.org/html/2601.21337) — accessed 2026-11-01.
- NVIDIA Nemotron/FastConformer family: [NeMo ASR checkpoints, 3.0.0](https://docs.nvidia.com/nemo/speech/3.0.0/asr/asr_checkpoints.html), [NeMo featured models](https://docs.nvidia.com/nemo/speech/nightly/asr/featured_models.html) — accessed 2026-11-01.
- Community Hinglish Nemotron finetunes (proof of finetunability, not a quality claim): `smajji/nemotron-hinglish-v1`, `addyo07/nemotron-3.5-0.6b-hinglish` on Hugging Face — accessed 2026-11-01.
- `docs/MEMORY-BUDGET.md` (resident-memory figures for the two hardware tiers, used as-is, not re-derived).
- `docs/ROADMAP.md` (Gate E1 hand-transcription status, still open).
- `src-tauri/src/managers/model.rs` `EngineType` enum and its doc comment (confirms Qwen3-ASR and Nemotron are already catalog-known to `transcribe-cpp`).
- Local HF cache listing, `~/.cache/huggingface/hub` (confirms which GGUF files are already downloaded) — directory names only, file contents not opened.
- `docs/REPLY-BRAIN.md` §3 (separate decision, text-only reply generation — cited for its decoder-candidate survey pattern and cheapest-experiment methodology, reused here; not itself about ASR).
- god's memory.md, 2026-09-30 entries (finetuning pivot context, Gate E1 blocker, read-aloud dataset provenance).
- Phyllis's memory.md (`worker-readaloud-dataset`) (read-aloud dataset construction details, Gate E1 exemption rationale).
