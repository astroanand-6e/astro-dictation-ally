# Roadmap

Tracked as GitHub milestones; this file is the durable summary. Work is
numbered `T-0xx` continuing the existing series (currently through T-092).

## Now — M1: Dictation quality (target: demo-ready)
The core claim has to hold before anything else matters.
- [ ] E1 hand-transcription of the 27-clip disagreement set → ground truth
- [ ] Lock the orthography policy; publish code-switch WER for all 5 backends
- [ ] Hinglish/Gujlish reply-brain selection (T-091 survey → one candidate)

## Next — M2: Computer use past the grounding wall
Grounding is the known blocker: 32% in-box, 0% on small targets (T-064).
- [ ] Close the coordinate-convention gap (T-057) and re-measure
- [ ] Decide the brain after Gemma 4 12B's NO-GO (T-069/T-071)
- [ ] Confirmation gate UX for destructive actions

## Later — M3: Distribution
- [ ] Signed, notarized build; stable TCC grants across updates
- [ ] Second-Mac install verified from the runbook
- [ ] 16 GB tier fits within the memory budget (T-053)

## Milestone — YC expo demo, 2026-08-15
On-device Hinglish + Gujlish dictation, no fine-tune, 1.7B + romanizer.
Everything in M1 is a hard dependency.

## Non-goals
- Cloud inference of any kind
- Windows or Linux support before macOS is solid
- Fine-tuning before the eval harness can detect a regression
