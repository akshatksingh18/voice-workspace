"""Runs the app over the messy-speech clips and compares its text with messy.txt.

Usage: check_messy.py [--list=corrections] <app-dir> [previous.jsonl]. Clips come from make-tts.ps1
-List messy.txt -Sub messy; --list=<name> takes <name>.txt and the clips in <name> instead.
Synthetic speech only, so the texts are printed. Writes each clip's result to
<app-dir>-<list>.jsonl in the work folder (the file, text and app result per clip, as
cleanup_bench.py and cleanup_gate.py read); with a previous file, prints only the
clips whose text changed. Expected text uses a literal \\n for a line break, and " || " between
accepted alternatives.
"""
import glob, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
work = os.path.abspath(os.environ.get("ASR_COMPARE_DIR") or os.path.join(here, "..", "..", "runtime", "asr-compare"))
args = [a for a in sys.argv[1:] if not a.startswith("--list=")]
clips = next((a[7:] for a in sys.argv[1:] if a.startswith("--list=")), "messy")
expected = {}
for line in open(os.path.join(here, f"{clips}.txt"), encoding="utf-8"):
    parts = line.rstrip("\n").split("\t")
    if len(parts) == 3 and not parts[0].startswith("#"):
        expected[parts[0]] = [alt.strip().replace("\\n", "\n") for alt in parts[2].split(" || ")]
app = os.path.abspath(args[0])
previous = {}
if len(args) > 1:
    for line in open(args[1], encoding="utf-8"):
        row = json.loads(line)
        previous[row["file"]] = row["text"] if "text" in row else (row.get("r") or {}).get("text")
out_path = os.path.join(work, f"{os.path.basename(app)}-{clips}.jsonl")
passed = total = 0
with open(out_path, "w", encoding="utf-8") as out_file:
    for wav in sorted(glob.glob(os.path.join(work, clips, "*.wav"))):
        name = os.path.basename(wav)
        out = subprocess.run([os.path.join(app, "voice-workspace.exe"), "--transcribe-file", wav, "--json"],
                             cwd=app, capture_output=True, text=True, encoding="utf-8", timeout=300).stdout
        lines = out.strip().splitlines()
        result = json.loads(lines[-1]) if lines else None
        text = (result or {}).get("text", "")
        out_file.write(json.dumps({"file": name, "text": text, "r": result}) + "\n")
        ok = text in expected.get(name.split("-")[0], [])
        passed += ok; total += 1
        if not previous or previous.get(name) != text:
            print(f"{'ok  ' if ok else 'MISS'} {name}: {text!r}")
print(f"{passed}/{total} exact; results in {out_path}")
