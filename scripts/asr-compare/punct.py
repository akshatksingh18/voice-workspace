"""Run punctuation_fullstop_truecase_english (Apache-2.0) on unpunctuated lowercase text."""
import glob, os, re
import numpy as np, onnxruntime as ort, sentencepiece as spm
here = os.path.dirname(os.path.abspath(__file__))
# Clips, downloads and results stay in the ignored runtime folder.
work = os.environ.get("ASR_COMPARE_DIR") or os.path.join(here, "..", "..", "runtime", "asr-compare")
P = glob.glob(f"{work}/hf/hub/models--1-800-BAD-CODE--punctuation_fullstop_truecase_english/snapshots/*")[0]
sess = ort.InferenceSession(f"{P}/punct_cap_seg_en.onnx")
sp = spm.SentencePieceProcessor(model_file=f"{P}/spe_32k_lc_en.model")
POST = [None, "ACRONYM", ".", ",", "?"]

def strip(text):
    t = re.sub(r"[.,?!;:]+(\s|$)", r"\1", text)
    return t.lower().strip()

def punctuate(text, keep_case_words=()):
    ids = sp.encode(text)
    x = np.array([[sp.bos_id()] + ids + [sp.eos_id()]], dtype=np.int64)
    _pre, post, cap, seg = sess.run(None, {"input_ids": x})
    out = ""
    for i, tid in enumerate(ids, start=1):
        piece = sp.id_to_piece(tid)
        new_word = piece.startswith("\u2581")
        chars = piece[1:] if new_word else piece
        if new_word and out:
            out += " "
        off = 1 if new_word else 0
        chars = "".join(c.upper() if j + off < cap.shape[2] and cap[0, i, j + off] else c
                        for j, c in enumerate(chars))
        lab = POST[post[0, i]]
        if lab == "ACRONYM":
            chars = "".join(c + "." for c in chars)
        elif lab:
            chars += lab
        out += chars
    return out

if __name__ == "__main__":
    for s in ["did the build pass if not check the logs fix the test and run it again",
              "we should review postgresql kubernetes and the rest api before release",
              "please move the meeting to tomorrow and do not deploy today first test the api on staging"]:
        print(punctuate(s))
