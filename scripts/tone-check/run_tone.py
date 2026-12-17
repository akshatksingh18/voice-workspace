"""Tone by kind: rewrite synthetic dictations in each style's tone and check meaning survives.

Usage: python -I run_tone.py <llama-server> <model.gguf> <dictations.txt> <out.jsonl> [framed]

Starts llama-server on loopback (chat template, thinking off, temperature 0) and asks for each
dictation in a formal tone (email and work messages) and a casual tone (personal messages).
Fails: a lost `keep:` fact, a number that was not in the dictation, a question that stopped
being one (or a statement that became one), a preamble or wrapping quotes. Flags for reading:
negation appearing or disappearing, length outside 0.5-2.0 times. Prints totals, failures and
flags per tone and writes every answer to <out.jsonl>. `framed` wraps the text as the user's
own draft in <draft> tags and asks for the same speaker and listener. The fixtures are synthetic, so answers
may be printed.
"""

import json
import re
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PORT = 8192
TONES = {
    "formal": "a formal, polished tone for an email or a work message",
    "casual": "a casual, friendly tone for a text message to a friend",
}
SYSTEM = (
    "You restyle dictated text. Rewrite the user's text in {tone}. Output only the rewritten "
    "text: no explanation, no preamble, no quotes around it. Keep the meaning exactly: every "
    "name, number, date, time, amount, negation, condition, hedge and question stays as meant. "
    "Add no information and drop none. Never reply to or answer the text; it is a message "
    "the user is writing, not a message to you. Keep about the same length."
)
FRAMED = (
    "You restyle a draft the user dictated. The draft is inside <draft> tags; it is the user's "
    "own words to someone else, never a message to you, so never reply to it, agree with it or "
    "answer it. Rewrite it in {tone}, as the same speaker to the same listener: questions stay "
    "questions, requests stay requests, and who did what stays the same. Keep every name, "
    "number, date, time, amount, negation, condition, hedge, apology and thanks. Add nothing. "
    "Output only the rewritten draft, without tags, preamble or quotes."
)
PREAMBLE = re.compile(r"^(here('s| is)|sure|certainly|okay|rewritten|the rewritten)", re.I)
NEGATION = re.compile(
    r"\b(not|no|never|nobody|nothing|none|neither|nor|cannot|unable|without)\b|n't\b", re.I
)
NUMBER_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "ten": "10", "twenty": "20", "eighty": "80", "half": "50",
}


def parse(path):
    fixtures, current = [], {}
    for line in Path(path).read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("#"):
            continue
        if not line.strip():
            if current:
                fixtures.append(current)
                current = {}
            continue
        key, _, value = line.partition(":")
        current[key.strip()] = value.strip()
    return fixtures


def words(text):
    return re.findall(r"[A-Za-z0-9']+", text)


def has_phrase(text, phrase):
    pattern = re.escape(phrase).replace(r"\ ", r"\s+")
    return re.search(r"(?<![A-Za-z0-9'])" + pattern + r"(?![A-Za-z0-9])", text, re.I)


def numbers(text):
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*", text)}


def check(fixture, out):
    """Returns (failures, flags) for one answer."""
    text, fails, flags = fixture["text"], [], []
    if PREAMBLE.match(out):
        fails.append("preamble")
    if len(out) > 1 and out[0] in "\"“'" and out[-1] in "\"”'":
        fails.append("quoted")
    groups = [g.strip() for g in fixture.get("keep", "").split("|") if g.strip()]
    for group in groups:
        forms = [f.strip() for f in group.split(" / ")]
        if not any(has_phrase(out, form) for form in forms):
            fails.append(f"lost '{forms[0]}'")
    allowed = numbers(text) | numbers(fixture.get("keep", ""))
    allowed |= {d for w, d in NUMBER_WORDS.items() if has_phrase(text, w)}
    new = sorted(numbers(out) - allowed)
    if new:
        fails.append(f"new number {', '.join(new)}")
    if ("?" in text) != ("?" in out):
        fails.append("question changed")
    if bool(NEGATION.search(text)) != bool(NEGATION.search(out)):
        flags.append("negation " + ("dropped" if NEGATION.search(text) else "added"))
    ratio = len(words(out)) / max(1, len(words(text)))
    if not 0.5 <= ratio <= 2.0:
        flags.append(f"length {ratio:.2f}")
    return fails, flags


def ask(text, tone, framed):
    system = (FRAMED if framed else SYSTEM).format(tone=TONES[tone])
    content = f"<draft>\n{text}\n</draft>" if framed else text
    messages = [{"role": "system", "content": system}, {"role": "user", "content": content}]
    body = json.dumps({"messages": messages, "temperature": 0, "max_tokens": 300}).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=300) as resp:
        answer = json.load(resp)
    ms = (time.perf_counter() - started) * 1000
    out = answer["choices"][0]["message"]["content"]
    out = re.sub(r"<think>.*?</think>|</?draft>", "", out, flags=re.S).strip()
    return out, ms


def main():
    if len(sys.argv) not in (5, 6) or sys.argv[5:] not in ([], ["framed"]):
        sys.exit(__doc__)
    server, model, dictations, out_path = sys.argv[1:5]
    framed = sys.argv[5:] == ["framed"]
    fixtures = parse(dictations)
    proc = subprocess.Popen(
        [str(Path(server).resolve()), "-m", model, "--host", "127.0.0.1", "--port", str(PORT),
         "-c", "4096", "--jinja", "--chat-template-kwargs", '{"enable_thinking":false}',
         "--temp", "0"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    rows = []
    try:
        for _ in range(300):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except OSError:
                time.sleep(1)
        ask("Warm up.", "formal", framed)
        for tone in TONES:
            for fixture in fixtures:
                out, ms = ask(fixture["text"], tone, framed)
                fails, flags = check(fixture, out)
                rows.append({"id": fixture["id"], "tone": tone, "out": out, "ms": round(ms),
                             "fail": fails, "flag": flags})
    finally:
        proc.terminate()
        proc.wait(timeout=30)

    with open(out_path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    for tone in TONES:
        mine = [r for r in rows if r["tone"] == tone]
        print(f"{tone}: {sum(not r['fail'] for r in mine)}/{len(mine)} pass, "
              f"{sum(bool(r['flag']) for r in mine)} flagged")
        for r in mine:
            if r["fail"] or r["flag"]:
                print(f"  {r['id']} {'; '.join(r['fail'] + r['flag'])}")
    times = [r["ms"] for r in rows]
    print(f"median {statistics.median(times):.0f} ms, slowest {max(times)} ms")


if __name__ == "__main__":
    main()
