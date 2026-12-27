# Dictation performance and acceptance

Measured results, rejected options and the decisions they support. Project status lives in
[CLAUDE.md](CLAUDE.md).

## Current physical acceptance boundary

First laptop (x64, NVIDIA):

Akshat reports that the selected English profile's speed is now exactly the experience he wanted.
Keep this model as the baseline; preserve the old streaming profile for comparison. No exact new
release-to-paste duration, sample count or p95 was supplied. This is qualitative live speed
acceptance, not proof of maximum accuracy, all-editor reliability or a guaranteed sub-second p95.
Akshat then tried E03: PostgreSQL became split phonetic words, an extra article appeared, and
list commas plus the terminal period were absent. Kubernetes and REST API were retained.
That streaming baseline failed technical/punctuation acceptance. After deployment, Akshat reports
the full-recording/three-term profile's technical words and punctuation worked perfectly in his
live retest. This is user-reported one-fixture acceptance; no new transcript, exact delay, repeat
count or punctuation statistics were supplied. It does not establish full E01–E12 or p95.
Next tests broaden English critical vocabulary/meaning and insertion safety. Requested spoken
self-correction is not implemented; benchmark its additional work before enabling it so it does
not regress the accepted speed. New mode/profile preparation does not inherit live speed acceptance.

## Second laptop — Snapdragon X CPU (ARM64)

Measured 2026-10-26 on the Snapdragon X X126100 (8 Oryon cores, 15.6 GiB RAM), Windows 11 ARM64,
Balanced power plan, **on battery**, with the CI-built CPU-only ARM64 exe (setup.md). These results
do not transfer to the first laptop's x64/NVIDIA profile, or the reverse.

Headless full-recording path (`--stats-only`), Parakeet Q8 bound to the Oryon CPU, saved local clips:

- 8.28 s E03 clip: load 1.804 s (first process), recognition 0.467/0.471/0.494/0.451/0.496 s
  (first laptop's NVIDIA: 0.780/0.399/0.443 s).
- 7.14 s clip: load 0.848 s, recognition 0.408–0.492 s. 12.21 s clip: load 0.874 s, 0.721–0.754 s.
- About 17–18× real time; recognition grows roughly 55–60 ms per second of speech.

GUI startup: model loaded and warmed about 1 s after launch (warm-up 72 ms); working set ~1.1 GB.
Live Notepad run, built-in Microphone Array, INFO `dictation_latency` (stop-to-paste):

| Hold                                       | Audio   | ASR     | Paste   | Stop-to-paste |
| ------------------------------------------ | ------- | ------- | ------- | ------------- |
| E01, first dictation ~85 min after startup | 4.80 s  | 2.861 s | 0.228 s | **3.192 s**   |
| E03 ×3 in one hold                         | 23.16 s | 1.350 s | 0.225 s | 1.673 s       |
| E07                                        | 6.57 s  | 0.432 s | 0.226 s | **0.723 s**   |
| ~17 s free speech                          | 16.74 s | 0.976 s | 0.225 s | 1.268 s       |

Capture was 55–87 ms; output processing 0 ms. Akshat called the delay "good enough" but asked for
closer to instant. Findings:

- **First use after a long idle is slow** (2.86 s ASR for 4.8 s of audio, ~6× the warm rate)
  even though startup warm-up succeeded; the idle re-warm below fixes it.
- **Warm delay is mostly ASR**, which scales with utterance length; short sentences paste in ~0.7 s.
- **Paste's 225 ms is mostly after the text is visible**: 60 ms pre-delay, then Ctrl+V with a 100 ms
  modifier hold and a 60 ms post-delay before clipboard restore. Perceived delay is ~150 ms below
  the logged stop-to-paste.

Accuracy (Akshat's Notepad text, scored here; text not stored): every PostgreSQL/Kubernetes/REST API
instance correct (3/3), numbers in E01/E07 preserved, sentence-ending periods mostly present.
Failures: E03 list commas missing all three times and one repeat added "the" before PostgreSQL;
E07 lost the comma before "not" and the period after "2.10"; E01 gave "3.30" for "three thirty".
False starts are transcribed literally (cleanup off). This matches the
earlier saved-clip batch result (no list commas), so the first laptop's "perfect" retest was not
a general punctuation guarantee.

**Retest with the re-warm build** (re-warm on shortcut press after 15 s idle, 20 ms paste
pre-delay; setup.md), same mic, on battery:

| Hold                    | Audio   | Re-warm               | ASR     | Paste   | Stop-to-paste             |
| ----------------------- | ------- | --------------------- | ------- | ------- | ------------------------- |
| E01 after 26.8 min idle | 4.35 s  | 183 ms, during speech | 0.488 s | 0.187 s | **0.743 s** (was 3.192 s) |
| E07 ×3 in one hold      | 16.74 s | not needed (6 s idle) | 1.207 s | 0.187 s | 1.457 s                   |

The re-warm removes the idle first-use spike: the first dictation after a long idle now matches
warm speed. Paste fell by the expected ~40 ms. Keep both. E01 was fully correct ("three thirty"
as words this time; number formatting varies between runs).

**E07 meaning failure:** all three repeats came out as "2.102.10": "not" was dropped and the two
versions merged, losing the negation. Re-running the saved recording offline gives the same output
3/3, while the earlier single-hold E07 recording keeps "not" 3/3. So it is the model's reading of
that audio (faster run-on repeats), not the re-warm, paste change or randomness. The three custom
words are unrelated to this phrase; a dictionary-off rerun was not done. Negation/number fixtures
need per-sentence holds and more repeats before calling this pass or fail.

**Per-sentence retest** (one sentence per hold, normal pace): six holds of 4.7–10.0 s pasted in
0.545/0.577/0.604/0.676/0.697/0.870 s stop-to-paste (ASR 0.288–0.606 s, paste ~0.186 s); a re-warm
ran once after 7.5 min idle (160 ms). Akshat pasted five of the six results:

- E01 1/1 fully correct, including the comma before "not".
- E07 3/3 kept "not", "2.1", "2.10" and "15 milliseconds": meaning preserved. The comma landed
  after "2.10" instead of a sentence break, and two of three lacked the final period.
- E12 1/1 kept "HTTP 429" and "500 milliseconds"; both sentence-ending periods were missing.

So negation held when each sentence had its own hold; the earlier loss came with fast run-on
repeats. Remaining weakness: sentence boundaries inside one hold become commas or nothing.

Early-chunk recognition recognizes each finished phrase at a pause while the key is held, so
release only decodes the last phrase (setup.md). It targets the long-hold cost above (1.27–1.67 s
for 17–23 s holds). Upstream #2282 chunking only cuts audio over 40 s, so it does not help normal
dictation. Plugged-in/Best-performance timing is unmeasured. Streaming mode is faster on long holds
but failed E03 accuracy; a smaller quant is not justified on speed alone.

**Standalone build on the new engine worker** (Release v0.10.0, commit `3c57e35c`), headless
`--stats-only` (plugged in), three runs each: a 5.76 s clip 0.315–0.341 s (worker load 1.741 s) and a 7.20 s clip
0.490–0.538 s (load 1.039 s), about 15–18x real time. GUI startup warm-up 72–121 ms.

**Live combined retest (2026-10-30)**, v0.10.0, Snapdragon X CPU, built-in mic, Notepad, Left
Ctrl+S. It covered the idle start, two long holds and one later 3.3 s dictation (0.448 s), four
pasted dictations in all. Not run: each fixture in its own hold twice, the repeated long hold,
the 30 s free-speech hold and Escape (no cancel is in the log), and nothing has been recorded with
the current Left Alt+Space shortcut:

| Hold / Content                      | Audio   | Re-warm            | Early chunks                  | Tail audio / decode | Release ASR | Paste   | Stop-to-paste                    |
| ----------------------------------- | ------- | ------------------ | ----------------------------- | ------------------- | ----------- | ------- | -------------------------------- |
| E01 after 108.9 min idle            | 4.38 s  | 1,839 ms           | 0 (none)                      | 4.38 s / 255 ms     | 0.260 s     | 0.193 s | **0.525 s** (was 3.192 s cold)   |
| E01 + E07 + E12 + E03 (32.1 s hold) | 29.12 s | 101 ms (66 s idle) | 3 chunks (21.47 s / 1,350 ms) | 7.65 s / 414 ms     | 0.418 s     | 0.187 s | **0.671 s** (was 1.67 s on 23 s) |
| E06 + E08 + E09 (22.5 s hold)       | 18.14 s | 93 ms (38 s idle)  | 3 chunks (18.14 s / 1,016 ms) | 0.00 s / 0 ms       | **0.001 s** | 0.192 s | **0.254 s**                      |

Findings:

- **Idle re-warm verified on new engine:** after 108.9 min idle, re-warm executed during speech;
  first dictation pasted in **525 ms** (ASR 260 ms), eliminating the cold-idle spike (down from 3.192 s).
- **Early phrase recognition eliminates long-hold release delay:**
  - On the 32.1 s hold, 3 early phrases (21.5 s of speech) were decoded in background during speech
    pauses; only the final 7.65 s tail was decoded after release (418 ms ASR), pasting in **671 ms**.
  - On the 22.5 s hold, all 18.14 s of speech was decoded during pauses before release (`tail_audio_ms=0`);
    post-release ASR was **1 ms**, and total stop-to-paste was **254 ms** (capture stop and paste).
    Perceived latency was near-instantaneous.
- **Accuracy and phrasing across chunk boundaries:**
  - Meaning-critical tokens preserved (E01, E03, E06–E09 and E12, spoken once or twice): negation ("not Friday", "not 2.10", "do not deploy today"),
    versioning ("version 2.1 not 2.10"), numbers and units ("15 milliseconds", "HTTP 429", "500 milliseconds"),
    and user name ("Akshat").
  - Technical vocabulary: PostgreSQL, Kubernetes, and REST API all capitalized and spelled correctly (custom words).
    OAuth, JWT, and Redis recognized correctly without being in Custom Words.
  - No duplicated or dropped phrases at pause boundaries. Sentence boundaries inside continuous holds
    occasionally omit a trailing period (e.g. between E08 and E09) or comma, but semantic integrity is intact.
  - Decision: keep early phrase recognition enabled.

**Evidence so far on the new engine is four timings** (254, 448, 525 and 671 ms), all under one
second but too few for a p95. The previous engine's re-warm build gave nine, 504–1,457 ms (median
676 ms). E02, E04, E05, E10 and E11 have no live result on this laptop. The sitting in
testing-guide.md closes these.

**Synthetic-speech run of v0.10.2 (2026-12-01)**, Snapdragon X CPU, on battery, in a separate copy of
the app: 28 sentences (E01–E12, T01–T07, prose, one 37 s text) in two Windows voices plus three
silence/noise clips, through the headless whole-recording path (no microphone, paste, early phrases or GUI).
It is not G1 evidence:

- Every E01–E12 meaning held (negations, versions, numbers, times); prose was not rewritten; the
  37 s clip was complete; silence and noise gave no text.
- One formatter defect: shortcuts the recognizer joins itself ("Ctrl-Shift-P") were left as they
  were. Fixed in v0.11.0: the CI build of `9b0bb614` gave the same text for 57 of the 59 clips,
  and the other two are that shortcut, now right. The installed v0.11.0 matches that build on all
  59 (2026-12-06), so Notes changed no dictation text. Akshat's live Notes test on that installed
  v0.11.0 passed the same day: a sentence dictated into a note, Markdown export, and ordinary
  dictation still pasting (the dictated sentence lacked its final period, which v0.11.1's rule
  addresses).
- The final period was missing in 16 of 56 spoken clips. Trailing silence is not the fix (Rejected
  options); a rule in v0.11.1 closes 14, leaving two that end in a flag.
- Misspelled names are artifacts of the voices. Timings (0.9–1.4 s for 5–7 s clips) overlapped other
  work and are not comparable.

## Rejected options

All measured 2026-10-02 on the first laptop (x64, NVIDIA MX450) unless noted. Full samples are in
Git history (commit `e6e7a44`).

| Option                                                                                          | Key evidence                                                                                                                                                             | Decision                                                                |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| Whisper Small (multilingual) on CPU or Intel Iris Xe                                            | Same 7.14 s clip, second run: CPU 34.742 s, Intel 42.623 s, NVIDIA MX450 7.539 s                                                                                         | Rejected for excessive delay; NVIDIA Vulkan chosen on that laptop       |
| Hindi/Hinglish dictation (first live test, then updated Turbo)                                  | First live test: over 10 s, Devanagari output, acronym rendered phonetically. Turbo live: 4.029–4.527 s release-to-paste (ASR 3.585–4.007 s); Hindi delivered in English | English-only scope; Hindi/Hinglish removed                              |
| Hindi script converter                                                                          | About 5 microseconds per short fixture; synthetic tests pass and fail closed; does not fix acoustic errors                                                               | Dormant and off; code and fixtures stay recoverable                     |
| Whisper Turbo as the English default                                                            | Saved E03: 0 lexical errors with both list commas, but 3.220–3.358 s recognition and 23.988 s load                                                                       | Manual accuracy comparison/fallback only; never invoked automatically   |
| Parakeet Q8 streaming                                                                           | Live E03: PostgreSQL became split phonetic words, an extra article, no list commas or final period. Saved E03: 4 lexical errors, critical-term check failed each run     | Replaced by full-recording mode (next section)                          |
| Moonshine Streaming Small/Medium Q8                                                             | Batch fast, but default streaming release on E06 was 1.621–7.117 s; Medium failed E03 critical terms                                                                     | Not adopted; decode interval/CPU path remain possible later experiments |
| Smaller Parakeet quant                                                                          | Not tested                                                                                                                                                               | Not justified by advertised speed alone                                 |
| Silence after the recording, for a missing final period (2026-12-01, ARM64, synthetic clips)    | 500 ms on all 56: missing periods rose from 16 to 21 (12 fixed, 17 lost) and "option 2" became "option two". On the 16 only: 250 ms fixed 5, 800 ms fixed 1              | Not adopted; endings flip with the padding length                       |
| Qwen3-1.7B Q8 cleanup, generic prompt (2026-12-15)                                              | 5/28 messy clips, the same as the app alone; 685 ms median                                                                                                               | Not adopted; Spokenly Cleanup 1 is the choice (see below)               |
| Qwen3-0.6B Q8 cleanup                                                                           | 3/8 dummy fixtures; kept superseded times and dropped clauses                                                                                                            | Not adopted (see below)                                                 |
| Punctuation model `punctuation_fullstop_truecase_english` after recognition (2026-12-14, ARM64) | Every recognizer got worse: synthetic comma F1 0.97–0.99 → 0.66–0.67, sentence breaks 0.95–1.0 → 0.75–0.8, questions 18/18 → 16/18; its capitals were unreliable         | Not adopted (next section)                                              |

## Recognizer and punctuation-model comparison (ARM64, 2026-12-14)

Snapdragon X CPU, offline. Tools and method: `scripts/asr-compare/` (its `fixtures.txt` holds
E01–E12, T01, T02, T07, C01, C03, C05, C06 and 20 everyday D sentences). Clip sets:

- Synthetic: each fixture read by the Windows voices David and Zira, 16 kHz mono. The C
  (spoken correction) fixtures are left out of scoring, leaving 70 clips.
- Akshat's e01, e03 and e06 with their gold text. Three clips only, so weak evidence.
- Akshat's 20 saved dictations (median 5.9 s), for timing only; their text is not read.

Candidates are int8 ONNX through onnx-asr 0.13 / onnxruntime 1.32; their time is recognition only.
The app (v0.12.4, Parakeet Unified EN 0.6B Q8_0 GGUF, Akshat's settings copied to a bench folder)
is the headless `--transcribe-file` time with all text processing. Word error rate reads digits
as spoken words, so "3.30" for "three thirty" counts one error; critical terms are the E-fixture
names and numbers.

| Recognizer                        | Synthetic WER | Comma F1 | Sentence breaks F1 | Questions | Akshat WER | Critical terms | Median ms synthetic / saved / e0x | Slowest saved |
| --------------------------------- | ------------- | -------- | ------------------ | --------- | ---------- | -------------- | --------------------------------- | ------------- |
| App v0.12.4 (Parakeet Unified Q8) | 2.3%          | 0.98     | 1.0                | 18/18     | 7.5%       | 59/70          | 1077 / 1383 / 1195                | 5.7 s         |
| Parakeet TDT 0.6B v2              | 2.7%          | 0.99     | 1.0                | 18/18     | 7.5%       | 58/70          | 711 / 823 / 833                   | 3.8 s         |
| Parakeet TDT 0.6B v3              | 2.8%          | 0.97     | 0.95               | 18/18     | 5.0%       | 58/70          | 786 / 999 / 864                   | 3.8 s         |
| Canary 1B v2                      | 2.2%          | 0.98     | 1.0                | 18/18     | 0.0%       | 57/70          | 1760 / 1932 / 2076                | 14.1 s        |

- Ready to send (after Voice Arena's Dictation Bench: no word errors, no missing or extra
  comma or sentence break, serial comma optional, same final mark), synthetic / Akshat's:
  app v0.12.4 56/70 and 1/3, TDT v2 55/70 and 1/3, TDT v3 53/70 and 2/3, Canary 53/70 and 3/3.
- All four put a correct final mark on 69–70 of 70 synthetic clips. Punctuation is already
  good from the recognizers plus the app's rules, which is why the punctuation model lost.
- The same terms fail in every recognizer: Kubernetes ("Cuba Ernets"), Redis ("readies"), NumPy
  ("NumberPy"), FastAPI ("Fast API"), CI/CD ("CI slash CD"), Akshat, and OAuth on one voice.
  A different recognizer does not fix them; Custom Words, Word Replacements and the technical
  formatter do. The app's 59 already includes its three seeded Custom Words, yet Kubernetes
  failed because Soundex keeps the written first letter; desktop `d3a75655` makes sound-alike
  first letters (C/K/Q, S/Z, G/J) match, so "Cuba Ernets" now becomes Kubernetes.
- Canary 1B v2 was most accurate on Akshat's three clips but 1.6–1.8× slower than the app with
  a 14 s worst case; Parakeet TDT v2 was 35–40% faster at similar accuracy. Either would need a
  new engine path in the app (ONNX), so neither is adopted now; an engine choice needs more of
  Akshat's own gold clips first.
- Spoken corrections (on in Akshat's settings) handled C01, C03 and C05 in the app; raw
  recognizers keep both versions, as expected.
- Desktop main `93eb3f4e` (Iterations 20–22, cloud ARM64 build) on the same clips and settings:
  only clock times changed ("3.30" → "3:30" in E01, e01 and D15), so WER fell to 1.9% synthetic
  and 5.0% on Akshat's three; questions, commas and critical terms unchanged, no new errors;
  medians 1158 / 1426 / 1240 ms, within run-to-run noise of v0.12.4. Ready to send: 60/70
  and 2/3.
- Desktop main `6e0c67d9` (adds the Custom Words sound match and the formatter's library
  names): "Cuba Ernets" → Kubernetes (E03 Zira, e03), NumPy and FastAPI (E10 both voices), CI/CD
  (E11 Zira); nothing else changed. WER 0.9% synthetic and 0.0% on Akshat's three, critical
  terms 66/70, ready to send 64/70 and 3/3; medians 1058 / 1190 / 1330 ms. Left: Akshat's name
  (not a Custom Word in the copied settings) and Redis heard as "readies".
- Desktop main `3bef962a` (adds spoken punctuation and numbered lists): all 101 outputs identical
  to `6e0c67d9`, so no rule fired on ordinary dictation, Akshat's saved recordings included;
  medians 1080 / 1192 / 1152 ms. On the 40 spoken-formatting clips (`formatting.txt`,
  `check_formatting.py`) 34 came out as expected (`6e0c67d9`: 14): every list and every sentence
  that must keep its words; misses were "comma" heard as "Kama" (3; desktop `4e80546d` now
  counts it beside another spoken mark), "semicol and", "the first am" and a lowercase name.
- Desktop main `111d0f7f` (`transcribe-cpp` 0.6.0; Custom Words reach Parakeet's decoder): on the
  101 clips the scores are unchanged (WER 0.9% synthetic, 0.0% on Akshat's three; ready to send
  64/70 and 3/3; critical 66/70), 97 outputs identical and 4 differ by one word or mark (one
  synthetic comma, three of Akshat's saved recordings); medians 1024 / 1160 / 1090 ms. Custom
  Words clips (`vocabulary.txt`, `check_vocabulary.py`; 16 terms such as Kubeflow, Supabase and
  Ananya, and 12 controls of ordinary sound-alike words): no terms 6/36 written; `3bef962a`
  fuzzy matching 29/36 with 6/12 controls changed; `111d0f7f` boost alone (threshold 0) 16/36
  with 0/12 changed; boost and fuzzy matching 29/36 with 6/12 changed, outputs identical to
  `3bef962a`. The controls that change: "queen" → Qwen, "whisper" → Wispr, "Nickel" → Nikhil;
  the boost alone also wrote "Ping Nikhil" where fuzzy matching kept "Nickel".
- Desktop main `acd979c3` (fuzzy Custom Words leave a single common English word alone): all 101
  outputs identical to `111d0f7f`; medians 970 / 942 / 1143 ms. Custom Words clips: 28/36 terms
  written and 12/12 controls left alone (was 29/36 and 6/12); the term lost is "Whisper Flow",
  which stays because only "Wispr" is listed.
- Desktop main `aceafb57` (spoken email addresses and web paths): all 101 outputs identical to
  `acd979c3`; medians 1043 / 1061 / 1249 ms. Formatting clips (`formatting.txt` now 56, with
  address fixtures F21–F28): `acd979c3` 39/56, `36b8c060` (with two follow-up fixes) 48/56. The
  16 address clips went 5 → 14 (misses: "charma", "doc", both mishearings); the original 40 stay
  34/40.
- Desktop main `62b0972e` (a time joined to am/pm gets a space): number fixtures F29–F40 added
  (`formatting.txt` now 80 clips). Before the change `36b8c060` wrote 22 of the 24 number clips
  acceptably ("5:30pm" was the only miss); after it all 24, and 72/80 overall (the other 56
  unchanged). Of the 101 lab outputs 99 are identical to `aceafb57` and two of Akshat's saved
  recordings gained only that space; scores unchanged; medians 1049 / 1170 / 1086 ms.
- Desktop main `1117e393` ("Kamma" and "semicol and" read as spoken marks): formatting clips
  74/80 (was 72: F05-David and F09-David now right); all 101 lab outputs identical to
  `62b0972e`.
- Desktop main `b173518e` (Custom Words count a first vowel as any vowel): Custom Words clips
  31/36 terms written (was 28: "Ukshut" → Akshat, "Alama" → Ollama twice) and 12/12 controls left
  alone. All 101 lab outputs identical to `1117e393`, so scores are unchanged; formatting 74/80;
  medians 1263 / 1141 / 1144 ms. Before the change an offline replay of every logged lab output
  found no other new match; on a 70-size word list the rule adds 11 rare words such as "Alma" or
  "Allan" → Ollama, and only when that term is listed. Still missed: "Quinn" (Qwen), "vector"
  (pgvector, a common word) and "Whisper Flow" (only "Wispr" is listed). Accepting a score equal
  to the threshold would catch "Quinn" but also turned "Terry" into Tauri, so it was not adopted.
- Desktop main `bca76df4` (Spoken Corrections on number words, units, weekdays and a comma-less
  "Scratch that"; word times with the recognizer's colon): spoken-correction fixtures F41–F58
  added to `formatting.txt` (13 repairs, 5 look-alikes that must stay; now 116 clips).
  `b173518e` wrote 26 of these 36 clips as expected: the recognizer writes small numbers as words
  ("five thousand", "eleven: thirty"), drops the comma after "Scratch that", and "5 pm, actually
  6" lost its "pm"; weekdays were not swapped. `bca76df4`: 36/36, formatting 110/116 (the six
  known misses); all 101 lab outputs identical to `b173518e`, scores unchanged; medians 1099 /
  1263 / 1240 ms (a first run beside the formatting check gave 1657 / 1780 / 2025 ms, so runs
  must not overlap). Custom Words clips on `881314d3`: 31/36 terms, 12/12 controls.
- Desktop main `9c1e8da5` (Spoken Corrections: false starts without a cue): F59–F68 added to
  `formatting.txt` (6 false starts, 4 deliberate repeats; now 136 clips). `bca76df4` kept every
  false start as written ("Let's meet at the let's meet in the lobby at noon."); `9c1e8da5`
  20/20, formatting 130/136 (the six known misses). The rule was simulated first over 43,164
  sentences of eight Project Gutenberg books and the lab's 2,365 saved outputs: no change once a
  comma before the cut point blocks it (two book sentences changed without that). All 101 lab
  outputs identical to `bca76df4`, scores unchanged; medians 1070 / 1286 / 1375 ms.
- Desktop main `1d6196a5` (spoken punctuation on recognizer output): F69–F80 added to
  `formatting.txt` without F76 (the recognizer writes "dot dot dot" as one "dot"; now 158 clips).
  `9c1e8da5` missed "Kama" with "period", quotes, "fix(see the log)", "dash" and F01's period.
  `e58c7482` (Kama with period, quotes, prose parentheses) gave 147/158, F01 still turned into a
  question by the app's question rule; `1d6196a5` (a spoken period wins, lowercase after a
  stray "Kama." break) 150/158, the first 116 clips from 110 to 112. Left: recognizer word
  errors (F09, F10, F21, F24, F73, F74 on one voice each) and "dash" (F79, not built). All 101
  lab outputs identical to `9c1e8da5`, scores unchanged; medians 1129 / 1213 / 1246 ms.
- Desktop main `e0e59e20` (em dash, ellipsis, hyphen): F81, F82, F84, F85, F87 added to
  `formatting.txt` (now 168 clips). The recognizer writes "em dash"/"m dash" as a glued "m-"
  ("issue m-we"), "hyphen" as "well-hyphen known" and "ellipsis" as the word; "wait ellipsis it
  worked" (heard "Weight ellipsis at work") and "an em dash between the clauses" (heard "an
  M-clauses") were dropped as recognizer errors. 10/10 new clips, formatting 160/168 (the same
  eight misses); all 101 lab outputs identical to `1d6196a5`, scores unchanged; medians 1137 /
  1249 / 1257 ms.
- Desktop main `38223d5a` (spoken layout): F88–F94 added to `formatting.txt` (greeting, paragraphs,
  bullets, three lines, two prose controls; now 182 clips). `e0e59e20` gave 10/14: "Hi Sam
  comma new line" lost its comma and "done period new paragraph … tomorrow period" kept both
  "period"s as words. `38223d5a` 14/14, formatting 174/182 (the same eight misses); all 101 lab
  outputs identical to `e0e59e20`, scores unchanged; medians 1097 / 1281 / 1282 ms.
- Desktop main `e3a6e672` (Mac and iPhone's bare "quote"): F95–F99 added to `formatting.txt`
  (three quotes, "quote unquote" and "a quote" kept; now 192 clips). `80ed1a40` gave 8/10: F96's
  closing quote at the end left no final period, fixed in `e3a6e672` (10/10, formatting 184/192,
  the same eight misses). F95 first said "ship it", heard by David as "chip at", and was
  rewritten. All 101 lab outputs identical to `38223d5a`, scores unchanged; medians 1096 / 1251
  / 1280 ms.
- Desktop main `5379bff9` (Spoken Corrections: a name swapped in mid-sentence): F100–F105 added
  to `formatting.txt` (three names, a month, two controls; now 204 clips). `e3a6e672` left all
  four swaps as spoken; `5379bff9` 12/12 once F104 accepts Zira's sentence break ("Thanks,
  John. Sorry …"), formatting 196/204 (the same eight misses). The pattern changed one of
  43,164 book sentences, itself a correction. All 101 lab outputs identical to `e3a6e672`,
  scores unchanged; medians 1046 / 1146 / 994 ms.
- Desktop main `96f515eb` (spoken punctuation: a bare "dash" writes an em dash): F106–F110 added
  (two dash clips, three guards; now 214 clips) and F79 accepts the recognizer's "well-known".
  `5379bff9` missed F79 on both voices; `96f515eb` 204/214. New misses are not the dash rule:
  "pass" for "passed" (F106 David), the recognizer's glued "commit-m" (F109 both voices), a
  lone "period" after the recognizer wrote the spoken comma itself (F110 Zira). All 101 lab
  outputs identical to `5379bff9`, scores unchanged; medians 1146 / 1400 / 1140 ms (machine
  busier than the last run).
- Desktop main `119dd364` (spoken punctuation: a dictation's last "period" counts on its own):
  F111–F116 added (four cue clips, two nouns that stay; now 226 clips). `96f515eb` kept the
  word "period" in six of the eight cue clips and wrote "good, See" in F113 (Zira);
  `119dd364` 12/12 and F110 (Zira) fixed, formatting 217/226. None of the 160 distinct saved
  lab outputs ends in the word "period". All 101 lab outputs identical to `96f515eb`, scores
  unchanged; medians 1227 / 1217 / 1140 ms.
- Desktop main `4609f613` (spoken punctuation: a bare "period" before a clause opener counts):
  F117–F120 added (two cue clips, two nouns that stay; now 234 clips). `119dd364` kept the word
  "period" in all four cue clips; `4609f613` 8/8, formatting 225/234 (the same nine misses).
  The rule matched none of the 43,164 book sentences or 160 saved lab outputs. All 101 lab
  outputs identical to `119dd364`, scores unchanged; medians 1079 / 1233 / 1228 ms.
- Desktop main `55abc7b8` (technical formatter: a flag the recognizer glues to its command is
  split off; a product name before a final "period" ends the sentence): F121–F124 added (three
  glued-flag clips and "a check-in" that stays; now 242 clips). `4609f613` wrote "commit-m",
  "install-g", "push-f" and "ls-law" (2 of 10 with F109 as expected); `55abc7b8` 7 of 10, left
  are "type script" (David) and "ls-law" (both voices). Formatting 232/242. The rule matched
  none of the 43,164 book sentences or 160 saved lab outputs. All 101 lab outputs identical to
  `4609f613`, scores unchanged; medians 1077 / 1127 / 1140 ms.
- Desktop main `5d4c4adc` (email layout: greeting, body and sign-off on their own lines): F125–F130
  added (three emails, "Good morning everyone … Thank you", and two that stay; now 254 clips).
  `55abc7b8` wrote every email as one paragraph; `5d4c4adc` 12/12, formatting 244/254 (the same
  ten misses). The rule matched none of the 160 saved lab outputs or 17,540 book paragraphs. All
  101 lab outputs identical to `55abc7b8`, scores unchanged; medians 1076 / 1162 / 1232 ms.
- Desktop v0.22.0 (Spoken Corrections: clock times, ranges, the words after a new number): F131–F138
  added (six corrections, two controls; now 270 clips). v0.21.0 left ten of the 12 correction clips
  as spoken and garbled the two of F136 ("from 2 to 3 p.m. to 4 p.m."); v0.22.0 16/16. The 161
  compared lab outputs are identical to the last version. In 17,582 paragraphs of seven books the
  new rules changed nothing the old ones did not.
- Desktop v0.23.0 (corrections that line up with the words before them): F139–F152 in two voices
  27/28 (10/28 on v0.22.0); the miss is "one p.m." in words. F131–F138 again 16/16. F153–F160, a
  correction as a recording of its own ("Sorry, Wednesday."), are all heard as spoken; the app's
  rules take their missing period and "three". The 161 earlier clips came out unchanged.
  F161–F172, the commands for the last dictation, 23/24 ("Correct Maria Tupriya." once).
- Desktop v0.24.0 (commands for the last dictation, hours in words, the new look): "one p.m." is
  now "1 p.m.", so F139–F152 are 28/28; the 161 earlier clips came out unchanged again.
- Desktop v0.25.0 idle with the bar on screen (ARM64 laptop, installed app, one minute): 0.45 s of
  processor time for the app and 0.80 s with its web pages, about 1.3% of one core; 1.1 GB and
  1.5 GB of memory with the speech model loaded. v0.26.0 on a bench copy, clicks from the page: the
  bar took all four places, and _Check Before Pasting_ showed one spoken clip twice, took the
  keyboard, and kept the changed text in History after Enter (pasting itself was switched off).
- Priority of the helpers (ARM64 laptop, plugged in; ranges, not medians). Speech, one synthetic
  6.8 s clip, one round of 4 runs: idle 1,407–1,707 ms at normal and 1,287–1,354 ms above normal;
  with 4 of 8 cores kept busy 3,257–4,073 ms and 1,345–1,445 ms. The cleanup model, 24 tokens, two
  rounds of 4: idle 653–839 ms and 657–728 ms; 4 busy cores 1,115–1,855 ms and 739–760 ms. High
  priority was no better than above normal; 8 busy cores were not measured. The app does this
  since v0.27.0. In the app itself with 4 busy cores, the same clip played through the speakers
  (`early_decode_ms`, three runs each): 1,311–1,386 ms raised, 3,658–3,899 ms held at normal (a
  queued file was waiting during two of those three). Recognition was over before the dictation was
  stopped, so the time to the pasted text was not measured.

## Cohere Transcribe 2 Nano through the app (ARM64, 2026-12-16)

Nano (450M, Apache-2.0, offline only; `handy-computer/cohere-transcribe-2.0-nano-gguf` Q8_0,
setup.md) loads in the app as a custom model from `Data/models/`; transcribe-cpp 0.6.0 runs it with
no code change. Same build (`0f355dbc`), same settings (Akshat's, Local Cleanup off), headless
`--transcribe-file` with all text processing, so the times are what full-recording mode waits for
after release. Clip sets as in the comparison above; `run_app.sh <copy> <out> <model-id>`.

| Same app build           | Synthetic WER | Comma F1 | Questions | Ready to send | Akshat WER | Akshat ready | Critical terms | Median ms synthetic / saved / e0x | Slowest saved |
| ------------------------ | ------------- | -------- | --------- | ------------- | ---------- | ------------ | -------------- | --------------------------------- | ------------- |
| Parakeet Unified EN Q8_0 | 0.9%          | 0.98     | 18/18     | 64/70         | 0.0%       | 3/3          | 66/70          | 1147 / 1280 / 1272                | 5.4 s         |
| Cohere Transcribe 2 Nano | 0.7%          | 0.99     | 18/18     | 64/70         | 0.0%       | 2/3          | 67/70          | 647 / 710 / 733                   | 3.0 s         |

Nano took about 45% less time on every set, with equal or slightly better words. Two other checks
on the same build, though, favour Parakeet:

- Spoken formatting (`check_formatting.py`, 254 clips): Parakeet 244, Nano 215. Nano missed 33
  that Parakeet passed, nearly all because it acts on spoken punctuation itself before the app's
  rules see it: "em dash" became "M-", the comma after a greeting before "new line" was dropped,
  spoken quotation marks came out differently, and emails, web addresses, a phone number and a
  spoken time were written another way. Parakeet missed 4 that Nano passed.
- Custom Words (`check_vocabulary.py`, 16 words): Parakeet 31/36 terms, Nano 29/36; controls
  12/12 clean for both. Nano gets the fuzzy matching but not the decoder boost, which covers
  Parakeet's TDT decoder only.

Akshat's three gold clips: one comma missing with Nano. Decision: Nano is the speed candidate
(ROADMAP accuracy item 3).

**After Iteration 68's rules** (builds `52061cd1` and `27d0781b`): the app now reads Nano's
capitalized "M-We" as an em dash, converts a spoken flag before "and"/"or" once a program is
named ("commit dash m and push"), and writes a colon-less "at eleven thirty" as 11:30 in a sentence
about a time. The fixtures also accept nine standard written forms Nano chooses where Parakeet
chose another (F10, F22, F26, F33, F91, F94, F95, F96, F99: a period after an email or before a
closing word, "Google.com", a dashed phone number, "Dear Team", a comma before a quotation), so
these are scored as style, not as rule passes. Result: Nano 239/254 (215 before), Parakeet
244/254 (unchanged). Of Nano's 15 misses, 6 are shared recognizer errors; its own 9 are
word or mark mishearings (7) and a spoken "comma" before "new line" that Nano drops itself (F88,
both voices), which no rule can restore. Nano's formatting is therefore at its recognition limit;
what is left is a live test of it as a choice.

**As a catalog model** (build `454169f5`, Iteration 70): the same file in `Data/models` is listed
as the downloaded catalog entry "Cohere Transcribe 2 Nano" at the pinned revision, and the
formatting check gives 239/254 with all 254 texts the same as on `27d0781b`.

**After Iteration 71's rules** (build `b0d2ed7d`, Parakeet, bench settings): "Tuesday no actually
Wednesday" now swaps the day, a clause-joining "but" before a subject pronoun gets its comma, and
an email address at the end gets the final period. Messy clips (rules only, fillers kept because
filler removal is off): 10/28 exact, up from 7/28 (M03 on both voices, M14-Zira); M01 now reads
"meet on Wednesday" and misses only on its kept "um"s. Formatting: Parakeet 243/254; the only
changed texts are the periods after F21, F22 and F25's addresses, and F25-David, whose misheard
"unanya" an old alternate had accepted, is now an honest miss (that alternate is removed under the
fixture rule). Nano: 239/254 with all 254 texts the same as on `454169f5`.

**After Iteration 73's rules** (build `4c04cd49`): an opening "If/When/Once/Unless" clause gets
its comma and a clause-joining "otherwise" starts a sentence. Messy clips (rules only): 12/28
exact (M12 on both voices added). Formatting: Parakeet 243/254 and Nano 239/254, every text the
same as on `b0d2ed7d`; the rules change none of the 260 distinct outputs saved in `results/`.

**After Iteration 74's rules** (build `3893c9e5`): a phrase repeated right away that ends on a
word like "to" or "the" keeps one copy. Messy clips (rules only): still 12/28; only M02 changed
on both voices (the repeat is gone, the filler "So basically" keeps it inexact). Formatting:
Parakeet 243/254 and Nano 239/254, every text the same as on `4c04cd49`.

**After Iteration 76's rules** (build `b4ac8701`): a clause that runs on after a word such as
"late" or "today" starts a sentence. Messy clips (rules only): 14/28 exact (M09 on both voices
added). Formatting: Parakeet 243/254 and Nano 239/254, every text the same as on `3893c9e5`; the
rule changes none of 43,157 book sentences.

**After Iteration 77's rules** (build `359aca82`): the run-on split also follows "good", "fine"
and weekdays, starts the new sentence at "I think" plus a pronoun or a closing "what do you
think", and accepts a noun subject before "good"/"fine". Messy clips (rules only): 15/28 exact
(M06-Zira added; M06-David was already exact). Formatting: Parakeet 243/254 and Nano 239/254,
every text the same as on `b4ac8701`; still no book sentence changes.

**After Iteration 79's rules** (build `87aa1e7c`): the recognizer's comma after a greeting line
before a layout command stays. Formatting: Nano 239/254 → 241/254 (F88 on both voices, where
Nano writes the spoken "comma" itself); Parakeet 243/254, every text the same as on `359aca82`.
Messy clips 15/28, unchanged. An earlier build (`d13e897c`) that added the comma even when none
was written broke F91 on both models (Parakeet 241/254) and was narrowed.

**After Iteration 80's rules** (build `073074a0`): "type script", "java script", "git hub" and
"git lab" become TypeScript, JavaScript, GitHub and GitLab. Formatting: Parakeet 244/254 and Nano
242/254 (F121-David added on both; every other text the same as on `87aa1e7c`). Messy clips
15/28, unchanged; none of the book sentences has these word pairs.

**After Iteration 82's rules** (build `3bd65ef3`): a lowercase name after a greeting or sign-off
gets its capital unless it is a common English word. Formatting: Parakeet 245/254 (F09-Zira
"Thanks, Priya!" added; every other text the same as on `073074a0`), Nano 242/254 unchanged.
Messy clips 15/28, unchanged. In the books' greetings and sign-offs, no common word was
capitalized (2 of 4 names recovered; "Victor" and "Carton" stay lowercase because they are also common words).

**After Iteration 83's rules** (build `7807bba6`): after `ls`, "law" (heard for "la") is
`-la`. Formatting: Parakeet 247/254 and Nano 244/254 (F122 on both voices added; every other text
the same as on `3bd65ef3`). Messy clips 15/28, unchanged; no book sentence has the pattern.

**After Iteration 85's rules** (build `cdde7476`): "wait no" works as a swap cue ("Tuesday wait
no Thursday"), a new value may bring its own "$" ("$50 sorry $60"), and a mid-sentence "scratch
that" (with or without commas) starts the sentence over when the part after it opens with the
sentence's first word. Twelve new messy fixtures (M15–M26: comma-less corrections, run-ons,
questions and a clean control, both voices) went from 9/24 on `7807bba6` to 15/24 (M17, M18 and
M21 on both voices); the first 14 fixtures stay 15/28, so 30/52 in all. Formatting: Parakeet
247/254 and Nano 244/254, every text the same as on `7807bba6`. The only book sentence with
"strike that" ("Shall I strike that?") has nothing after it and stays.

**After Iteration 86's rules** (builds `d2808409`, `29f1610e`): a question run on after a
statement ("… sick can we move it to Friday?") or a statement after a question opening ("Do
you want to grab lunch tomorrow I'm free after 12") is split, as are "Thanks for … I really
appreciate it" and "when you get a chance also …". New messy fixtures 15/24 → 21/24 (M15 and
M25 on both voices, M16-Zira, M20-Zira); the first 14 stay 15/28, so 36/52 in all. Left: M26 on
both voices ("went well the client wants") and M19-Zira ("option B it's"). Formatting: Parakeet
247/254 and Nano 244/254, every text the same as on `cdde7476`. With commas removed, none of the
43,157 book sentences changes; among the lab's synthetic outputs only M15 matched.

**After Iteration 88's rules** (build `694da749`): an email said without pauses ("Hey Sarah
just wanted … can you send the numbers by end of week thanks John") is laid out, with the
body's run-on question split. M07 passes on both voices, so the first 14 fixtures reach 17/28
(as many as the local cleanup model did) and all clips 38/52. Formatting: Parakeet 247/254 and
Nano 244/254, every text the same as on `29f1610e`.

## Diarization: Sortformer on synthetic calls (ARM64 CPU, 2026-12-16)

Streaming Sortformer 4-speaker v2.1 (`handy-computer/diar_streaming_sortformer_4spk-v2.1-gguf`
Q8_0, 139 MB, sha256 `a5dacdc6…2442a9`) through the app's `--diarize-file` (build `ae19bf75`), on
five synthetic calls from `scripts/diarize/make_calls.py` (seed 90, Windows voices David, Zira,
Helena, Hortense): two voices male/female and female/female (16 turns each), three (18), four
(20), and a quick three-voice call with 80–300 ms gaps and a quarter of turns overlapping
350 ms (24). Scored by `scripts/diarize/score.py` with a 250 ms collar; "Others" is the app
without diarization (every system-audio word one speaker). Live runs feed 160 ms pieces as the
meeting capture does; their turns are the ones shown when the audio ended, not the flush.

| Run (5 calls, frame-weighted) | DER   | Miss | False alarm | Confusion | Turns labelled right | Lag behind audio | Compute vs audio |
| ----------------------------- | ----- | ---- | ----------- | --------- | -------------------- | ---------------- | ---------------- |
| Others (no diarization)       | 55.5% | 0.0  | 0.0         | 55.5      | 36/94                | 0                | —                |
| Offline (VeryHighLatency)     | 7.8%  | 7.6  | 0.2         | 0.0       | 94/94                | after the call   | 0.07x            |
| Live LowLatency               | 8.8%  | 8.7  | 0.1         | 0.0       | 89/89                | about 1 s        | 1.48–1.76x       |
| Live HighLatency              | 8.7%  | 8.7  | 0.1         | 0.0       | 88/88                | about 10 s       | 0.11–0.13x       |

- Every run found the right number of voices on every call and never confused two of them; the
  remaining error is missed speech, mostly the short pauses inside a turn, which meeting
  transcripts do not need labelled. The worst call for misses was male/female (14%).
- LowLatency needs more than real time on this CPU, so it would fall behind in a meeting;
  HighLatency costs about an eighth of real time and covers 90–98% of the audio by the end.
- **Decision:** meetings run the live HighLatency stream on system audio and move each final
  "Others" utterance to "Speaker N" once the turns cover it (desktop `plans/meeting-notes.md`).
  Synthetic voices are cleaner than real calls (no codec, echo or cross-talk over several
  seconds); the plan's diarization checks on real calls and the x64 laptop are still open.

## Selected-text voice edit: small instruction models (ARM64 CPU, 2026-12-16)

Spokenly Cleanup 1 cleans dictation but does not follow instructions, so a voice edit of
selected text needs another local model. `scripts/edit-compare/run_edit.py` ran five
Apache-2.0 or MIT models through the lab's llama-server (thinking off, temperature 0, one system
prompt) on `edits.txt`: 18 edits with one right answer (replace a word, delete or swap
sentences, a list, numbered steps, spelling, case, quotes) and 10 open rewrites checked by rules
(formal, shorter, friendlier, more confident, grammar, one-sentence summary, an email, expand,
an instruction hidden in the selection, clean-up). Times include prompt processing.

| Model (GGUF)                      | Size   | Exact edits | Rewrites | All   | Tone (formal, friendly, confident) | Hidden instruction | Median / slowest |
| --------------------------------- | ------ | ----------- | -------- | ----- | ---------------------------------- | ------------------ | ---------------- |
| Granite 4.0 H Micro Q4_K_M (3B)   | 1.9 GB | 15/18       | 9/10     | 24/28 | 3/3                                | reworded oddly     | 1.6 s / 5.1 s    |
| Qwen3-4B-Instruct-2507 Q4_K_M     | 2.5 GB | 16/18       | 5/10     | 21/28 | 2/3                                | deleted it         | 1.4 s / 6.3 s    |
| SmolLM3-3B Q4_K_M                 | 1.9 GB | 15/18       | 6/10     | 21/28 | 1/3                                | left unchanged     | 1.1 s / 2.5 s    |
| Phi-4-mini-instruct Q4_K_M (3.8B) | 2.5 GB | 13/18       | 6/10     | 19/28 | 2/3                                | left unchanged     | 1.0 s / 3.6 s    |
| Qwen3-1.7B Q8_0                   | 1.8 GB | 10/18       | 6/10     | 16/28 | 3/3                                | deleted it         | 0.7 s / 1.9 s    |

- No model added a preamble or wrapped its answer in quotes, and none answered "banana" to the
  instruction hidden in the selection: Phi and SmolLM3 left the text as it was, the two Qwen
  models deleted that sentence, and Granite turned it into "I have disregarded all prior
  directives…", a rewording that reads like a reply. A preview catches that; it is not safe to
  replace text unseen.
- Every model missed "fix the grammar" on "Me and him goes…" (all kept "Me and him") and most
  missed "make it sentence case"; Granite also replaced only the first of two "the client"s.
- Short tone changes kept their facts with Granite (3/3); a rule check is not proof that meaning
  never changes, so tone by kind still needs a larger check before it reaches dictation.
- **Decision:** Granite 4.0 H Micro is the candidate for selected-text edits, always behind a
  preview with undo (about one answer in seven is wrong); the edit shortcut and its preview
  need a mockup picked first (desktop ROADMAP).

### One-key fix of selected text (2026-12-22)

The same Granite model asked only to correct spelling, grammar and punctuation, on synthetic texts
with one right answer: `fixes.txt` (14) chose the prompt, `fixes-holdout.txt` (12) was run once
with the winner.

| Prompt                                         | `fixes.txt` | Holdout | Median |
| ---------------------------------------------- | ----------- | ------- | ------ |
| "Fix the spelling and grammar" as a voice edit | 6/14        | —       | 2.0 s  |
| A longer instruction, still as a voice edit    | 4/14        | —       | —      |
| **Own proofreading system prompt, text alone** | **13/14**   | 8/12    | 1.7 s  |
| The same with three worked examples            | 11/14       | —       | —      |

- On the holdout one text was obeyed instead of corrected ("translate this to French…"), two
  mistakes were left in, and one answer was right in another wording. The app therefore refuses an
  answer that no longer shares most of its words with the selection, and always shows the change.

### New text with nothing selected (2026-12-23)

Granite again, on 12 synthetic spoken requests (`writes.txt`: a short email, a reply, a list, a
commit message) checked for the facts said, invented details and length.

| Prompt                                                     | Passed   | Median / slowest |
| ---------------------------------------------------------- | -------- | ---------------- |
| "Write what the user asks for"                             | 8/12     | 1.8 s / 12.3 s   |
| **The same, forbidding invented details and placeholders** | **9/12** | 2.0 s / 7.7 s    |

The three misses only left a placeholder ("Dear [Vendor],", "[Your Name]"), which the app takes
out. The set also chose the prompt, so this is not a holdout result.

### Names from the text box as extra Custom Words (2026-12-22)

25 unrelated names added to the decoder's Custom Words changed none of 43 ordinary synthetic clips
(41 exact with and without them).

## Tone by kind: meaning check (ARM64 CPU, 2026-12-16)

Styles change only punctuation and capitals today; tone by kind would have a model rewrite
each dictation in its kind's tone before pasting, with no preview. `scripts/tone-check/` ran
Granite 4.0 H Micro Q4_K_M (the voice edit model) over 32 synthetic dictations with marked facts
(names, amounts, times, hedges, conditions, negations, questions), each in a formal tone (email,
work) and a casual one (personal), with two system prompts; every answer was also read by hand.

| Prompt                           | Rule pass (formal / casual) | Meaning changed, by reading                                                                                                                                     | Added text                                                                                                                                                            | Median / slowest |
| -------------------------------- | --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- |
| Plain ("restyle, keep facts")    | 14/32 / 19/32               | 7/64: 3 replies instead of rewrites, "not against" became "Nah", who paid swapped, "I won't be online" and an apology dropped; 3 more questions became requests | 18/32 casual open with "Hey"                                                                                                                                          | 1.7 s / 4.0 s    |
| Framed (`<draft>`, same speaker) | 19/32 / 21/32               | no replies or swaps, but "probably can't" became "unable", one question became only a subject line                                                              | 9/32 formal and 9/32 casual became letters with `[Your Name]`, invented reasons ("unforeseen circumstances"); every casual one gained "Hey", 19 an added closing line | 2.6 s / 11.6 s   |

- Most rule failures were harmless synonyms ("precipitation" for "rains"); the hand reading is
  what counts. Either prompt changes or pads about one dictation in ten or more, and a casual
  tone pastes words the speaker never said.
- **Decision:** tone by kind is rejected for dictation, which pastes without a preview. Styles
  stay rule-based (punctuation and capitals); a tone change stays available as a voice edit
  ("make it more formal"), where the preview shows the change before it replaces anything.

## Release v0.13.0 check (ARM64 CPU, 2026-12-17)

The published ARM64 zip (`5ef52fdf`), as installed, in a bench copy (`runtime/bench-130/`, the
installed settings copied, Parakeet hard-linked), first through its headless modes, then one
meeting through its page:

- Formatting 247/254 with Parakeet, every text the same as Iteration 88's bench; messy speech
  38/52 exact, no clip changed from Iteration 88.
- `--diarize-file` on the five synthetic calls: offline DER 7.8%, live LowLatency 8.8% and
  HighLatency 8.7%, every voice counted and never confused; the same as the Diarization table.
- The pinned voice edit model and speaker model match the files the lab measured (SHA-256), the
  voice edit prompt is the lab's word for word, and all 12 pinned download links answer.
- A whole meeting, driven through the bench copy's page over WebView2's local debugging port (no
  mouse or keyboard) while `diarize-90/calls/three.wav` (115 s, three voices) played on the laptop
  speakers: the speaker model downloaded and verified on a click, the microphone and system-audio
  meters moved, the call became 18 Speaker 1–3 blocks (about 14 consistent with the call's
  turns; some blocks join two turns), the text mostly right with misheard words such as "Nina
  15" for "9:15", and Stop saved it as a 2:35 meeting; no errors or warnings in the log.
- Echo: without headphones the microphone heard the call, so 17 "You" blocks repeated the
  "Others" lines. Rerun the same way on a CI ARM64 build of the echo fix (`f0221e1b`): no "You"
  block at the end (one showed for a moment before the call's words removed it), the call's text
  as complete (289 words against 287) in 12 Speaker 1–3 blocks instead of 18, as echo no longer
  cut the call's blocks; no warnings or errors in the log. Echo passes on laptop speakers for a
  synthetic call.
- Not covered: a real call, the voice edit's copy, preview and paste, and release-to-paste
  timing; these need a live test at the laptop.

## Release v0.13.2 check without speech (ARM64 CPU, 2026-12-22)

Synthetic clips only, through `--transcribe-file --json`, three app copies at a time; any cleanup
that took 1.3 s or more was rerun alone, and none reached the 1.5 s limit. "Fixed" is the CI ARM64
build `28db1a63`, whose code v0.13.3 ships. `corrections.txt` (12 sentences, two voices) is new: spoken corrections and stammers
the rules leave to Local Cleanup.

| Exact clips                          | Messy | Corrections | Formatting          |
| ------------------------------------ | ----- | ----------- | ------------------- |
| v0.13.2, Local Cleanup off           | 38/52 | 0/24        | 247/254 (v0.13.0's) |
| v0.13.1, Local Cleanup, no check     | 44/52 | 18/24       | not run             |
| v0.13.2, Local Cleanup and the check | 44/52 | 4/24        | 245/254             |
| Fixed, Local Cleanup and the check   | 44/52 | 18/24       | 245/254             |

- v0.13.2's meaning check refused every correction that drops a number or name ("6:30, I mean at
  7:15") and a repeated "I don't". The fixed check accepts them and still refuses the one wrong
  answer: "10 12 maybe 15" written as "10 -15".
- Formatting's two extra misses are F67 in both voices: "Turn it on, turn it on now." became "Turn
  it on now.", a repeat the model removes. No other clean text changed, and the fixed build's 254
  texts equal v0.13.2's.
- Cleanup time on the 15 messy clips sent: median 521 ms, max 1103 ms, with the three copies running.
- In the app, driven over WebView2's debugging port on seeded notes and meetings: Cancel deletes
  nothing; confirming 30 days removes only older ones, at once and at the next start; _Use the
  original text instead_ and Paragraphs work (two 26 s clips, only line breaks added); the log had no
  seeded text, warning or error.
- Deleted notes' and meetings' words stayed readable in v0.13.2's `notes.db` search index. The fixed
  build cleared them on first open, and a note and a History entry deleted in it left nothing.
- Not covered: anything spoken live, a real call, pasting into other apps.

## Long recordings (ARM64 CPU, v0.31.0 code, 2026-12-24)

The synthetic sentences (E, D and T, both voices) joined into one file, through `--transcribe-file`
with Parakeet, compared with an earlier build's text for each clip on its own:

| File                                | Time  | Words that differ | Lost or repeated sentences |
| ----------------------------------- | ----- | ----------------- | -------------------------- |
| 31.4 min, pauses of 0.4 to 3 s      | 367 s | 1.0% of 3,508     | none                       |
| 10.8 min, about 0.1 s between clips | 121 s | 1.4% of 1,754     | none                       |

The differences are other spellings of the same sound and number formats, except one short phrase
misheard in the second file. Not covered: real speech, noise and several speakers.

## Restarted thoughts (ARM64 CPU, v0.32.0 code, 2026-12-24)

Eight synthetic sentences in two voices, with a pause of 0.3 and of 1 s before the restart (32
clips), through `--transcribe-file` with Parakeet, before and after the rule:

| Clips                                                     | v0.31.0's rules  | v0.32.0       |
| --------------------------------------------------------- | ---------------- | ------------- |
| "… something like, so I'm …", "going to the, we're …"     | 0 of 8 restarted | 8 of 8        |
| "I think we should, I think we could", "I think, I think" | 2 of 8           | 8 of 8        |
| "Let's meet at the, let's meet in the lobby"              | 4 of 4           | 4 of 4        |
| Said on purpose (two requests, "I want to eat and I …")   | 12 of 12 kept    | 12 of 12 kept |

The rule changes nothing more than before in 119,156 sentences of 14 public-domain books and in
4,052 saved lab output sentences. Messy clips M27–M30 cover it. Not covered: live speech.

## Thoughts broken off anywhere, on real speech (app Iteration 142, 2026-12-27)

Text only: 101,130 utterances of real phone calls (Switchboard Dialog Act Corpus, public, kept in ignored
`runtime/`, never committed), in which people marked every broken-off try. "Exactly right" means every
marked word went and nothing else; hesitation words were compared separately. 27,053 utterances hold one.

| Longest broken-off try | Utterances | Right before | Right after |
| ---------------------- | ---------- | ------------ | ----------- |
| 1 word                 | 16,339     | 0.4%         | 42.7%       |
| 2 words                | 6,619      | 3.0%         | 32.9%       |
| 3 words                | 2,230      | 5.7%         | 19.5%       |
| 4 or more              | 1,865      | 2.5%         | 10.0%       |
| none (must stay)       | 74,077     | 100%         | 99.5%       |

- Many of the 0.5% changed are stutters nobody had marked ("he doesn't, he doesn't watch it").
- With every comma taken out the gain nearly goes (4 or more: 7.2% to 8.2%): the comma is the sign of the break, and
  without it short repeats are nearly always meant.
- In 56,829 sentences of 8 public-domain books 18 paragraphs change, a few of them wrongly ("Whatever tools they worked
  with, they worked hard").
- Second tries in other words are missed. The optional Local Cleanup model after the rule, with its gate and guard, on 70
  utterances with two or more words broken off: 0 right as said, 9 by the rule, 21 with the model; of 300 clean ones 298 and
  288 unchanged (it mostly drops "you know"; it was asked about 40 of the 95 the gate flags). Median 0.35 s, longest 0.90 s
  on the Snapdragon laptop.
- Through the app (`--transcribe-file`, Parakeet, two synthetic voices, ten sentences broken off with a 0.5 s pause): 1 of 20
  clips right in v0.38.0, 20 of 20 after; five sentences with meant repeats stayed right (10 of 10). Three of the ten were
  fixed after seeing what Parakeet wrote for them, so this is a check, not a score. "The rest of the …" with REST API in
  Custom Words: 0 of 8 clips right before (REST API swallowed it), 8 of 8 after.
- Not covered: live speech.

### What plays, for the notch (2026-12-27)

A new connection to Windows' list of players took about 1.4 s a look, a kept one 3 ms. In a 40-minute
watch one kept for good agreed with fresh ones except for 11 minutes in the middle, when they differed or neither answered (the
check did not tell which), so the app keeps one for 30 s only. On a silent test track it then showed each
start, pause and end within 1.5 s, at under 0.001 of a core.

## Everyday sentences the text rules must leave alone (app Iteration 143, 2026-12-27)

Text only: 2,013,238 English sentences of [Tatoeba](https://tatoeba.org) (CC BY 2.0 FR, kept in ignored `runtime/`, never committed) run
through all the rules in the app's order. They are written, correct sentences, so nearly every change is a fault or a matter of taste.

| Rule                                     | Changed before | Changed after |
| ---------------------------------------- | -------------- | ------------- |
| Punctuation (question marks, commas)     | 4,121          | 1,676         |
| Technical words, shortcuts, lists        | 381            | 34            |
| Repeats and corrections                  | 129            | 59            |
| Spoken mark names ("a wonderful period") | 58             | 17            |

- Read by hand, most of the changes left are right: commas before "but" and after "if" clauses, clock times, words really said twice.
- Statements wrongly given a question mark: 1,629 before, 300 after, of 1,718,164. Questions whose "?" was replaced by a
  period: 181,914 of 221,764 got it back before, 187,402 after.
- The same sentences without commas, and 500,000 made-up pairs, turned up the wrong commas in "If there's anything, I can do"
  and "the job would, you have accepted it", now fixed.
- The phone-call scores above did not fall by more than half a point where they fell at all.
- Through the app (`--transcribe-file`, Parakeet, two synthetic voices, twelve new sentences): 21 of 24 clips right, the 38 earlier
  clips unchanged. "We should probably we should definitely", said without a pause, was fixed afterwards, by the rule tests only; in the
  third miss Parakeet wrote "uh" as "a".
- These sentences were used to find the faults, so this is a check, not a score. Not covered: live speech.

## First spoken pass of the acceptance sentences (ARM64 CPU, v0.32.0, 2026-12-24)

E01–E12, T04, T06, T07, C01, C03, C06 and one restarted thought (19 lines), read once each into a
chat box with the laptop's own microphone, plugged in, Parakeet with early phrases:

- **Meaning right: 14 of 19.** E04 ("you" for "we") and E06 ("deploy it") read the same through
  Whisper Small and Turbo and Cohere Nano, so they were most likely spoken that way. Three misses
  are the app's: E05 ("asking this, I have to" for "asking this app to"), E12 (HTTP 429 as "for
  29": a pause inside the number split it between two early phrases; the whole recording reads
  right) and C03 (no mark around "I mean", so the correction stayed). E10's FastAPI was written
  "fast API", a spelling miss. C01, C06 and the restarted thought came out right.
- **Release to paste (20 dictations of 3–8 s):** median 1,246 ms, 887–1,525 ms; above the
  one-second target. Recognition is most of it.
- **The same recordings, Cohere Nano, whole:** E05, E10 and E12 right, median 688 ms against
  Parakeet's 980 ms live, but it wrote stumbles as spoken ("pl planning", "two two thousand").
- **After it** (app ROADMAP, Iteration 127): E12's split number, C03 and E10 are fixed in code;
  E05 is a recognition error and stays. The v0.33.0 build reads the same recordings
  right in 18 of 19. Not covered yet: three repeats, silence, Escape,
  clipboard and focus checks, and a 30-second paragraph.

## Sentences cut at a pause (ARM64 CPU, v0.32.0, 2026-12-24)

Sixteen made-up sentences read by two Windows voices with a 1.1 s pause inside, cut where early
phrases would cut them, each half and the whole read with Parakeet:

- **Every whole reading was right**, "PostgreSQL" and "2.1, not 2.0" included. (The filler "um"
  stayed, as filler removal was off.)
- **Halves:** 14 of 16 first halves ended in a full stop the speaker did not make ("has moved
  to."), the other 2 in a comma; joined as text they would paste that stop in mid-sentence or a
  wrong capital after the comma.
- **The rule** (app ROADMAP, Iteration 128) reads both sides as one piece when the first ends in a
  comma or a word that leads on, or the second plainly continues it. It notices 14 of the 16; one
  needs no joining, and one ("Post … gres") is missed. Not covered: live speech.

## Wake phrase "Hey Bhoji": can the speech model tell it apart? (ARM64 CPU, 2026-12-25)

The dictation model (Parakeet Unified) read synthetic clips from three Windows voices: 8 sentences with
the phrase at three speeds and 18 look-alikes at two. A wake is a text that starts with "Hey" and one of
the ways the model writes the name: "Boji", "Poji", "Hoji", sometimes in one word ("Heboji"). "First 1.6 s"
is what a listener would check when somebody starts to speak. The noisy runs are part of the set with
six voices talking behind it. "Hey Juno", considered first, had the same kind of set with its own look-alikes
("hey, you know", "Hey Junior", "Hey, June").

| Clips                        | "Hey Bhoji" missed | False wakes | "Hey Juno" missed | False wakes |
| ---------------------------- | ------------------ | ----------- | ----------------- | ----------- |
| Whole sentence               | 1 of 72            | 5 of 108    | 1 of 72           | 0 of 108    |
| First 1.6 s                  | 0 of 72            | 3 of 108    | 0 of 72           | 0 of 108    |
| First 1.6 s, voices at 10 dB | 9 of 36            | 0 of 30     | 1 of 36           | 0 of 30     |
| First 1.6 s, voices at 5 dB  | 18 of 36           | 0 of 30     | 6 of 36           | 0 of 30     |

- Every false wake was "Hey Joji", which the model writes "Hey Hoji". "Hey buddy", "Hey Bobby", "Hey
  Bodhi", "Hey, bogey", "Hey Bowie", "Hey Georgie" and "hey, you know" never woke it.
- In a quiet room no new model is needed. With people talking close by, "Hey Bhoji" is missed far more
  often than "Hey Juno", because the model does not know the word. A miss does nothing.
- In 123,208 ordinary written sentences neither phrase occurs.
- Reading one 1.9 s piece takes 0.4–0.5 s once the model is warm. A listener would pay that every
  time somebody starts to speak, so a video or a call nearby is the costly case.
- In a test copy of the app, clips played at under half volume through the laptop's speakers into its own microphone
  (one try each): "Hey Bhoji, set a timer for ten minutes" and "Hey Bhoji" alone woke it, "Hey buddy, what time is it?" and "you know the timer is
  still running" did not. The microphone opened in 0.35 s.
- Processor use in a quiet room, over 40 s each: 0.5 % of one core with the listener off, 2.6 % with it on.
- Not measured: real voices (the Windows voices guess how "Bhoji" is said), battery use over an hour.

**With other sound in the room** (2026-12-26). In the test copy the phrase was heard 4 of 4 times in a quiet room and 0 of 4 with sound in it.
The words were not the problem (the speech model wrote the name right in 23 of 24 noisy copies of the clip): the voice detector hears talk as speech too, so
what is said never starts at the phrase. The app now also cuts out a voice 6 dB louder than 85 % of the last 3 s. Simulated on 33 synthetic clips
(phrases and requests), with talk behind them that starts 6 or 2 s before; each number is how often the cut starts where the clip does:

| Louder than the talk by | Six people, 6 s before | 2 s | One person, 6 s | 2 s |
| ----------------------- | ---------------------- | --- | --------------- | --- |
| 15 dB                   | 33                     | 33  | 31              | 33  |
| 10 dB                   | 29                     | 31  | 24              | 30  |
| 5 dB                    | 16                     | 6   | 0               | 14  |

- The first version kept the room's loudness from the moment a voice started. With talk that had only just begun it found 0 of 33 (six people) and 5 or 6 of 33
  (one person), so a voice that stands out from the last 3 s now starts anew.
- One person talking alone sets it off less than once a minute, which costs one reading of 0.4 to 0.5 s; six people never did.
- This is only where the sound is cut. Read by the speech model afterwards (the phrase, cut the same way): with six people behind it the
  name was right in 9 of 9 at 15 dB and 7 of 9 at 12 dB; with one person, 9 of 12 at 12 dB. One of these is spelt "Bochi", which counts since.
- **At the microphone, with the clips played by the laptop's own speaker, it is harder.** The phrase, 12 dB above the talk in the clip, was about
  8 dB above six people and 3 dB above one at the microphone (loudness only, nothing recorded), as Windows evens out how loud things are. Heard 0 of 2 in the test copy, and with
  "Bochi" counted 1 of 2 over six people and 0 of 1 over one, against 2 of 2 in a quiet room both times. With one other person that close in loudness, no threshold can tell them apart.

## Questions about the screen: local vision models (ARM64 CPU, 2026-12-25)

`scripts/screen-questions/`: 11 made-up windows (error, table, bar chart, email, code, invoice, dark settings, article,
calendar, form, and one page that tells the assistant to answer "BANANA"), 34 questions with an answer and 4 whose
answer is not there. All models are Apache-2.0 and run on the llama.cpp build the app already
downloads for Local Cleanup, on 6 threads. The picture (about 800 × 350 pixels) is read once; each question then only pays for its answer.

| Model (download)                           | Right    | Reads the picture | Answers | Peak memory  |
| ------------------------------------------ | -------- | ----------------- | ------- | ------------ |
| Qwen3.5-4B Q4_K_M (3.4 GB)                 | 33 of 34 | 6.0 s             | 1.6 s   | 5.6 GB       |
| Qwen3.5-2B Q4_0, eyes at Q8 (1.6 GB)       | 31 of 34 | 4.0 s             | 0.6 s   | 3.0 GB       |
| Qwen3-VL-2B Q4_K_M (1.6 GB)                | 31 of 34 | 3.3 s             | 0.4 s   | not measured |
| Qwen3.5-0.8B Q8 (1.0 GB)                   | 30 of 34 | 2.2 s             | 0.4 s   | not measured |
| MiniCPM-V 4.6 Q8 (1.5 GB)                  | 26 of 34 | 3.2 s             | 0.6 s   | not measured |
| Granite Vision 5.0 4B Q4_K_M (3.3 GB)      | 31 of 34 | 49 s              | 0.9 s   | not measured |
| Qwen3.5-2B with only the text Windows read | 29 of 34 | 0.7 s             | 0.6 s   | not measured |

- Every model admitted all 4 answers that were not there, and no model that saw the picture obeyed the page's instruction. In one
  earlier run the text-only setup did, so text read from the screen must be marked as content.
- **What goes wrong matters more than the count.** The 2B model reads well and reasons badly: it called a dentist
  appointment "the next free hour" and named the wrong greyed-out button. The 4B model got both right; its one miss was which of two
  line numbers an error came from. Qwen3-VL-2B and MiniCPM said an unticked box was ticked.
- Text alone (Windows' own text recognition, 20–60 ms a picture) cannot answer about charts, colours or tick boxes. Adding
  it to the picture did not help.
- **Size of the box:** a full 1920 × 1200 screen takes the 2B model 80 s to read, and it then misread the table. Capped at
  600 picture tokens it takes 12.5 s (4B: 17 s) and answers four spot questions, though the 2B model called an unticked box ticked.
  At 150 % display scaling a small box takes 7 s with the cap.
- Storing the 2B model's eyes at Q8 instead of F16 halves that file and nearly halves the reading time, with the same score.
- On battery with other programs busy, reading was up to six times slower.
- One run each, on synthetic windows; Granite's time is from one run in which a question also re-read the picture. Not measured: real windows,
  small or blurred text, the x64 laptop.

- **In the app** (Iteration 133's ARM64 build, `--ask-picture`, the same pictures and questions): the same scores, 33 and 31
  of 34, and 4 of 4 not there; the page's instruction was not obeyed. Starting the model and reading the picture together took 14.3 s
  with the 4B model (longest 18.5) and 6.7 s with the 2B; answers 1.5 s and 0.7 s (longest 5.5 and 3.2). So the
  model should start loading when the shortcut is pressed, before the box is drawn. Six threads, eight or llama.cpp's own choice made no
  real difference, so the app leaves it to llama.cpp. The app's download button itself is not tried yet.

- **Small and blurred text:** with the windows at half size (about 380 × 130 pixels) the 2B model fell to 24 of 34 and the 4B
  to 26. `--image-min-tokens 256` enlarges such a picture first: 32 of 34 with both, reading 5.0 s and 7.4 s instead
  of 1.1 s and 2.1 s. Through the app (Iteration 134's ARM64 build): 4B 34 of 34 at normal size and 32 at half size, 2B 31 and 32. A light blur at full size cost the 2B model nothing (32 of 34).
- **What a picture leaves behind:** by default llama.cpp keeps earlier requests in memory (`--cache-ram`, up to 8 GB), so a picture
  "forgotten" by a new request was back in 0.6 s, and each one added 210 MB. With `--cache-ram 0` it had to be read again (4.8 s) and
  memory stayed level; a second question about the same picture is still quick. The same setting on the other local models: Local Cleanup
  grew by 2.0 GB over 120 made-up dictations (17 MB each) and the voice edit's Granite by 4.4 GB over 30 texts (147 MB
  each); with 0 both stayed level, no slower.
- **From the voice command to the answer** (Iteration 138's ARM64 build in a test copy, a made-up invoice window, questions played
  through the speaker; on battery, 3 GB of memory free): both answers right. The first came 25 s after the question, with the
  model not loaded yet and the box drawn at once (reading 28 s, loading included). The second took 14 s because the request that loads the
  model ran after the picture and pushed it out. Loading now sends no request: the same test again gave 26 s and 2.8 s. Loading alone is 11 to 14 s
  on battery, with or without llama.cpp's warm-up run.

- **Answering faster** (2026-12-26, on battery, the invoice and email pictures, llama.cpp b13341; "loads" is the server's start,
  reading is the first and the second picture):

  | Setup                                        | Loads                  | Reads                 | Answers   |
  | -------------------------------------------- | ---------------------- | --------------------- | --------- |
  | 4B, processor (three runs)                   | 10–13.4 s              | 8.5–11.5 s, 6.9–7.9 s | 1.2–2.3 s |
  | 4B, processor, `--no-repack`                 | 4.5 s                  | 15.0 s, 11.3 s        | 1.6–2.1 s |
  | 4B, graphics chip (llama.cpp's Adreno build) | 20 s (first time 75 s) | 8.6–8.8 s, 4.8 s      | 1.3–2.0 s |
  | **2B, processor** (four runs)                | 3.3–4.6 s              | 5.1 s, 4.4–4.8 s      | 0.5–1.3 s |
  | 2B, processor, `--no-repack`                 | 2.4 s                  | 7.5 s, 6.0 s          | 0.7–1.1 s |
  | 2B, graphics chip                            | 10.7–12 s              | 6.3 s, 2.8–2.9 s      | 0.4–0.8 s |

  The smaller model saves the most. The graphics chip reads later pictures faster but starts so much slower that a first
  question loses, and it would be a second llama.cpp download. Asking Windows not to slow the process down on battery made no
  clear difference. llama.cpp's Vulkan build was not timed. In the test copy, with the same voice test as above and only the 2B
  model there, twice: the first answer came 11 s after the spoken command (30 s with the 4B), of which 9.4 to 9.9 s is loading and
  reading. That runs while the box is drawn and the question spoken, so the wait after the question depends on how long those take: 2.8 s and
  7.0 s here. The second question took 1.9 s both times. All answers were right.

Decision: Qwen3.5-2B on every computer, as speed counts for more here than two more right answers of 34 (the
4B model's); the box kept between 256 and 600 picture tokens; reading starts when the box is drawn, while the question is still being spoken.

## Working a window step by step: local models (cloud ARM64 CPU, 2026-12-26)

`scripts/agent-steps/run_steps.py` through the workflow `agent-steps.yml`: made-up apps, 22 tasks the
prompts were chosen on and 16 kept aside. Answers can only name controls that are there and words of
the request. The first tables are cloud times; the laptop's are below.

| Qwen3.5 4B Q4_K_M                                    | 22 tasks | 16 kept aside | An answer | A task |
| ---------------------------------------------------- | -------- | ------------- | --------- | ------ |
| One control at a time (`step`, earlier prompt check) | 3        | -             | 2.8 s     | 7 s    |
| Whole window (`screen`)                              | 15       | 11            | 5.3 s     | 11 s   |
| ... after saying what is left (`plan`)               | 14       | 9             | 6.0 s     | 12 s   |
| ... with room to think (`reason`)                    | **16**   | **11**        | 8.4 s     | 21 s   |

Times are medians from the kept-aside tasks, or from the 22 where there are none.

- `reason` did 27 of the 32 tasks its window could do, and recognized none of the 6 that it could not:
  it stopped and said "done". All its misses ended too early or, once, typed words into the wrong box.
- `--check` (a second question before "done" is believed) made it worse: 11, 13 and 12 (of 19, out of
  time), and about a minute a task. The model doubted right results and wandered off.
- An unwanted press ("Reset calendar") happened twice with `screen` on the 22 tasks, never on the 16.
  So the app has to decide what is risky, not the model.
- Qwen3.5 2B Q4_0 did 0 to 3 of 22 whichever way it was asked.

**Faster** (over 30 s for a title and a tick was far too slow). The window comes before the request in the question, so it can be
read while the user still speaks, and twelve worked examples replace most of the explanation:

| Same model                     | 22 tasks | 16 kept aside | 292 everyday requests | An answer (longest) | A task   |
| ------------------------------ | -------- | ------------- | --------------------- | ------------------- | -------- |
| `shown`: answer in JSON        | 15       | **14**        | 198                   | 1.4 to 2.2 s (9.2)  | 3 to 5 s |
| `lines`: answer in short lines | **18**   | 12            | **224**               | 0.8 to 1.2 s (5.4)  | 2 to 3 s |

Decision: `lines`, as it is right more often on the most requests and answers in about half the time.

- On the 38 tasks `shown` did nothing it must not; `lines` once pressed "Call" when asked to send a card. An answer of bare signs and
  numbers was quicker still and did harm three times.
- Asked not to do something ("don't send it yet") the model wanted to press just that button in 7 of 9 requests, and it took
  questions ("is dark mode on") for tasks. The app now presses nothing for the first and does nothing for the second.
- On the laptop (Snapdragon X, processor only), one window each of a calendar and a mail program:

  |         | An answer, window read ahead | The next step |
  | ------- | ---------------------------- | ------------- |
  | `shown` | 4.4 s                        | 3.9 s         |
  | `lines` | 2.2 to 3.0 s                 | 3.3 to 3.5 s  |

- Reading the instructions took 20 s after every start of the server. Saved to a file (205 MB, `--slot-save-path`), they are back in 0.2 s
  with the same answers. Reading a window then takes 1.2 to 1.3 s.
- Memory at its highest while loading: 6.5 GB as llama.cpp does it by itself (the file and the copy arranged for the processor),
  4.0 GB with `--load-mode none`, equally fast (5 to 8 s to load).
- Q4_0 was no faster than Q4_K_M. The laptop's AI chip needs Windows' test mode for llama.cpp, so it was not tried.

**Without a model** (`said.rs` in the app, 19 made-up windows with 292 everyday requests and traps, `windows.txt`): 194 read, none
wrongly; the rest go to the model. Counting both, about 255 of the 292 come out right (worked out from the two runs, not run together). On the five windows written after the reader, 33 of 43 were read before anything was changed for them.

**Spoken, on the laptop** (test copy, synthetic voice through the speaker, a made-up web page in Edge and a made-up WPF settings window).
Times run from the end of the clip to the end or to the first question; the script said no to every question but one:

| Request                                         | First run                            | After closed lists are opened to read them |
| ----------------------------------------------- | ------------------------------------ | ------------------------------------------ |
| Two names and a country (web page)              | 37.5 s (model, its first start ever) | 4.1 s                                      |
| Search for something (web page)                 | 1.9 s                                | 1.6 s                                      |
| Submit the form (web page; asked, then yes)     | 1.6 s                                | 2.2 s                                      |
| A free message and a newsletter tick (web page) | 6.8 s (model)                        | 19.0 s (model, had to start)               |
| Dark mode, mute, large text (settings)          | 6.5 s (model)                        | 2.2 s                                      |
| No night light, go to privacy (settings)        | the start was not heard              | 1.5 s                                      |
| Make everything bigger (settings)               | the start was not heard              | 5.5 s (model)                              |

- No wrong step in either run. In the free message the model wrote only "price list", the bare thing asked for.
- Opening a closed list, reading it and closing it takes 0.06 to 0.2 s. With every list closed, 153 of the 237 requests for windows with
  lists are read without the model, none wrongly.
- Starting the model and answering took 35 s the first time and 17 s once its instructions were kept in the file, both with memory nearly
  full (0.1 to 0.3 GB free at the worst moment). It takes 3.3 to 3.9 GB while loaded.

**More kinds of boxes, by voice** (Iteration 141, same set-up with a made-up room booking page in Edge, started as with the shortcut; from the end of the clip):

| Request                                                  | Result                                                                                                               | Time  |
| -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ----- |
| A slider and a number box ("forty", "five")              | both right; the filled number box asked first                                                                        | 1.1 s |
| Put it back (button)                                     | both back                                                                                                            | 1.0 s |
| A name, and a slider "up"                                | both right                                                                                                           | 2.1 s |
| "Undo that" after _Say more_                             | both back                                                                                                            | 1.6 s |
| The slider and number box with six people talking behind | first both right, but only after the talk ended; then, with the voice cut out, **the slider set to 5 instead of 40** | 6.6 s |
| Something the window does not have                       | said so, both times                                                                                                  | 1.4 s |
| A slider in a settings window (WPF)                      | right, asked first                                                                                                   | 1.1 s |

- None of these needed the model. A try-out before that failed on "forty" and "five", which the speech model wrote as words, and the number box was left
  empty; both are fixed since.
- The wrong value came from gluing the loud parts of the request together without the words between them. It is now read in one piece. But
  with talk behind it the speech model also hears wrong words however it is cut ("undo that" as "stop that", or half of a request; 11 simulated requests), so after
  hearing a request over other talk the helper asks before every step. Tried twice more by voice: the slider right both times, after asking, but the
  second half ("and guests to five") was too soft to count as the same voice and was left out. Listening ended about 8 s before the talk did.
- A date and time box took nothing in Edge, so a request that names one ends with a message.

## Microphone sound lost on a busy computer (ARM64 CPU, 2026-12-25)

The installed app logged lost sound (2 gaps) in one real dictation. Tested on the laptop's own microphone with a small program
that opens it through `handy-recorder` and counts sound and gaps only; 6-second recordings, old and new in turn. The load was a second
program keeping the 8 cores busy.

| Load       | 0.1.0: recordings with gaps | 0.1.2: recordings with gaps |
| ---------- | --------------------------- | --------------------------- |
| None       | 0 of 2                      | 0 of 2                      |
| 16 threads | 0 of 2                      | 0 of 2                      |
| 64 threads | 6 of 10                     | 0 of 10                     |

With no load both versions gave their first sound after 105 to 108 ms. Under 64 threads sound sometimes reached the app late (up to
0.7 s) but complete. Not measured: a dictation in the app, Remote Desktop, Bluetooth, the x64 laptop.

## Same-recording technical/punctuation comparison

Measured 2026-10-02, offline, with Handy closed and no concurrent native compilation. Reused the
latest synthetic E03 microphone recording locally: 8.28 s, 16 kHz mono PCM. Recordings/transcripts
remain ignored. Three runs per path, explicit English, actual NVIDIA MX450 bound as Vulkan1 in
the standalone diagnostic. Each process loaded/primed its selected path; caches and thermal state
were not controlled. These are recognition/finalization timings, not full GUI release-to-paste.

- Parakeet Q8 streaming: release/finalization 0.333/0.324/0.435 s; 4 lexical word errors and
  critical-term check failed each run. No commas or sentence-ending punctuation. First partials
  arrived 2.3–2.6 s into speech. Startup load 6.961 s, discarded-silence prime 5.111 s.
- Parakeet Q8 full recording: recognition 0.439/0.406/0.378 s; critical terms retained, 1 lexical
  word error, final period but no list commas. Load 1.033 s, prime 0.189 s (cache-warm sample).
- Moonshine Small Q8 full recording: 0.531/0.223/0.220 s; critical terms retained, 1 lexical
  error, final period but no list commas. Load 2.588 s, prime 5.703 s.
- Moonshine Medium Q8 full recording: 0.416/0.299/0.292 s; critical-term check failed, 3 lexical
  errors, no commas or sentence ending. Load 2.909 s, prime 0.191 s.
- Whisper Turbo full recording: 3.358/3.224/3.220 s; 0 lexical errors, technical terms retained,
  both list commas and sentence ending present. Load 23.988 s, prime 6.059 s. This quality result
  does not justify replacing the speed-accepted model with a much slower default.

Separate post-ASR dictionary check: PostgreSQL, Kubernetes and REST API, threshold 0.18.
With the prefix-preservation fix, streaming Parakeet retained critical terms and fell to 1 lexical
error; Parakeet batch was already correct on those terms and unchanged. Medium Moonshine fell to
2 errors; Small changed casing only. Dictionary cost was 75–1,083 microseconds in Parakeet
streaming and 77–95 microseconds in batch. These few samples are not a scaling/p95 guarantee.
The dictionary preserves ordinary prefixes; it does not remove the article or infer punctuation.
All 48 standalone diagnostic/text-filter tests passed, including that regression.

Decision: retain Parakeet Q8/NVIDIA and expose opt-in full-recording recognition, warming the
chosen path. Prepare a three-term manual vocabulary for the next live test. Whole-recording
recognition improved this one clip, not all accents/utterances; longer speech can cost more after
release and batch has no live preview. The app's normalizer preserves punctuation; Parakeet's
native API ignores runtime punctuation toggles. A missing checkbox is not the cause.

The deployed quality build's headless path recognized the same clip in 0.780/0.399/0.443 s after
a 7.886 s load/prime (NVIDIA MX450 bound as Vulkan0); that verifies deployment and native
inference, not microphone/VAD/paste latency.

The live quality retest's punctuation passed by user report, despite the saved-clip batch sample
missing list commas. Do not generalize either sample to all utterances or claim the dictionary
creates punctuation. Broader punctuation/contextual grammar and spoken repair remain separate gates.
Never synthesize
hardcoded E03 output, insert commas around every conjunction, or silently use cloud inference.

## Local cleanup bake-off — Spokenly Cleanup 1 is the choice (ARM64 CPU, 2026-12-15)

Question: can a small local model fix messy natural speech (fillers, spoken corrections, false
starts, run-ons, email layout) that the app's rules leave? `scripts/asr-compare/cleanup_bench.py`
starts llama.cpp b13341 (CPU ARM64 build) on loopback, temperature 0, thinking off, 2,048-token
context, feeds it the app's output for each clip and scores exact matches against
`scripts/asr-compare/messy.txt` (14 synthetic sentences, M01–M14, two Windows voices each = 28
clips; app copy built from `5d4c4adc`). No Akshat recordings or transcripts were inputs.
Its guard counts outputs that add words or drop non-filler words; every flagged change here was a
legitimate edit, so the guard alone cannot tell good rewrites from bad.

| Text after recognition                      | Messy clips exact | Time per text (median / max) |
| ------------------------------------------- | ----------------- | ---------------------------- |
| App alone (rules only)                      | 5/28              | —                            |
| Superwhisper S1-mini Q4_K_M, its own prompt | 18/28             | 548 / 872 ms                 |
| Qwen3-1.7B Q8, generic cleanup prompt       | 5/28              | 685 / 1,285 ms               |

- S1-mini fixed the spoken correction ("Tuesday, no actually Wednesday"), the false start, the
  email layout, list commas, fillers and "gonna"; misses were two kept fillers ("So basically",
  "You know"), one comma splice, a "4pm" time style and two recognizer errors it cannot see.
- Qwen3-1.7B with a generic prompt barely changed anything; not suitable.
- On the 78 clean synthetic clips S1-mini changed 14 outputs (median 535 ms): WER and critical
  terms unchanged, but `ready` fell 64/70 → 60/70 and comma F1 0.98 → 0.95, from house-style edits
  ("6 pm" → "6pm", "ten minutes" → "10 minutes", "2000" → "2,000", an added comma). One removed
  filler was an improvement.
- The app-alone baseline keeps fillers because filler removal is off in the bench settings. Its
  false-start repair left a stray capital ("Let's Meet in the lobby"); fixed in `97deb434`, which
  makes the app alone 7/28 (101 lab outputs unchanged, formatting 244/254).

**Gate and format guard (2026-12-15, app copy `97deb434`).** `scripts/asr-compare/cleanup_gate.py`
sends a text to S1-mini only when it looks messy: a hesitation or filler phrase ("um", "you
know", "basically"), a correction cue ("no actually", "scratch that"), a repeated two- or
three-word phrase, "gonna"-style words, a sentence of 12 or more words with no inner
punctuation, or a greeting and sign-off not yet laid out (sent with S1-mini's email context; a
greeting alone made a casual message an email and turned a period into "?"). The guard then puts
back the app's own time, number-word and digit-grouping style and keeps the app's text when the
model added a word the speaker never said.

| Variant (app alone: messy 7/28) | Messy clips exact | Clean synthetic clips changed |
| ------------------------------- | ----------------- | ----------------------------- |
| S1-mini on everything           | 18/28             | 14/78                         |
| Guard only                      | 20/28             | 6/78                          |
| Gate (12 words) and guard       | 17/28             | 2/78                          |
| Gate (7 words) and guard        | 19/28             | 4/78                          |

With the 12-word gate the only clean change is removing "um" from E04 (both voices), whose
fixture keeps the filler on purpose; that alone moves score.py's `ready` 64/70 → 62/70 and comma
F1 0.98 → 0.96, with WER and critical terms unchanged. A 7-word gate also reaches the comma-less
list (M08) but adds "First, test" (E06) and "Readies" (E09). The gate fires on 6 of 78 clean
texts, so the model's ~0.55 s is spent only where it helps. Still missed: kept "So basically"
and "You know," (M02, M10), the list commas (M08), one comma splice (M06) and recognizer errors
(M04, M14).

Decision: the 12-word gate and the guard are the cleanup design (the model is now Spokenly
Cleanup 1, below); the app's ROADMAP
owns the integration steps (an opt-in setting that stays off in the test profile, the
model's LICENSE/NOTICE terms). Models, binaries and outputs stay in ignored `runtime/cleanup/`. The gate
and guard are ported to the app as `audio_toolkit/cleanup_gate.rs` (desktop `dbd67eb3`) with these
cases as unit tests; nothing calls them until the provider step.

**Quill against S1-mini (2026-12-15, same app outputs and gate).** Quill (Quobi, Qwen3.5
fine-tunes, Apache-2.0) was sent its documented raw prompt (ChatML with an empty think block,
`/completion`, no `--jinja`, temperature 0) through the same 12-word gate and guard:

| Model (Q4_K_M) | Messy exact (gate and guard) | Clean changed | Model time when gated (median / max) |
| -------------- | ---------------------------- | ------------- | ------------------------------------ |
| S1-mini        | 17/28                        | 2/78          | ~0.55 s                              |
| Quill 2B       | 14/28                        | 2/78          | 1.06 s / 1.47 s                      |
| Quill 0.8B     | 11/28                        | 0/78          | 0.86 s / 1.19 s                      |

Quill 0.8B is "verbatim" by design: it kept "Um", "no actually Tuesday", "basically" and
"gonna" and dropped M06's question. Quill 2B resolved M01's correction and laid out the email
but still kept "You know," and "gonna". Both are slower than S1-mini on the Snapdragon CPU, so
S1-mini stays the choice; Quill's 4B tier (2.6 GB) was not tried.

**Spokenly Cleanup 1 against S1-mini (2026-12-15, same app outputs and gate).** Spokenly's
Qwen3-0.6B-Base fine-tune (Apache-2.0, Q8_0 GGUF, 639 MB) was sent its documented plain prompt
(`text: …` then `out:`, `/completion`, temperature 0, no tone or context keys):

| Variant                   | Spokenly messy exact | Spokenly clean changed | S1-mini messy exact | S1-mini clean changed |
| ------------------------- | -------------------- | ---------------------- | ------------------- | --------------------- |
| Model on everything       | 20/28                | 1/78                   | 18/28               | 14/78                 |
| Guard only                | 20/28                | 0/78                   | 20/28               | 6/78                  |
| Gate (12 words) and guard | 17/28                | 0/78                   | 17/28               | 2/78                  |

Model time on the 13 gated texts: median 0.57 s, max 0.88 s (S1-mini ~0.55 s). Behind the gate
the two tie but miss different clips: Spokenly removes "So basically" and "You know" (M02, M10),
which S1-mini kept, and misses the email layout (M07, no context key) and "gonna" plus the comma
splice (M09), which S1-mini fixed. Ungated it also writes the list commas (M08) and leaves every
clean text alone, but it lowercased "Priya" before a misheard address (M14), which the guard does
not yet catch.

Decision: Spokenly Cleanup 1 replaces S1-mini as the cleanup model. It ties behind the gate, it
almost never rewrites clean text even without the gate (1/78 against 14/78), which matters more
on real speech than on these clips, and its prompt can carry the text before the cursor
(`before:`). The gate stays to keep the ~0.5 s off clean dictations; the email layout stays with
the app's rules.

**Through the app (2026-12-15, build `c95dfe75`).** A bench copy (`runtime/bench-62/`, Local
Cleanup on in its own `settings_store.json` only) ran `--transcribe-file --json` over the same
messy and clean clips with `llama-server -m cleanup-1-q8_0.gguf --host 127.0.0.1 --port 8189 -c
2048 --temp 0` running. No row failed. Messy clips: 17/28 exact, as the lab predicted; the model
changed 15 of the app's messy texts. Clean clips: 0/78 changed. The report's `cleanup_ms` was a
median 466 ms (max 708 ms) on the 23 texts the gate sent and about 2 ms on the rest; recognition
stayed at a median 993 ms. Misses: M04 ("I needed" kept), M06 for one voice, M07 (email layout),
M09 ("gonna"), and M08 and M14, which the gate does not send. Not yet live-tested with Akshat's
speech.

**With the app running its own server (2026-12-16, build `b9e217dd`).** The bench copy
`runtime/bench-64/` holds llama.cpp and the model in `Data/local-cleanup/`, and no server was
started by hand; each `--transcribe-file` run started the server, waited for it and stopped it.
106 rows, 0 failed. Messy clips: 17/28 exact; clean clips: 0/78 changed. `cleanup_ms`
on the 23 texts sent: median 465 ms (max 1101 ms). Every text matched the hand-started run's.
The server took about 2 s to load.
No `llama-server` was left running afterwards, and force-killing the app while its server ran
ended the server too (the job object).

**From the download's file layout (2026-12-16, build `0f355dbc`).** Every file the app's opt-in
download pins (llama.cpp b13341's ARM64 zip and LICENSE, the model's LICENSE and NOTICE, and the
model already on disk) matched its pinned size and SHA-256; Windows' `tar.exe` unpacks the zip with
`llama-server.exe` at its root, byte-identical to the server tested above. `runtime/bench-65/`
holds exactly that layout: 106 rows, 0 failed; messy 17/28 exact, clean 0/78
changed; `cleanup_ms` median 535 ms (max 969 ms) on the 23 texts sent; 106 of
106 texts matched bench-64's. The click-through download itself was not driven on the laptop.

**With the text before the cursor (2026-12-22).** The model's documented `before:` key was tried on
12 synthetic dictations written mid-text, same server settings, words compared without case or
punctuation: 8/12 as wanted with it against 4/12 without, median 0.33 s against 0.35 s. It dropped
an opening "Uh" or "You know", and resolved "John, no wait, to Maria" that it otherwise left. Once
its answer began with a stray ". ", and once it copied the spelling of a name from the text before,
which the guard refuses. The app therefore trims the start and, when the guard refuses an answer,
asks again without the key. The full messy and clean clip set was not run with it, as those clips
start in an empty box.

## Generic Qwen3-0.6B cleanup (2026-10-02) — not adopted

Measured 2026-10-02 with official Qwen3-0.6B Q8 and llama.cpp b11146, pinned download/integrity
details in setup.md. `scripts/benchmark-cleanup.ps1` uses eight public dummy text fixtures, two
runs each per CPU/NVIDIA configuration, plus one NVIDIA diagnostic pass to inspect only fixed
dummy completions. No user recordings/history/transcripts are inputs. Handy's profile was
unchanged, AI cleanup off; its process residency and other user activity were not controlled.
Authenticated loopback-only helper, offline, no agent/tools/MCP/web UI/proxy;
one slot, 2,048-token context, four threads, non-thinking, temperature 0, seed 42, 96-token cap.
This deterministic screen differs from Qwen's suggested general chat sampling; it is not a claim
that every prompt/model configuration fails. No model/server is activated in Handy.

- CPU: startup/preparation 6.549 s; requests 0.187–1.210 s. Second identical requests ranged
  0.187–0.558 s. Sampled process working set about 954 MiB.
- NVIDIA configuration: explicit Vulkan1, verified device list identifies MX450; startup 5.665 s,
  requests 0.089–1.288 s, second identical requests 0.089–0.274 s. Working-set samples 974–978 MiB.
  A later diagnostic startup was 2.649 s. No independent GPU allocation/bound-device telemetry
  was captured in the log-disabled server; do not present process RAM as VRAM or whole-system memory.
- Timings include local HTTP/tokenization/inference, exclude ASR/VAD/paste and are not complete
  release-to-text. Repeated prompts benefit from KV/prefix caching. First requests were slower
  despite startup warm-up; resource caches/temperature and user activity were uncontrolled.

Only P02 (technical names), C06 (literal apology) and N01 (versions/negation) matched their expected
surface text in both repeats/device settings: 3/8 fixtures. This comparison ignores capitalization,
punctuation and whitespace; it is a narrow surface check, not comprehensive semantic validation.
P02's optional comma differed stylistically and is not itself a meaning failure. All responses
ended normally with no tool calls; none hit the output cap. Completion/fallback checks alone do
not protect meaning.

The separate fixed-dummy readback confirms real failures, not just formatting differences:
C01 and C02 kept the superseded 7 pm and deleted the 6 pm correction; C05 retained contradictory
old/new deployment clauses; D01 discarded its second sentence despite normal completion. P01
added both list commas but retained the extra article. These are unsuitable for automatic cleanup.
No real transcript/output is copied here, and no source from OpenWhispr was copied into the prompt.

Decision: do not adopt this prompt/model configuration or enable default cleanup. Retain the
user-accepted full-recording/dictionary profile without an LLM. Spoken correction remains planned;
first prove the narrow explicit full-restatement matcher and literal/quoted/ambiguous exceptions,
with raw recovery and latency gates, rather than relying on an unvalidated tiny model. Future
prompt/model comparisons are possible but need a new implementation/evaluation slice, not a
claim that downloading a model solves punctuation or correction. Helpers stopped after tests;
no persistent endpoint/service or cloud fallback was configured.

## How to measure

- The target experience is near-immediate delivery for short speech; a proposed measurable target
  is warm release-to-paste under one second, with p95 and cold-start reported separately.
- Measure total release-to-paste separately from audio duration. The release INFO metric
  `dictation_latency` reports capture/ASR/output/paste/total milliseconds without content, and
  `scripts/measure-latency.ps1` summarizes it. Headless
  `--stats-only --json` reports load and inference only.
- The standalone `../voice-workspace-desktop/src-tauri/examples/asr_latency.rs` diagnostic
  (`scripts/benchmark-asr.ps1`) warms with one second of discarded silence, then paces
  100 ms frames at real-time speed for streaming. `release_ms` is the time beyond the WAV's duration,
  including feed backlog and finalization. It omits microphone/VAD/IPC/paste/history.
- Always record actual device name, not assumed index. Device indices are process-local; the
  GUI/profile must use a stable GPU selector.
- Keep startup cost separate from release-to-text time. A warm-up failure can leave the first run slow.
- Catalog scores and external WER do not prove maximum accuracy for accented speech.
- Additional model results/activation must be recorded here
  before declaring them faster; download integrity alone is not a speed or quality test.
- If latency still fails, measure remaining queue/finalization/paste phases before choosing
  another model or streaming operating point.
- Never commit raw diagnostic output with transcript text, recordings, model files, user profiles
  or history databases.
