"""Transcribe every clip with an onnx-asr model; writes results/<name>.jsonl."""
import glob, json, os, sys, time
import numpy as np, soundfile as sf, onnx_asr
name = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
# Clips, downloads and results stay in the ignored runtime folder.
work = os.environ.get("ASR_COMPARE_DIR") or os.path.join(here, "..", "..", "runtime", "asr-compare")
clips = sorted(glob.glob(f"{work}/tts/*.wav")) + sorted(glob.glob(f"{work}/../../private-tests/english/e0*.wav")) \
    + sorted(glob.glob(f"{work}/../desktop/Data/recordings/*.wav"))
t = time.time()
m = onnx_asr.load_model(name, quantization="int8")
load_ms = int((time.time() - t) * 1000)
kw = {"language": "en"} if "canary" in name else {}
with open(f"{work}/results/{name}.jsonl", "w", encoding="utf-8") as out:
    for f in clips:
        audio, sr = sf.read(f, dtype="float32")
        if audio.ndim > 1: audio = audio.mean(axis=1)
        t = time.time()
        text = m.recognize(audio, sample_rate=sr, **kw)
        ms = int((time.time() - t) * 1000)
        out.write(json.dumps({"file": os.path.basename(f), "r": {"text": text, "best_ms": ms,
                  "audio_secs": len(audio) / sr, "load_ms": load_ms}}) + "\n")
print(name, "done", load_ms)
