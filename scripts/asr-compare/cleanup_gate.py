"""Gate and format guard for a local cleanup model (S1-mini, Quill or Spokenly Cleanup 1), measured on the app's output.

Usage: cleanup_gate.py <llama-server.exe> <model.gguf> <app-messy.jsonl> <app-run.jsonl> <out-dir>
                       [run-on words, default 12]

The gate sends a text to the model only when it looks messy: a hesitation or filler
phrase, a spoken correction cue, a repeated phrase (a restart), "gonna"-style words, a
long run-on with no inner punctuation, or a greeting and sign-off not yet laid out (sent
with S1-mini's email context). The guard
then keeps the app's own number and time style ("6 pm", "ten minutes", "2000") and falls
back to the app's text when the model added words the speaker never said.

<app-messy.jsonl> holds the app's output for the messy.txt clips; <app-run.jsonl> is a
run_app.sh result, of which only the synthetic clips (-David / -Zira) are sent. A model
whose file name starts with "quill" or "cleanup-1" (Spokenly) gets its own raw prompt
(cleanup_bench.kind_of). Model answers are cached in <out-dir>/s1-raw.json (others:
<model-stem>-raw.json), so changing the gate or guard needs no new model run. Writes
<run>-s1gate.jsonl (others: <run>-<model-stem>.jsonl)
beside <app-run.jsonl> (synthetic texts replaced) for score.py and prints the messy exact count,
how many clean clips changed for each variant and the median model time.
"""

import json
import re
import sys
from pathlib import Path

import cleanup_bench as cb

HESITATION = re.compile(r"\b(um+|uh+|uhm|erm|hmm+)\b|\byou know\b|\bi mean\b|\bbasically\b", re.I)
CUE = re.compile(r"\b(no|sorry|wait|oops)\b,? (actually|wait|i mean|sorry)\b|\bscratch that\b", re.I)
SLANG = re.compile(r"\b(gonna|wanna|gotta|kinda)\b", re.I)
GREETING = re.compile(r"^(hi|hello|hey|dear)\b", re.I)
SIGN_OFF = re.compile(r"\b(thanks|thank you|regards|cheers|best|sincerely)\b[^.?!]{0,30}[.!]?$", re.I)
RUN_ON_WORDS = 12

NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "hundred": 100,
}
TIME = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s?([ap])\.?\s?m\b\.?", re.I)
# Words a cleanup may add without changing what was said.
ALLOWED_ADDED = {"i", "going", "to", "want", "got", "kind", "of"}


def gate_reasons(text):
    reasons = []
    if HESITATION.search(text):
        reasons.append("filler")
    if CUE.search(text):
        reasons.append("cue")
    if SLANG.search(text):
        reasons.append("slang")
    tokens = cb.words(text)
    for size in (2, 3):
        for i in range(len(tokens) - 2 * size + 1):
            if tokens[i:i + size] == tokens[i + size:i + 2 * size]:
                reasons.append("repeat")
                break
        if "repeat" in reasons:
            break
    for sentence in re.split(r"(?<=[.?!])\s+", text):
        if len(sentence.split()) >= RUN_ON_WORDS and not re.search(r"[,;:—\n]", sentence):
            reasons.append("run-on")
            break
    if is_email(text):
        reasons.append("email")
    return reasons


def is_email(text):
    """A greeting and a sign-off not yet laid out: sent with S1-mini's email context."""
    return bool(GREETING.match(text) and SIGN_OFF.search(text) and "\n" not in text)


def time_key(match):
    return (int(match.group(1)), match.group(2) or "00", match.group(3).lower())


def guard(app_text, model_text):
    """The model's text with the app's number and time style, or None to keep the app's text."""
    out = model_text
    times = {time_key(m): m.group(0) for m in TIME.finditer(app_text)}
    out = TIME.sub(lambda m: times.get(time_key(m), m.group(0)), out)
    # "2,000" back to "2000" when the app wrote it without the comma.
    for plain in re.findall(r"\b\d{4,}\b", app_text):
        grouped = f"{int(plain):,}"
        out = re.sub(rf"\b{re.escape(grouped)}\b", plain, out)
    # "10 minutes" back to "ten minutes" when the app wrote the word.
    app_lower = app_text.lower()
    for word, value in NUMBER_WORDS.items():
        if re.search(rf"\b{word}\b", app_lower) and not re.search(rf"\b{value}\b", app_text):
            out = re.sub(rf"\b{value}\b", word, out)
    before = set(cb.words(app_text))
    added = [w for w in cb.words(out) if w not in before and w not in ALLOWED_ADDED]
    return None if added else out


def main():
    global RUN_ON_WORDS
    server, model, messy_path, run_path, out_dir = sys.argv[1:6]
    if len(sys.argv) > 6:
        RUN_ON_WORDS = int(sys.argv[6])
    out_dir = Path(out_dir)
    expected = {}
    for line in Path(__file__).with_name("messy.txt").read_text(encoding="utf-8").splitlines():
        fid, _spoken, want = line.split("\t")
        expected[fid] = [alt.strip().replace("\\n", "\n") for alt in want.split(" || ")]

    text_of = cb.text_of
    messy = [json.loads(l) for l in Path(messy_path).read_text(encoding="utf-8").splitlines()]
    run = [json.loads(l) for l in Path(run_path).read_text(encoding="utf-8").splitlines()]
    clean = [r for r in run if "-David" in r["file"] or "-Zira" in r["file"]]
    texts = {text_of(r) for r in messy + clean if text_of(r)}

    stem = Path(model).stem
    kind = cb.kind_of(model)
    cache_path = out_dir / ("s1-raw.json" if kind == "s1" else f"{stem}-raw.json")
    timings = []
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    # Answers to email-context requests are only valid while is_email still holds.
    cache = {t: v for t, v in cache.items() if not GREETING.match(t) or is_email(t)}
    missing = [t for t in texts if t not in cache]
    if missing:
        def ask(t):
            out, ms = cb.request(kind, t, is_email(t))
            cache[t] = out
            if gate_reasons(t):
                timings.append(ms)

        cb.start_and_run(server, model, lambda: [ask(t) for t in missing], kind)
        if timings:
            timings.sort()
            print(f"model time on gated texts: median {timings[len(timings) // 2]:.0f} ms, "
                  f"max {timings[-1]:.0f} ms ({len(timings)} texts)")
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")

    def final(text, use_gate, use_guard):
        if use_gate and not gate_reasons(text):
            return text
        out = cache[text]
        if use_guard:
            guarded = guard(text, out)
            return text if guarded is None else guarded
        return out

    for use_gate, use_guard in ((False, False), (True, False), (False, True), (True, True)):
        name = f"gate={'on' if use_gate else 'off'} guard={'on' if use_guard else 'off'}"
        ok = sum(final(text_of(r), use_gate, use_guard) in expected[r["file"].split("-")[0]]
                 for r in messy)
        changed = sum(final(text_of(r), use_gate, use_guard) != text_of(r) for r in clean)
        print(f"{name}: messy {ok}/{len(messy)} exact; clean clips changed {changed}/{len(clean)}")
    gated = [r for r in clean if gate_reasons(text_of(r))]
    print(f"gate fires on {sum(bool(gate_reasons(text_of(r))) for r in messy)}/{len(messy)} messy, "
          f"{len(gated)}/{len(clean)} clean")
    for r in messy + clean:
        text = text_of(r)
        result = final(text, True, True)
        if result != text or (r in messy and result not in expected[r["file"].split("-")[0]]):
            print(f"{r['file']} {gate_reasons(text)}: {text!r} -> {result!r}")

    suffix = "-s1gate" if kind == "s1" else f"-{stem}"
    out = Path(run_path).with_name(Path(run_path).stem + suffix + ".jsonl")
    with out.open("w", encoding="utf-8") as f:
        for row in run:
            if row in clean and text_of(row):
                row = {"file": row["file"], "r": dict(row["r"], text=final(text_of(row), True, True))}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {out.name}")


if __name__ == "__main__":
    main()
