"""Build synthetic multi-voice calls with known speaker turns for the diarization check.

Usage: python -I make_calls.py <tts-dir> <out-dir>

<tts-dir> holds the clips from ../asr-compare/make-tts.ps1 (<ID>-<Voice>.wav, 16 kHz mono 16-bit,
voiced with four Windows voices). Each call is written as <name>.wav with <name>.truth.json
(speaker turns in ms). Synthetic speech only; prints counts and durations, never text.
"""

import array
import json
import random
import sys
import wave
from pathlib import Path

RATE = 16_000
FRAME = RATE // 100  # 10 ms

# name: (voices, turns, gap range in ms, overlap chance, overlap ms)
CALLS = {
    "two-mf": (["David", "Zira"], 16, (250, 900), 0.0, 0),
    "two-ff": (["Zira", "Hortense"], 16, (250, 900), 0.0, 0),
    "three": (["David", "Zira", "Helena"], 18, (250, 900), 0.0, 0),
    "four": (["David", "Zira", "Helena", "Hortense"], 20, (250, 900), 0.0, 0),
    "quick": (["David", "Zira", "Helena"], 24, (80, 300), 0.25, 350),
}


def silence(ms):
    return array.array("h", [0]) * (ms * RATE // 1000)


def read(path):
    with wave.open(str(path), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
            sys.exit(f"{path.name}: expected 16 kHz mono 16-bit")
        pcm = array.array("h", w.readframes(w.getnframes()))
    return trim(pcm)


def trim(pcm, floor=300):
    """Drop the voice's leading and trailing silence (10 ms frames under the floor)."""
    loud = [
        i
        for i in range(0, len(pcm) - FRAME + 1, FRAME)
        if max(abs(s) for s in pcm[i : i + FRAME]) > floor
    ]
    if not loud:
        return array.array("h")
    return pcm[loud[0] : loud[-1] + FRAME]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tts, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    clips = {}
    for path in sorted(tts.glob("*.wav")):
        clip_id, voice = path.stem.rsplit("-", 1)
        clips.setdefault(voice, {})[clip_id] = read(path)
    rng = random.Random(90)
    for name, (voices, count, gaps, overlap_chance, overlap_ms) in CALLS.items():
        missing = [v for v in voices if v not in clips]
        if missing:
            sys.exit(f"no clips for {missing}")
        pools = {v: rng.sample(sorted(clips[v]), len(clips[v])) for v in voices}
        mix = silence(500)  # lead-in
        turns, last, cursor = [], None, len(mix)
        for _ in range(count):
            speaker = rng.choice([v for v in voices if v != last])
            pieces = [pools[speaker].pop() for _ in range(rng.choice([1, 1, 2]))]
            speech = array.array("h")
            for k, clip_id in enumerate(pieces):
                if k:
                    speech.extend(silence(200))  # a pause within a turn
                speech.extend(clips[speaker][clip_id])
            if last is not None and rng.random() < overlap_chance:
                start = max(0, cursor - overlap_ms * RATE // 1000)
            elif last is not None:
                start = cursor + rng.randint(*gaps) * RATE // 1000
            else:
                start = cursor
            end = start + len(speech)
            if end > len(mix):
                mix.extend(array.array("h", [0]) * (end - len(mix)))
            for i, s in enumerate(speech):
                mix[start + i] = max(-32768, min(32767, mix[start + i] + s))
            turns.append(
                {
                    "speaker": voices.index(speaker) + 1,
                    "start_ms": start * 1000 // RATE,
                    "end_ms": end * 1000 // RATE,
                }
            )
            last, cursor = speaker, max(cursor, end)
        mix.extend(silence(500))  # tail
        with wave.open(str(out / f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(mix.tobytes())
        truth = {"audio_ms": len(mix) * 1000 // RATE, "speakers": len(voices), "turns": turns}
        (out / f"{name}.truth.json").write_text(json.dumps(truth, indent=1), encoding="utf-8")
        print(f"{name}: {len(voices)} voices, {len(turns)} turns, {truth['audio_ms'] / 1000:.1f} s")


if __name__ == "__main__":
    main()
