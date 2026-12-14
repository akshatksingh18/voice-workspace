"""Score every results/*.jsonl against the fixture text. Prints aggregates only."""
import difflib, glob, json, os, re, statistics, sys
from num2words import num2words
here = os.path.dirname(os.path.abspath(__file__))
# Clips, downloads and results stay in the ignored runtime folder.
work = os.environ.get("ASR_COMPARE_DIR") or os.path.join(here, "..", "..", "runtime", "asr-compare")
sys.path.insert(0, here)
GOLD = dict(l.rstrip("\n").split("\t", 1) for l in open(f"{here}/fixtures.txt", encoding="utf-8"))
CRIT = {"E01": ["thursday", "friday", "not"], "E02": ["12.5", "2,000|2000"], "E03": ["postgresql", "kubernetes", "rest api"],
        "E06": ["tomorrow", "not deploy", "api", "staging"], "E07": ["2.1", "2.10|two point ten", "15"],
        "E08": ["akshat"], "E09": ["oauth", "jwt", "redis"], "E10": ["python", "pytorch", "numpy", "fastapi", "docker"],
        "E11": ["github", "ci/cd|ci cd|ci-cd"], "E12": ["api", "http", "429", "500"]}
ONES = "zero one two three four five six seven eight nine".split()

def say(n):
    n = int(n)
    if 100 < n < 1000 and n % 100:
        return ONES[n // 100] + " " + num2words(n % 100)
    return num2words(n)

def words(text):
    t = text.lower().replace("’", "'")
    t = re.sub(r"\b(\d{1,2})[:.](\d\d)\s*(a\.?m\.?|p\.?m\.?)", lambda m: f"{say(m[1])} {say(m[2])} {m[3].replace('.', '')}", t)
    t = re.sub(r"\b(\d{1,2}):(\d\d)\b", lambda m: f"{say(m[1])} {say(m[2])}", t)
    t = re.sub(r"(\d+)\.(\d+)", lambda m: f"{say(m[1])} point {' '.join(say(d) for d in m[2]) if m[2].startswith('0') or len(m[2]) == 1 else say(m[2])}", t)
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    t = t.replace("%", " percent").replace("/", " ").replace("-", " ")
    t = re.sub(r"\b(\d+)\s*ms\b", r"\1 milliseconds", t)
    t = re.sub(r"\d+", lambda m: say(m[0]), t)
    t = re.sub(r"\b(a|p)\.m\.", r"\1m", t)
    t = t.replace("-", " ")
    ws = re.findall(r"[a-z']+", t)
    return [w for w in ws if w not in ("um", "uh", "and") or w == "and"]

def wer(ref, hyp):
    r, h = words(ref), words(hyp)
    r = [w for w in r if w not in ("um", "uh")]
    sm = difflib.SequenceMatcher(a=r, b=h, autojunk=False)
    errs = 0
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "equal":
            errs += max(a1 - a0, b1 - b0)
    return errs, len(r)

def marks(text):
    """(word, mark) pairs: mark in {',', '.', '?', ''} after each word."""
    out = []
    for tok in text.split():
        m = re.search(r"([,.?!;:])[\"')]*$", tok)
        core = re.sub(r"[^\w'/]", "", tok.lower())
        mk = m[1] if m else ""
        if mk in "!;:" and mk: mk = "." if mk == "!" else ","
        if re.fullmatch(r"(\w\.)+", tok.lower()): mk = "" if tok == text.split()[-1] and False else mk
        if core: out.append((core, mk))
        elif out and mk: out[-1] = (out[-1][0], mk)
    return out

def punct_counts(ref, hyp, serial=True):
    """Counts of correct/missing/extra commas and sentence ends on aligned words."""
    R, H = marks(ref), marks(hyp)
    rw = [w for w, _ in R]; hw = [w for w, _ in H]
    sm = difflib.SequenceMatcher(a=rw, b=hw, autojunk=False)
    c = dict(ctp=0, cfn=0, cfp=0, etp=0, efn=0, efp=0, q_ok=0, q_ref=0)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            i, j = a + k, b + k
            rm, hm = R[i][1], H[j][1]
            last = i == len(R) - 1
            nxt = R[i + 1][0] if i + 1 < len(R) else ""
            if not serial and rm == "," and nxt in ("and", "or"): rm = ""
            if not serial and hm == "," and nxt in ("and", "or"): hm = ""
            if rm == ",": c["ctp" if hm == "," else "cfn"] += 1
            elif hm == ",": c["cfp"] += 1
            if not last:
                if rm in (".", "?"): c["etp" if hm in (".", "?") else "efn"] += 1
                elif hm in (".", "?"): c["efp"] += 1
            if rm == "?":
                c["q_ref"] += 1; c["q_ok"] += hm == "?"
    return c

def f1(tp, fn, fp):
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    return 2 * p * r / (p + r) if p + r else 0.0

def load(path):
    rows = {}
    for l in open(path, encoding="utf-8"):
        d = json.loads(l)
        if d["r"]: rows[d["file"]] = d["r"]
    return rows

def fixture_of(fname):
    m = re.match(r"([A-Z]\d\d)-", fname) or re.match(r"(e0\d)\.wav", fname)
    return m[1].upper() if m else None

def score(rows, transform=None, label=""):
    groups = {"tts": [], "akshat": []}
    crit_ok = crit_n = 0
    for f, r in rows.items():
        fx = fixture_of(f)
        if not fx or fx.startswith("C"): continue
        hyp = r["text"] if transform is None else transform(r["text"])
        g = "akshat" if f.startswith("e0") else "tts"
        groups[g].append((fx, hyp))
        for term in CRIT.get(fx, []):
            crit_n += 1
            crit_ok += any(alt in hyp.lower() for alt in term.split("|"))
    out = {}
    for g, items in groups.items():
        e = n = 0; tot = dict(ctp=0, cfn=0, cfp=0, etp=0, efn=0, efp=0, q_ok=0, q_ref=0); tot2 = dict(tot)
        fin = ready = 0
        for fx, hyp in items:
            a, b = wer(GOLD[fx], hyp); e += a; n += b
            # Ready to send (Wispr's Dictation Bench idea): no word errors, no missing or extra
            # comma or sentence break (serial comma optional), same final mark.
            pc = punct_counts(GOLD[fx], hyp, serial=False)
            ready += (a == 0 and not (pc["cfn"] or pc["cfp"] or pc["efn"] or pc["efp"])
                      and pc["q_ok"] == pc["q_ref"] and hyp.rstrip()[-1:] == GOLD[fx][-1])
            for k, v in punct_counts(GOLD[fx], hyp).items(): tot[k] += v
            for k, v in punct_counts(GOLD[fx], hyp, serial=False).items(): tot2[k] += v
            fin += hyp.rstrip()[-1:] == GOLD[fx][-1]
        if not items: continue
        out[g] = dict(n=len(items), wer=round(100 * e / n, 1),
                      comma_f1=round(f1(tot["ctp"], tot["cfn"], tot["cfp"]), 2),
                      comma_f1_no_serial=round(f1(tot2["ctp"], tot2["cfn"], tot2["cfp"]), 2),
                      inner_end_f1=round(f1(tot["etp"], tot["efn"], tot["efp"]), 2),
                      q=f'{tot["q_ok"]}/{tot["q_ref"]}', final_ok=f"{fin}/{len(items)}",
                      ready=f"{ready}/{len(items)}")
    out["critical"] = f"{crit_ok}/{crit_n}"
    return out

def speed(rows):
    tts = [r["best_ms"] for f, r in rows.items() if fixture_of(f) and not f.startswith("e0")]
    real = [(r["best_ms"], r["audio_secs"]) for f, r in rows.items() if f.startswith("handy-")]
    mine = [r["best_ms"] for f, r in rows.items() if f.startswith("e0")]
    s = dict(tts_median_ms=int(statistics.median(tts)) if tts else None)
    if real:
        s["real_n"] = len(real)
        s["real_median_ms"] = int(statistics.median(m for m, _ in real))
        s["real_max_ms"] = max(m for m, _ in real)
        s["real_median_audio_s"] = round(statistics.median(a for _, a in real), 1)
    if mine: s["e0x_median_ms"] = int(statistics.median(mine))
    return s

if __name__ == "__main__":
    import punct
    def restore(text, mode):
        """Punctuation from the model, ASR words and casing kept."""
        ws = punct.strip(text).split()
        orig = [w for w in re.sub(r"[.,?!;:]+(\s|$)", r"\1", text).split()]
        if len(orig) != len(ws): return text
        pun = punct.punctuate(" ".join(ws))
        pm = marks(pun)
        if len(pm) != len(orig): return text
        old = marks(text)
        out, cap = [], True
        for k, w in enumerate(orig):
            mk = pm[k][1]
            if mode == "union" and len(old) == len(orig) and old[k][1] in ".?" and not mk: mk = old[k][1]
            if mode == "union" and k == len(orig) - 1 and not mk: mk = old[k][1] if len(old) == len(orig) else ""
            if k == len(orig) - 1 and not mk: mk = "."
            word = w[:1].upper() + w[1:] if cap else w
            out.append(word + mk)
            cap = mk in (".", "?")
        return " ".join(out)
    for path in sorted(glob.glob(f"{work}/results/*.jsonl")):
        rows = load(path)
        name = os.path.basename(path)[:-6]
        print(f"\n== {name} ({len(rows)} clips)")
        print(" speed", speed(rows))
        print(" as-is", score(rows))
        print(" +punct(replace)", score(rows, lambda t: restore(t, "replace")))
        print(" +punct(union)  ", score(rows, lambda t: restore(t, "union")))
