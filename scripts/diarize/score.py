"""Score the app's --diarize-file reports against make_calls.py's known turns.

Usage: python -I score.py <calls-dir> <reports-dir>

For every <name>.truth.json in <calls-dir> it reads <reports-dir>/<name>.json (the app's output)
and prints, per run (offline, live-low, live-high), a diarization error rate over 10 ms frames
with a 250 ms collar around each true turn edge: missed speech, false alarm and speaker
confusion, under the best one-to-one mapping of found speakers to true ones, and the true turns
whose most-heard speaker is right (what labelling a meeting block needs). Live runs are
scored up to the audio their final turns covered. "others" is the baseline the app has without
diarization: every turn labelled as one speaker. Aggregates only.
"""

import itertools
import json
import sys
from pathlib import Path

FRAME_MS = 10
COLLAR_MS = 250


def frames(turns, length):
    out = [set() for _ in range(length)]
    for t in turns:
        for i in range(t["start_ms"] // FRAME_MS, min(length, t["end_ms"] // FRAME_MS)):
            out[i].add(t["speaker"])
    return out


def scored(truth, length):
    keep = [True] * length
    for t in truth["turns"]:
        for edge in (t["start_ms"], t["end_ms"]):
            lo = max(0, (edge - COLLAR_MS) // FRAME_MS)
            for i in range(lo, min(length, (edge + COLLAR_MS) // FRAME_MS)):
                keep[i] = False
    return keep


def errors(ref, hyp, keep):
    """Best mapping of hypothesis speakers to reference ones, then the error counts."""
    ref_ids = sorted({s for f in ref for s in f})
    hyp_ids = sorted({s for f in hyp for s in f})
    overlap = {}
    for r, h, k in zip(ref, hyp, keep):
        if k:
            for a in r:
                for b in h:
                    overlap[(a, b)] = overlap.get((a, b), 0) + 1
    slots = ref_ids + [None] * max(0, len(hyp_ids) - len(ref_ids))
    best = {}
    best_score = -1
    for perm in itertools.permutations(slots, len(hyp_ids)):
        score = sum(overlap.get((r, h), 0) for h, r in zip(hyp_ids, perm) if r is not None)
        if score > best_score:
            best_score, best = score, dict(zip(hyp_ids, perm))
    total = miss = false_alarm = confusion = 0
    for r, h, k in zip(ref, hyp, keep):
        if not k:
            continue
        mapped = {best.get(s) for s in h}
        total += len(r)
        miss += max(0, len(r) - len(h))
        false_alarm += max(0, len(h) - len(r))
        confusion += min(len(r), len(h)) - len(r & mapped)
    return total, miss, false_alarm, confusion, len(hyp_ids), best


def turns_right(truth_turns, hyp, mapping, cut):
    """True turns (ending before the cut) whose most-heard mapped speaker is the right one."""
    right = counted = 0
    for t in truth_turns:
        if t["end_ms"] // FRAME_MS > cut:
            continue
        votes = {}
        for f in hyp[t["start_ms"] // FRAME_MS : t["end_ms"] // FRAME_MS]:
            for h in f:
                votes[mapping.get(h)] = votes.get(mapping.get(h), 0) + 1
        counted += 1
        right += bool(votes) and max(votes, key=votes.get) == t["speaker"]
    return right, counted


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    calls, reports = Path(sys.argv[1]), Path(sys.argv[2])
    sums = {}
    print(f"{'call':8} {'run':9} {'DER%':>6} {'miss':>5} {'FA':>5} {'conf':>5} {'spk':>5} {'turns':>6} "
          f"{'cover%':>6} {'lag ms':>11} {'compute':>8}")
    for truth_path in sorted(calls.glob("*.truth.json")):
        name = truth_path.name.removesuffix(".truth.json")
        truth = json.loads(truth_path.read_text(encoding="utf-8"))
        report_path = reports / f"{name}.json"
        text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
        if not text.strip():
            print(f"{name:8} no report")
            continue
        report = json.loads(text)
        length = truth["audio_ms"] // FRAME_MS
        ref = frames(truth["turns"], length)
        keep = scored(truth, length)
        others = [dict(t, speaker=1) for t in truth["turns"]]
        runs = [("others", others, None, None, None)] + [
            (r["mode"], r["turns"], r.get("covered_ms"), r.get("max_lag_ms"), r["compute_ms"])
            for r in report["runs"]
        ]
        for mode, turns, covered, lag, compute in runs:
            cut = length if covered is None else min(length, covered // FRAME_MS)
            k = [x and i < cut for i, x in enumerate(keep)]
            hyp = frames(turns, length)
            total, miss, fa, conf, found, mapping = errors(ref, hyp, k)
            right, counted = turns_right(truth["turns"], hyp, mapping, cut)
            der = 100 * (miss + fa + conf) / max(total, 1)
            s = sums.setdefault(mode, [0, 0, 0, 0, 0, 0, 0])
            s[5] += right
            s[6] += counted
            for i, v in enumerate((total, miss, fa, conf)):
                s[i] += v
            s[4] += 1
            lag_text = "" if lag is None else f"{lag}"
            compute_text = "" if compute is None else f"{compute / truth['audio_ms']:.2f}x"
            print(f"{name:8} {mode:9} {der:6.1f} {100 * miss / max(total, 1):5.1f} "
                  f"{100 * fa / max(total, 1):5.1f} {100 * conf / max(total, 1):5.1f} "
                  f"{found}/{truth['speakers']:<3} {right:>3}/{counted:<2} {100 * cut / length:6.1f} {lag_text:>11} "
                  f"{compute_text:>8}")
    print("\nall calls (frame-weighted):")
    for mode, (total, miss, fa, conf, n, right, counted) in sums.items():
        print(f"  {mode:9} DER {100 * (miss + fa + conf) / max(total, 1):5.1f}%  "
              f"miss {100 * miss / max(total, 1):4.1f}  FA {100 * fa / max(total, 1):4.1f}  "
              f"confusion {100 * conf / max(total, 1):4.1f}  turns right {right}/{counted}  ({n} calls)")


if __name__ == "__main__":
    main()
