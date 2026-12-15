"""Bake-off of local cleanup models on the app's output for the messy-speech clips.

Usage: cleanup_bench.py <llama-server.exe> <model.gguf> <s1|quill|spokenly|generic> <app-messy.jsonl> <out.jsonl>

Starts llama-server on 127.0.0.1 with thinking off and temperature 0, sends each app
output (messy.txt clips, synthetic speech only, so texts are printed) and records the
cleaned text and the request time. M07 is sent with email context (S1-mini's control line
or the generic prompt's note; Quill and Spokenly have no context setting). Quill is sent its
documented raw ChatML prompt with an empty think block, Spokenly Cleanup 1 its plain
"text: ...\nout:" prompt, both on the /completion endpoint without --jinja. Scores each output
against messy.txt and reports the guard: words the model added that the input did not
have, and how many input words it dropped.
"""

import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

S1_SYSTEM = (
    "You are a text normalizer for speech-to-text transcripts. The input begins with a "
    "control line specifying the styling, structure, and context settings; clean the "
    "transcript to match those settings and output only the cleaned text."
)
GENERIC_SYSTEM = (
    "You clean up dictated text. Fix punctuation, capitalization and sentence breaks, "
    "remove filler words (um, uh, like, you know, basically) and words the speaker "
    "abandoned or corrected (keep only the corrected version), and change nothing else: "
    "do not add, reword or summarize. Output only the cleaned text."
)
QUILL_PROMPT = (
    "<|im_start|>system\nYou clean up dictated text.<|im_end|>\n"
    "<|im_start|>user\n{text}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
)
EMAIL_NOTE = (
    " The text is an email: put the greeting on its own line, then a blank line, the "
    "body, a blank line, and the sign-off with the name on the line below it."
)
FILLERS = {"um", "uh", "like", "you", "know", "basically", "so", "actually", "no", "i", "mean"}
PORT = 8189


def words(text):
    found = re.findall(r"[a-z0-9@.'-]+", text.lower().replace("\n", " "))
    return [w.strip(".'-") for w in found if w.strip(".'-")]


def text_of(row):
    """The text of a result row: run_app.sh nests it under "r", older files do not."""
    return (row.get("r") or {}).get("text") if "r" in row else row.get("text")


def request(kind, text, email):
    if kind == "quill":
        return completion(QUILL_PROMPT.format(text=text))
    if kind == "spokenly":
        return completion(f"text: {text}\nout:")
    if kind == "s1":
        context = "email" if email else "general"
        messages = [
            {"role": "system", "content": S1_SYSTEM},
            {
                "role": "user",
                "content": f"[Styling: semi-formal] [Structure: prose] [Context: {context}]\n{text}",
            },
        ]
    else:
        messages = [
            {"role": "system", "content": GENERIC_SYSTEM + (EMAIL_NOTE if email else "")},
            {"role": "user", "content": text},
        ]
    body = json.dumps({"messages": messages, "temperature": 0, "max_tokens": 256}).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as resp:
        answer = json.load(resp)
    ms = (time.perf_counter() - started) * 1000
    out = answer["choices"][0]["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.S).strip()
    return out, ms


def completion(prompt):
    """A raw-prompt request on /completion; returns the stripped text and the time."""
    body = json.dumps({"prompt": prompt, "temperature": 0, "n_predict": 256,
                       "stop": ["<|im_end|>"]}).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/completion",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as resp:
        answer = json.load(resp)
    ms = (time.perf_counter() - started) * 1000
    out = re.sub(r"<think>.*?</think>", "", answer["content"], flags=re.S).strip()
    return out, ms


def kind_of(model):
    """The prompt kind for a model file: quill*, cleanup-1* (Spokenly) or S1-mini."""
    stem = Path(model).stem.lower()
    if stem.startswith("quill"):
        return "quill"
    if stem.startswith("cleanup-1"):
        return "spokenly"
    return "s1"


def start_and_run(server, model, work, kind="s1"):
    """Start llama-server on loopback, wait until healthy, warm up, run work(), stop it."""
    template = [] if kind in ("quill", "spokenly") else [
        "--jinja", "--chat-template-kwargs", '{"enable_thinking":false}']
    proc = subprocess.Popen(
        [server, "-m", model, "--host", "127.0.0.1", "--port", str(PORT), "-c", "2048",
         *template, "--temp", "0"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(120):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except OSError:
                time.sleep(1)
        request(kind, "Warm up the model.", False)
        return work()
    finally:
        proc.terminate()
        proc.wait(timeout=30)


def main():
    server, model, kind, app_path, out_path = sys.argv[1:6]
    expected = {}
    for line in Path(__file__).with_name("messy.txt").read_text(encoding="utf-8").splitlines():
        fid, _spoken, want = line.split("\t")
        expected[fid] = [alt.strip().replace("\\n", "\n") for alt in want.split(" || ")]
    rows = [json.loads(l) for l in Path(app_path).read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["text"] = text_of(row)

    def work():
        results = []
        for row in rows:
            fid = row["file"].split("-")[0]
            out, ms = request(kind, row["text"], fid == "M07")
            before, after = words(row["text"]), words(out)
            added = [w for w in after if w not in before]
            dropped = [w for w in before if w not in after]
            results.append({
                "file": row["file"], "input": row["text"], "output": out, "ms": round(ms),
                "ok": out in expected[fid], "input_ok": row["text"] in expected[fid],
                "added": added, "dropped_non_filler": [w for w in dropped if w not in FILLERS],
            })
        Path(out_path).write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8"
        )
        ms = sorted(r["ms"] for r in results)
        print(f"{Path(model).name}: {sum(r['ok'] for r in results)}/{len(results)} as expected "
              f"(app alone {sum(r['input_ok'] for r in results)}); median {ms[len(ms) // 2]} ms, "
              f"max {ms[-1]} ms; outputs adding words {sum(bool(r['added']) for r in results)}, "
              f"dropping non-filler words {sum(bool(r['dropped_non_filler']) for r in results)}")
        for r in results:
            print(("ok  " if r["ok"] else "MISS") + f" {r['file']} {r['ms']} ms: {r['output']!r}"
                  + (f" added={r['added']}" if r["added"] else "")
                  + (f" dropped={r['dropped_non_filler']}" if r["dropped_non_filler"] else ""))

    start_and_run(server, model, work, kind)


if __name__ == "__main__":
    main()
