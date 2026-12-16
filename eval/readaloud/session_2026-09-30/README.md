# Read-aloud session 2026-09-30

A 71-row read-aloud corpus with gold reference text, built from a single live
recording session against `elicitation-script.md`.

## Provenance

- **Audio**: this session was recorded through the live Astro app (not
  `record.py`'s per-row harness — `eval/readaloud/manifest.jsonl` is empty),
  so the app wrote 81 generically-named `handy-<unix_ts>.wav` files to
  `~/Library/Application Support/com.anand.astro/recordings/` between
  2026-09-30 12:12:25 and 12:28:21 local time, with no row bookkeeping.
- **Reference text**: the human's Obsidian vault,
  `~/Desktop/Organized Vault/elicitation-script.md` (read-only, never
  modified) — 71 rows across 6 `lang_set` tables: hi-en (22), gu-en (15),
  hi-gu-en (12), hi (6), gu (6), en (10).

## The 81-vs-71 problem, and how it was resolved

81 recorded clips against 71 script rows is not a 1:1 positional match. The
surplus is retakes (the script says "if you fumble a row, re-record it").
A naive chronological zip would silently mislabel every row after the first
retake, so clips were aligned to rows **by content**, not by position:

1. Every clip was transcribed with the on-device `astro` ASR backend
   (`server/asr/registry.py`, same 4-bit code-switch model the app itself
   uses — no cloud ASR).
2. Each hypothesis was checked by hand against the 71 known reference
   sentences, walking forward in time but allowing a row to consume more
   than one consecutive clip.
3. Where a row had more than one clip, the **last** (most recent) clip was
   kept as the canonical take; every earlier clip for that row is marked
   `superseded`.

The resulting row -> clip mapping is encoded as literal data in
`build_dataset.py` (`ROW_CLIPS`), not re-derived by a similarity heuristic at
build time — a fuzzy matcher could silently drift on a messier future
session, whereas a checked-in mapping is either right or it asserts.

### Count reconciliation

**81 clips = 71 kept rows + 10 superseded retakes + 0 unexplained clips.**

Ten rows had exactly one retake each: `cs_hi_en_008`, `cs_hi_en_019`,
`cs_gu_en_001`, `cs_gu_en_002`, `cs_gu_en_003`, `cs_gu_en_014`, `cs_mix_006`,
`cs_gu_001`, `cs_gu_004`, `cs_gu_005`.

### Checkpoints used to sanity-check the mapping

- **En-block-is-last anchor**: clips 72-81 (the last 10, chronologically)
  map 1:1 to `cs_en_001`..`cs_en_010` in order, with zero retakes — exactly
  as the human described.
- **The 12:20-12:23 recording gap**: falls between clip #46
  (`handy-1790785252.wav`, 12:20:52 — aligned to `cs_mix_002`) and clip #47
  (`handy-1790785383.wav`, 12:23:03 — aligned to `cs_mix_004`). **The gap
  sits right after `cs_mix_002`, before `cs_mix_004`.**

### Anomaly found (not a retake): script-order deviation

Content-based matching — rather than a rigid forward walk — caught that
**`cs_mix_002` and `cs_mix_003` were read out of the script's printed
order**: clip #45's speech matches `cs_mix_003`'s reference text, and clip
#46's matches `cs_mix_002`'s. The human read `mix_001 -> mix_003 -> mix_002
-> mix_004`, not `001 -> 002 -> 003 -> 004`. This resolves cleanly (no
unexplained or ambiguous clips result from it) but is flagged here because a
naive assumption of strict script order would have mislabeled these two
rows.

## Rows that could not be confidently aligned

**None.** All 71 rows were aligned with high confidence from ASR hypothesis
content alone; no row required human ear-verification. (A few retake pairs —
`cs_gu_en_003`, `cs_gu_en_014`, `cs_mix_006`, `cs_gu_005` — have two
audibly-similar-quality takes where *which one sounds better* isn't obvious
from text alone, but the task's explicit tie-break rule — always keep the
temporally-last take — removes any real ambiguity from the output.)

## Files

- `dataset.jsonl` — 71 rows, one per script row. Fields: `id`, `lang_set`,
  `wav` (repo-relative path to the kept take), `text_native`,
  `text_romanized` (for the `en` lang_set, the script's single `text` column
  is carried into both), `probes`, `duration_s`, `recorded_at` (UTC ISO 8601,
  derived from the source clip's Unix-timestamp filename), `source_clip`
  (original `handy-*.wav` filename, for traceability), `alignment_confidence`.
- `superseded.jsonl` — 10 rows, the earlier (discarded-as-canonical, but
  never deleted) take of each retake pair. Same fields plus `superseded:
  true` and `superseded_by` (the kept take's filename). No audio was
  silently discarded — every one of the 81 source clips is copied into
  `audio/` and referenced by exactly one dataset or superseded row.
- `audio/` — all 81 clips, **copied** (never moved/renamed in place) from
  the live, read-only recordings directory, renamed to `<row_id>.wav` (kept
  take) or `<row_id>.superseded_take<N>.wav` (earlier takes).
- `build_dataset.py` — the build script; reuses
  `eval/readaloud/elicitation_script.py`'s `read_prompts()` as the one parser
  for the reference script, rather than re-parsing it.

## Gate E1 exemption

**Still holds.** Gate E1 exists to require hand-transcription for corpora
where the reference text is produced *after* the audio (dictation-style
sets). Here the reference text (`elicitation-script.md`) existed before any
clip was recorded; alignment only determines *which* pre-existing reference
sentence a given clip corresponds to — it introduces no new hand-transcribed
text and no post-hoc labeling of content. This set remains usable as gold
without further human transcription work.

Per task boundaries, **no WER/CER was computed or reported here** — this
README only documents how the corpus was assembled.
