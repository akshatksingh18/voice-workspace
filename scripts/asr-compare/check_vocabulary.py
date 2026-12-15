"""Runs the app over the Custom Words clips and counts which terms it writes.

Usage: check_vocabulary.py <app-dir>. Clips come from make-tts.ps1 -List vocabulary.txt -Sub vocab.
The app dir's own settings decide the Custom Words (use a bench copy listing every term of
vocabulary.txt, or none). V clips must write each listed term (case-sensitive word); C clips are
controls that must not. Synthetic speech only, so the texts are printed.
"""
import glob, json, os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
work = os.environ.get("ASR_COMPARE_DIR") or os.path.join(here, "..", "..", "runtime", "asr-compare")
rows = {}
for line in open(os.path.join(here, "vocabulary.txt"), encoding="utf-8"):
    vid, _spoken, want, avoid = line.rstrip("\n").split("\t")
    rows[vid] = ([w for w in want.split(",") if w], [w for w in avoid.split(",") if w])
app = os.path.abspath(sys.argv[1])
has = lambda text, term: re.search(r"\b" + re.escape(term) + r"\b", text) is not None
hits = terms = clean = controls = 0
for wav in sorted(glob.glob(os.path.join(work, "vocab", "*.wav"))):
    vid = os.path.basename(wav).split("-")[0]
    out = subprocess.run([os.path.join(app, "voice-workspace.exe"), "--transcribe-file", wav, "--json"],
                         cwd=app, capture_output=True, text=True, encoding="utf-8", timeout=300).stdout
    text = json.loads(out.strip().splitlines()[-1])["text"]
    want, avoid = rows[vid]
    got = sum(has(text, w) for w in want)
    hits += got; terms += len(want)
    if avoid:
        ok = not any(has(text, w) for w in avoid)
        clean += ok; controls += 1
    else:
        ok = got == len(want)
    print(f"{'ok  ' if ok else 'MISS'} {os.path.basename(wav)}: {text!r}")
print(f"terms written {hits}/{terms}; controls clean {clean}/{controls}")
