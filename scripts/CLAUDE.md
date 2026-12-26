# Voice Workspace Tools

Project-owned Windows launch, source-recovery, and local test preparation tools. These tools are
not the integrated application. Product decisions belong in the app repository (`../../voice-workspace-desktop/`).

**Status:** Experimental test tooling for the desktop app; physical speech/paste acceptance and
fresh-machine restoration remain open.

## Files

- `install-desktop.ps1` — install or update the desktop app in `runtime/desktop` from a GitHub
  Release, picking the ARM64 or x64 zip for this laptop; verifies checksums, moves the current
  exe/DLLs/resources into a dated `rollback-*` folder and leaves `Data/` untouched. Refuses while
  the app runs or when no prepared runtime exists; renames a legacy `runtime/handy`.
- `start-test.ps1` — launch a selected prepared app without starting microphone recording;
  report recognition mode and manual vocabulary count without profile/text content.
- `verify-workspace.ps1` — check pinned sources, ignored runtime readiness, and unsafe tracked files;
  report mode/vocabulary count without claiming live acceptance.
- `restore-references.ps1` — restore only the explicitly listed top-level reference gitlinks;
  never initialize premium/nested submodules or update pins automatically.
- `handy-baseline.json` — nonsensitive portable settings template for a fresh test profile;
  not the user's live settings, and not proof of microphone or inference success.
- `local-models.json` — allowed downloaded model paths, sizes and verified checksums shared by
  the launcher and runtime verifier; no automatic download or redistribution authorization.
- `model-input.ps1` — read-only model path/size/hash resolver for the isolated Data directory,
  including pinned Hugging Face cache files; dot-sourced by launch and verification tools.
- `measure-latency.ps1` — read-only summary of release-to-paste timing (median, p95 from 20 samples,
  first/idle/short/long groups, cancels, paste failures) from the app's content-free log; `-Since`
  takes local time, `-Each` lists every dictation.
- `g1-runner.html` — offline page for the hands-on G1 sitting in testing-guide.md: shows each
  fixture, scores the pasted text in the tab and prints a summary without transcript text. Its
  fixtures are copies of `../test-cases.md`; change both together.
- `benchmark-asr.ps1` — run the fork's standalone local timing/error/punctuation diagnostic with
  optional local gold and vocabulary files and explicit
  device selection; no mic/paste/upload. Read performance.md for interpretation and compile prerequisites.
- `asr-compare/` — offline recognizer and punctuation comparison (results in performance.md):
  `make-tts.ps1` voices `fixtures.txt` with Windows voices, `fetch_models.py` downloads onnx-asr
  models, `run_onnx.py` and `run_app.sh` (an optional model id from the app's `--list-models`) transcribe every clip, `punct.py` runs the punctuation
  model, `score.py` prints aggregates only. `formatting.txt` lists spoken punctuation,
  email-address, web-path, number, numbered-list and spoken-correction clips with their expected
  text (`make-tts.ps1 -List formatting.txt -Sub fmt`); an expected text may list `||`-separated
  alternates, only for another standard written form (one model's style, such as "Google.com" or
  a dashed phone number), never for a wrong word or a dropped mark, and performance.md says when
  a model's count gained from them;
  `check_formatting.py <app-dir>` prints each clip's text and the count as expected.
  `vocabulary.txt` lists Custom Words clips and sound-alike controls
  (`make-tts.ps1 -List vocabulary.txt -Sub vocab`); `check_vocabulary.py <app-dir>` counts the
  terms written and the controls left alone, with the app copy's own Custom Words.
  `messy.txt` lists messy-speech clips (fillers, spoken corrections, false starts, run-ons, an
  email, clean controls) with accepted cleaned texts (`make-tts.ps1 -List messy.txt -Sub messy`);
  `check_messy.py <app-dir> [previous.jsonl]` prints each clip's text (with a previous result
  file, only the changed ones) and the exact count, and writes `<app-dir>-messy.jsonl`, the
  input the cleanup scripts take. `corrections.txt` lists harder spoken corrections and stammers
  (`-List corrections.txt -Sub corrections`, `check_messy.py --list=corrections <app-dir>`).
  `cleanup_bench.py` (arguments: llama-server, model, `s1`, `quill`,
  `spokenly` or `generic`, the app's messy outputs, an output file) runs a local cleanup model on loopback over
  the app's outputs and prints exact matches, word-guard counts and timings. `cleanup_gate.py`
  (llama-server, model, messy outputs, a run_app.sh result, a cache folder, optional run-on word
  count) adds the messy-text gate and the number/time format guard, caches the model's answers
  (a model file named `quill*` or `cleanup-1*` gets Quill's or Spokenly's raw prompt), prints messy and clean counts per variant
  and the model time, and writes `<run>-s1gate.jsonl` (Quill: `<run>-<model>.jsonl`) for score.py. Clips,
  models, a Python venv and results stay in
  ignored `runtime/asr-compare/`, app copies in ignored `runtime/bench-*/` and `runtime/vocab-*/`
  (a copied `settings_store.json` and hard-linked models, never the installed app's `Data/`); Akshat's saved dictations are used for timing only.
- `diarize/` — speaker-turn (diarization) check for meetings: `make_calls.py <tts-dir> <out-dir>`
  builds synthetic two- to four-voice calls with known turns from `make-tts.ps1` clips voiced by
  David, Zira, Helena and Hortense; `score.py <calls-dir> <reports-dir>` scores the app's
  `--diarize-file` JSON reports (DER with miss, false alarm and confusion, and turns whose label
  is right, against the one-speaker "Others" baseline) and prints aggregates only. Clips, calls, reports and the Sortformer GGUF stay
  in ignored `runtime/diarize-*/`.
- `edit-compare/` — selected-text voice edit check: `edits.txt` holds synthetic selections with a
  spoken instruction (E: one right answer; O: open rewrites checked by keep, drop, length and
  sentence rules, including tone changes and an instruction hidden in the selection);
  `run_edit.py <llama-server> <model> <edits.txt> <out.jsonl>` runs one local instruction model on
  loopback (thinking off, temperature 0) and prints pass counts, failures and timings. `fixes.txt`
  (F, used to choose the prompt) and `fixes-holdout.txt` (H, kept aside) are the one-key
  spelling and grammar fix; `writes.txt` (W) holds spoken requests for new text with the facts to
  keep and the details a model likes to invent. Models and
  answers stay in ignored `runtime/edit-*/`.
- `agent-steps/run_steps.py` — whether a local model can work a window step by step: made-up apps and tasks, scored for
  what was done and what must not happen; `--unseen` runs the tasks kept apart from tuning, `--windows=<file>` asks once for each
  request of the app's `windows.txt`. `start("lines")` is the app's `question.txt`: change both together. Runs in the cloud with
  the workflow `agent-steps.yml`.
- `screen-questions/` — questions about a picture of the screen: `screens.html` holds made-up windows, `shoot.cjs <node_modules>
<pictures> [scale]` draws them with Edge, `ocr.ps1` reads them with Windows' text recognition, `questions.txt` holds the questions with
  what an answer must and must not say, and `run_screen.py <llama-server> <model> <projector> <pictures> <out.jsonl>` scores one local
  vision model on loopback. Read the answers too: a wrong one can hold the right word. Everything it makes stays in ignored `runtime/vision-*/`.
- `tone-check/` — tone by kind meaning check: `dictations.txt` holds synthetic dictations with
  the facts that must survive (names, numbers, times, hedges, conditions);
  `run_tone.py <llama-server> <model> <dictations.txt> <out.jsonl>` rewrites each in a formal and
  a casual tone on loopback and fails a lost fact, a new number or a changed question, and flags
  a negation change or an odd length for reading. Answers stay in ignored `runtime/tone-*/`.
- `benchmark-cleanup.ps1` — opt-in local Qwen/llama.cpp experiment on built-in dummy text only;
  verifies pinned model/package/extracted binaries, owns an authenticated loopback-only offline
  helper with tools/MCP disabled, compares CPU/NVIDIA, emits aggregate checks and stops its own PID.
  `-ShowDummyOutput` exposes only built-in public dummy completions for scoring diagnosis; no user input is accepted.
  Never changes the desktop app's settings or processes; no uploads/downloads. Read setup/performance before use.
- `portable` — Handy's supported marker template; copy beside a fresh test executable only.

## Working agreement

- Use explicit validated paths within this project. Never delete or reset existing user state.
- Set task-specific variables, not HOME/CODEX_HOME. Hide background helper windows; normal GUI
  windows are allowed only when launching a user-selected interactive test app.
- No recordings, uploads, telemetry-enabling settings, cloud keys, or auto-start changes.
- Runtime source/config/model downloads require an authorized destination. Never bypass Windows
  application-control policy or signature failures to get a test running.
- Index new tools here in the same edit and synchronize setup/testing docs when behavior changes.
