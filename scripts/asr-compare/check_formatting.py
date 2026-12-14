"""Runs the app over the spoken-formatting clips and compares its text with formatting.txt.

Usage: check_formatting.py <app-dir>. Clips come from make-tts.ps1 -List formatting.txt -Sub fmt.
Synthetic speech only, so the texts are printed. Expected text uses a literal \\n for a line
break, and " || " between accepted alternatives.
"""
import glob, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
work = os.environ.get("ASR_COMPARE_DIR") or os.path.join(here, "..", "..", "runtime", "asr-compare")
expected = {}
for line in open(os.path.join(here, "formatting.txt"), encoding="utf-8"):
    fid, _spoken, want = line.rstrip("\n").split("\t")
    expected[fid] = [alt.replace("\\n", "\n") for alt in want.split(" || ")]
app = os.path.abspath(sys.argv[1])
passed = total = 0
for wav in sorted(glob.glob(os.path.join(work, "fmt", "*.wav"))):
    fid = os.path.basename(wav).split("-")[0]
    out = subprocess.run([os.path.join(app, "voice-workspace.exe"), "--transcribe-file", wav, "--json"],
                         cwd=app, capture_output=True, text=True, encoding="utf-8", timeout=300).stdout
    text = json.loads(out.strip().splitlines()[-1])["text"]
    ok = text in expected[fid]
    passed += ok; total += 1
    print(f"{'ok  ' if ok else 'MISS'} {os.path.basename(wav)}: {text!r}")
print(f"{passed}/{total} as expected")
