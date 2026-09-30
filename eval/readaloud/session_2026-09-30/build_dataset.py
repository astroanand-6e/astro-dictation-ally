"""Build the 2026-09-30 read-aloud dataset from the 81 raw app recordings.

Unlike `record.py` (which writes one WAV per row, already id-named), this
session was recorded through the live Astro app itself, so the 71-row
elicitation script produced 81 generically-named `handy-<unix_ts>.wav`
clips in `~/Library/Application Support/com.anand.astro/recordings/` — no
per-row bookkeeping, order only implied by filename timestamp.

Alignment method (see README.md for the full writeup): each of the 81 clips
was transcribed with the on-device `astro` ASR backend
(`server/asr/registry.py`) and every hypothesis was checked by hand against
the 71 reference rows (`elicitation_script.read_prompts`, the one parser for
`elicitation-script.md`, reused here rather than re-parsed). The resulting
row -> clip-index mapping below is DATA, not a re-derivable rule — it is not
a straight positional zip (81 != 71) and not a pure forward walk either: one
retake run reordered two adjacent rows relative to the script (see the
`cs_mix_002`/`cs_mix_003` swap note in README.md). Encoding it as a literal
table, verified against total-count and the known en-block-last / 12:20-12:23
gap checkpoints, is more honest than a fuzzy-matching heuristic that could
silently drift on a future, messier session.

`ROW_CLIPS[row_id]` is the row's clip indices in chronological order (1-based,
matching `_session_clips()`'s order); the LAST index is the kept take, every
earlier index is `superseded`.
"""

from __future__ import annotations

import json
import shutil
import sys
import wave
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from elicitation_script import read_prompts  # noqa: E402

SCRIPT_PATH = str(Path.home() / "Desktop/Organized Vault/elicitation-script.md")
RECORDINGS_DIR = Path(
    Path.home() / "Library/Application Support/com.anand.astro/recordings"
)

# Session window: first row's take at 12:12:25, last row's take at 12:28:21
# local time on 2026-09-30 (81 clips; three earlier 12:10:0x clips are a
# different, unrelated session and are excluded).
SESSION_START_TS = 1790784745  # handy-1790784745.wav, 12:12:25
SESSION_END_TS = 1790785701  # handy-1790785701.wav, 12:28:21

# row_id -> chronological clip indices (1-based into _session_clips()).
# Verified: sum(len(v) for v in ROW_CLIPS.values()) == 81 == number of clips;
# len(ROW_CLIPS) == 71 == number of script rows.
ROW_CLIPS: dict[str, list[int]] = {
    # hi-en (clips 1-24)
    "cs_hi_en_001": [1], "cs_hi_en_002": [2], "cs_hi_en_003": [3],
    "cs_hi_en_004": [4], "cs_hi_en_005": [5], "cs_hi_en_006": [6],
    "cs_hi_en_007": [7], "cs_hi_en_008": [8, 9], "cs_hi_en_009": [10],
    "cs_hi_en_010": [11], "cs_hi_en_011": [12], "cs_hi_en_012": [13],
    "cs_hi_en_013": [14], "cs_hi_en_014": [15], "cs_hi_en_015": [16],
    "cs_hi_en_016": [17], "cs_hi_en_017": [18], "cs_hi_en_018": [19],
    "cs_hi_en_019": [20, 21], "cs_hi_en_020": [22], "cs_hi_en_021": [23],
    "cs_hi_en_022": [24],
    # gu-en (clips 25-43)
    "cs_gu_en_001": [25, 26], "cs_gu_en_002": [27, 28],
    "cs_gu_en_003": [29, 30], "cs_gu_en_004": [31], "cs_gu_en_005": [32],
    "cs_gu_en_006": [33], "cs_gu_en_007": [34], "cs_gu_en_008": [35],
    "cs_gu_en_009": [36], "cs_gu_en_010": [37], "cs_gu_en_011": [38],
    "cs_gu_en_012": [39], "cs_gu_en_013": [40], "cs_gu_en_014": [41, 42],
    "cs_gu_en_015": [43],
    # hi-gu-en (clips 44-56) -- NOTE: cs_mix_002/cs_mix_003 were read out of
    # script order (003 before 002); clip index, not script position, is what
    # anchors each row here. See README.md.
    "cs_mix_001": [44], "cs_mix_003": [45], "cs_mix_002": [46],
    "cs_mix_004": [47], "cs_mix_005": [48], "cs_mix_006": [49, 50],
    "cs_mix_007": [51], "cs_mix_008": [52], "cs_mix_009": [53],
    "cs_mix_010": [54], "cs_mix_011": [55], "cs_mix_012": [56],
    # hi (clips 57-62)
    "cs_hi_001": [57], "cs_hi_002": [58], "cs_hi_003": [59],
    "cs_hi_004": [60], "cs_hi_005": [61], "cs_hi_006": [62],
    # gu (clips 63-71)
    "cs_gu_001": [63, 64], "cs_gu_002": [65], "cs_gu_003": [66],
    "cs_gu_004": [67, 68], "cs_gu_005": [69, 70], "cs_gu_006": [71],
    # en (clips 72-81)
    "cs_en_001": [72], "cs_en_002": [73], "cs_en_003": [74],
    "cs_en_004": [75], "cs_en_005": [76], "cs_en_006": [77],
    "cs_en_007": [78], "cs_en_008": [79], "cs_en_009": [80],
    "cs_en_010": [81],
}


def _session_clips() -> list[Path]:
    """The 81 session WAVs, chronological, 1-indexed to match ROW_CLIPS."""
    all_wavs = sorted(
        RECORDINGS_DIR.glob("handy-*.wav"),
        key=lambda p: int(p.stem.removeprefix("handy-")),
    )
    session = [
        p for p in all_wavs
        if SESSION_START_TS <= int(p.stem.removeprefix("handy-")) <= SESSION_END_TS
    ]
    return session


def _wav_duration_s(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return round(wf.getnframes() / wf.getframerate(), 3)


def build(out_dir: Path) -> None:
    prompts = {p.id: p for p in read_prompts(SCRIPT_PATH)}
    assert set(prompts) == set(ROW_CLIPS), (
        f"ROW_CLIPS / script id mismatch: "
        f"missing={set(prompts) - set(ROW_CLIPS)} "
        f"extra={set(ROW_CLIPS) - set(prompts)}"
    )

    clips = _session_clips()
    assert len(clips) == 81, f"expected 81 session clips, found {len(clips)}"
    total_refs = sum(len(v) for v in ROW_CLIPS.values())
    assert total_refs == 81, f"ROW_CLIPS references {total_refs} clips, not 81"

    audio_dir = out_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    dataset_rows: list[dict] = []
    superseded_rows: list[dict] = []

    for row_id, indices in ROW_CLIPS.items():
        p = prompts[row_id]
        if p.native is not None:
            text_native, text_romanized = p.native, p.reference
        else:  # `en` lang_set: single `text` column, carried into both
            text_native, text_romanized = p.reference, p.reference

        for order, idx in enumerate(indices):
            is_kept = order == len(indices) - 1
            src = clips[idx - 1]
            dur = _wav_duration_s(src)
            recorded_at = datetime.fromtimestamp(
                int(src.stem.removeprefix("handy-")), tz=timezone.utc
            ).isoformat()

            if is_kept:
                dst_name = f"{row_id}.wav"
            else:
                dst_name = f"{row_id}.superseded_take{order + 1}.wav"
            dst = audio_dir / dst_name
            shutil.copy2(src, dst)

            row = {
                "id": row_id,
                "lang_set": p.lang_set,
                "wav": f"eval/readaloud/session_2026-09-30/audio/{dst_name}",
                "text_native": text_native,
                "text_romanized": text_romanized,
                "probes": p.probes,
                "duration_s": dur,
                "recorded_at": recorded_at,
                "source_clip": src.name,
                "alignment_confidence": "high",
            }
            if is_kept:
                dataset_rows.append(row)
            else:
                row["superseded"] = True
                row["superseded_by"] = f"{row_id}.wav"
                superseded_rows.append(row)

    (out_dir / "dataset.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in dataset_rows) + "\n"
    )
    (out_dir / "superseded.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in superseded_rows) + "\n"
    )
    print(f"wrote {len(dataset_rows)} dataset rows, {len(superseded_rows)} superseded rows")
    print(f"audio copied to {audio_dir}")


if __name__ == "__main__":
    build(HERE)
