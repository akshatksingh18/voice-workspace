# First tests and settings

Project status lives in [CLAUDE.md](CLAUDE.md). See setup.md for deployment evidence and
performance.md for measured samples. Dedicated spoken self-correction is not implemented; its
fixtures specify future behavior, not expected current output.

## Snapdragon laptop — G1 hands-on sitting

One sitting of about 25 minutes (plus 20 minutes idle first) covers every G1 item that needs
Akshat's voice. It can stop after any step and resume while the browser tab stays open. Only dummy
sentences; nothing is uploaded.

**Before (agent):** the build to accept is installed (setup.md names the current one), and
`verify-workspace.ps1 -CheckRuntime` passes.

1. **Start.** Plug the laptop in, quit other dictation apps, run `scripts/start-test.ps1`. Check the
   tray shows the microphone icon and the window says Voice Workspace, then check the shortcut
   (Left Alt+Space), microphone and custom words in Settings. Leave it alone for 20 minutes.
2. **Open** `scripts/g1-runner.html` in Edge and a blank Notepad window. Press Start, click in the
   box, and follow the page: one sentence per hold, normal pace, 2–3 s between holds. If
   Left Alt+Space opens a window menu or moves the focus, note it and keep going.
3. **The page's order:** idle start; E01–E12 twice in the page (browser box); E01–E12 once in
   Notepad, pasted back for scoring; T01–T07; two long holds; 30 s of free speech; silence; room
   noise; Escape; clipboard, twice; focus change.
4. **Everyday features (v0.12.0+, about 5 min, Notepad):** on Dictation (General before
   v0.21.0), check the status panel names the microphone and the last dictation is listed (and, from the build after v0.12.0, press
   Test microphone and speak). Dictate a sentence, click elsewhere in Notepad, press Alt+Shift+Z.
   Add a Word Replacement for a word the app gets wrong (your name), then say it. Search History
   for a word just dictated. Note the result of each in the chat.
   Then say C01, C03 and C06 from [test-cases.md](test-cases.md), each in one hold (Spoken
   Corrections on), and note whether each came out as listed.
5. **Finish.** Paste the page's summary into the chat. It holds fixture IDs, counts and failed
   check names, no transcript. The agent runs the `measure-latency.ps1` command on its first line
   and records aggregate results in performance.md.

| G1 item | Pass | Fail |
|---|---|---|
| E01–E12 meaning | no critical-word, number, unit or negation error in any of the 3 rounds | any error: repeat that fixture 3 more times, then record it as open |
| Technical words and punctuation | T01–T06 clean; T07, spelling and missing commas or periods listed separately | T01–T03 changed, or T04–T06 not formatted |
| Inserts | all 36 E01–E12 pastes arrive once, in order, in two editors; no stuck shortcut, no Enter | any lost, doubled or submitted paste |
| Long holds and free speech | no phrase missing or repeated at a pause | any |
| Silence, room noise, Escape | nothing appears; the next dictation works; the log counts one cancel | any text or a stuck recording (expected for Escape on v0.10.1 and earlier: skip it there, or set Cancel to Left Alt+Escape in Settings first) |
| Clipboard | Ctrl+V gives the sentinel both times (text only; the app restores text or an image, no other format) | anything else |
| Focus change | text lands once, where the focus was at release; nothing submitted | doubled or lost text |
| Everyday features | the period ends dictated sentences; Alt+Shift+Z pastes the last dictation once, with no stray Alt/Shift effect; the replacement applies; search finds it; the panel names the real microphone | any of these wrong |
| Warm release-to-paste | at least 20 warm short dictations, plugged in; median and p95 recorded against the proposed 1 s | fewer samples |

Whether 1 s at p95 becomes the gate, and whether a listed punctuation weakness is acceptable, is
Akshat's call. Afterwards, one optional comparison: the agent turns early phrases off, restarts the
app, and the two long holds are repeated.

## 1. Voice Workspace desktop first — no account, server or cleanup model

Close any running Voice Workspace, Handy, OpenWhispr or other dictation app from its tray; do not
run two together. Run `scripts/start-test.ps1` from this project, or open
`runtime/desktop/voice-workspace.exe`. This is the build from `../voice-workspace-desktop`, not
stock Handy, an installed copy or the reference source checkout.
Wait until model preparation/loading finishes; preload primes native batch/streaming inference with discarded synthetic
silence and never records your microphone. First startup is slower than later dictations.

The isolated portable settings select:

- Model: **Parakeet Unified EN 0.6B Q8_0**, English-only native GGUF, not old ONNX Parakeet V3.
  Other downloaded models are retained for explicit comparisons, not automatic selection.
- Language: **English**. Translate to English: off. English models are not expected to recognize Hindi.
- Activation: hold-to-talk with the profile's saved Transcribe shortcut, currently **Left Alt+Space**
  (older notes say Left Ctrl+S or Ctrl+Shift+F12). Check it in Settings before testing. Escape: cancel.
- ASR device depends on the laptop. Do not mix their results:
  - First laptop (x64): measured NVIDIA MX450 with Vulkan.
  - Snapdragon X laptop (ARM64): CPU only. The CI build has no GPU backend.
  - ONNX: CPU (no ONNX dictation model selected).
- Roman Hinglish: **off**. Warm model on startup: on. Model Unload: Never during latency tests.
  This consumes more RAM/VRAM; close the test app if it causes system pressure.
- Use full-recording recognition: **on** for the quality test. No live partial preview; the whole
  clip is recognized after release. Restart after changing this setting so startup warms that path.
  Short E03 batch inference was fast offline; longer recordings and GUI delay still need tests.
- Post-processing/AI cleanup, Local Cleanup and filler removal: off. Use the normal Transcribe shortcut.
- Custom words: PostgreSQL, Kubernetes and REST API; correction threshold 0.18. These are manual
  spelling entries, not auto-learning, an acoustic prompt or a punctuation engine.
- Paste: Ctrl+V; clipboard preservation; automatic Enter/submit off. Pre-paste delay is 20 ms on
  the Snapdragon laptop (60 ms elsewhere); the 60 ms after-paste delay protects clipboard restore.
- Idle re-warm: after 15 s without dictation, pressing the shortcut warms the model while you
  speak. Test it with one dictation after 20+ minutes idle.
- Early phrases (`early_chunk_recognition`, Snapdragon profile only, no UI toggle): finished
  phrases are recognized at pauses while the key is held. Change it only with the app closed.
- Always-on microphone, launch at login, hidden startup, debug mode: off. The app has no updater.
- Log level: INFO for content-free phase timings. Do not enable debug logging.
- Retention: preserve latest 20 history entries, with local audio/text kept for comparison.
  This is not a no-storage mode. Delete synthetic test entries when finished if desired.

In the app's Settings select the intended physical microphone (headset preferred), confirm input
levels, and check shortcut registration. Windows Settings → Privacy & security → Microphone
must permit desktop apps; no administrator mode is needed. These device/privacy choices cannot
be honestly completed without selecting/testing your actual microphone.

On a new laptop, first verify the device in setup.md, run headless `--stats-only` timing on saved
clips, then the live run. Report startup and the first dictation after idle separately from warm
repeats, and speak each fixture in its own hold so timings stay per-fixture.
Focus a blank Notepad document. Hold the Transcribe shortcut, say E01, release, and wait for insertion.
Try E03 and E06. Start speaking after the recording-ready cue and leave focus in place.
Say: "Please move the meeting to tomorrow, and do not deploy today. First test the API on staging."
Check tomorrow, API, negation and ordering, then three short utterances and a 30-second paragraph.
Hindi/Hinglish is deferred, superseding the old requirement; do not re-enable it. Existing audio
and the dormant converter remain recoverable. The target is warm release-to-paste under one second,
not a guarantee. A streaming partial can revise; first-partial time is not final insertion time.

Cancellation, silence, clipboard and repeated-insertion tests are part of the hands-on sitting above.
After a quiet baseline, try a browser textarea and your usual harmless editor. Do not use a real
chat send box/terminal/password field. If paste fails, inspect History and use Copy; don't repeatedly
trigger recordings to recover the same text. An app that starts successfully can still fail ASR.
History shows delivered text by default; old/unconverted entries can be retried or explicitly
revealed with Show raw recognition (recovery only). Existing recordings were not deleted.

## 2. Change one variable at a time

The earlier empty-dictionary streaming baseline failed live E03. Akshat reports technical spelling
and punctuation passed the full-recording/three-term live retest, cleanup off. Keep that profile;
repeat and broaden fixtures, checking neighboring words and release delay separately. One user
report is not universal punctuation/accuracy or a numeric latency guarantee. Saved-clip batch
screening lacked list commas; record live and offline results separately rather than overriding either.
For controlled comparisons, save the profile first, change only the mode (restart to warm it),
then only the dictionary. Do not erase other settings/history. The saved-clip screening isolated
raw batch/stream outputs and dictionary effects; the reported live retest is qualitative evidence.

Then read E09–E12 with the current model and your natural pronunciation, without pre-seeding their
additional terms. For a repeat empty-dictionary baseline, preserve the three prepared entries locally.
Check each technical spelling/acronym plus numbers, units and negation; minor punctuation differences
are not meaning errors. Repeat each three times. Then, only for missed terms, add the intended
spelling under Advanced Settings → Custom Words and repeat the same sentence separately.
Parakeet uses post-ASR fuzzy matching here, not acoustic prompting; a dictionary entry is not a
guarantee and must not corrupt neighboring ordinary words. Keep this distinct from automatic
correction learning and spoken self-correction, neither of which has been built here.
CPU/Small and NVIDIA/Intel comparisons are recorded in performance.md; they are not instant.
Measure at least three warmed-up utterances in the new GUI. INFO `dictation_latency` logs separate
capture, recognition, output, paste and total release-to-paste time. CLI timings omit insertion.
Do not read a load-only or best-of-two number as p95. Keep vocabulary tests separate from model/device changes.
Do not load a large text model just because a discrete GPU exists: this machine has 8 GB RAM
and about 2 GB discrete VRAM. Save aggregate conclusions, not private text, into tracked docs.

Proposed G1 gate (the sitting above measures it): E01–E12 with the user's natural English accent, 20 inserts without loss,
duplication or auto-submit; all negation/number/date fixtures preserve meaning; cancel and failure
leave recoverable text. Test quiet and ordinary room conditions. Keep the
headless ASR-only and full GUI measurements separate. Speed is qualitatively accepted, not a new
measured p95; correction work must preserve that accepted responsiveness. Latency targets should be
chosen from measurements; log stop-to-insert time separately from spoken duration.

`scripts/benchmark-asr.ps1` uses the fork's standalone native diagnostic, not the complete GUI.
In stream mode it paces 100 ms frames in real time and includes remaining backlog/finalization in `release_ms`.
Batch mode measures complete-clip recognition. Optional `-GoldFile` and `-VocabularyFile` remain
local; it reports lexical errors before/after vocabulary, comma counts and sentence-ending presence,
never transcript text. Vocabulary scoring needs a gold file and uses threshold 0.18.
Use the returned bound device name, not a presumed index. Gold scoring ignores case/punctuation
but counts valid number formatting as word errors; its limited critical-token checks are not
full semantic validation. Synthetic offline Windows TTS screens candidates but does not prove
accuracy for Akshat's voice. Compile prerequisites are in ../voice-workspace-desktop/windows-local-setup.md.
Never upload recordings, local diagnostics or gold transcripts. Post-ASR vocabulary correction on
non-Whisper models is not acoustic prompting or automatic learning.

## 3. OpenWhispr comparison — not preconfigured or launched

The signed official portable v1.10.2 Windows executable is downloaded in ignored `downloads/`.
Do not assume current-main features exist in that release. Its initial onboarding, account/network
defaults, profile/model locations and offline settings have not been verified against that binary;
it is **not** a second ready-to-use isolated test profile.

When explicitly starting this comparison, close Voice Workspace, review onboarding, choose local/guest mode
if offered, a supported local English model, English language, translation/cleanup/assistant/screen context off, no
cloud keys, sync/calendar/connectors/meeting detection/automatic recording off. Verify the UI can
actually provide those choices. Do not improvise unsupported localStorage/Chromium-profile flags.
Use the existing model only through a supported model-location/import setting; otherwise a separate
authorized download is needed. Refuse testing private data until egress defaults are established.

Rerun identical fixtures and settings. A fair comparison matches model/mic/noise/cleanup and
separates source review from released runtime results. OpenWhispr is a workflow benchmark, not
an accepted replacement for the desktop app. No installer/account setup is needed for the desktop-app test.

## 4. Meeting evaluation and local intelligence — later

The optional dummy-only cleanup benchmark is separate from dictation. It has been exercised with
Qwen3-0.6B Q8/llama.cpp but failed correction/meaning gates; it is not an accepted app cleanup
profile. The app's experimental Local Cleanup (Spokenly Cleanup 1) is measured only on synthetic
clips (performance.md) and stays off for the G1 sitting. Keep AI cleanup off. See setup.md for verified inputs, PowerShell/version/security limits
and performance.md for results. Do not send saved recordings/history to that helper or a cloud provider.

After English dictation passes, prepare a manual, consented dummy call in the actual meeting app with
headphones. Evaluate microphone plus Windows system loopback, silence, overlap, duplicates,
device switches, pause/resume and crash recovery. Do not call two sources "full diarization".
For speakers within "Others", download the speaker model from the Meetings start card (one
click, 139 MB) and run the diarization checks in the app's `plans/meeting-notes.md`; turning its
switch off must leave "Others".
If local capture fails, stop and preserve evidence; don't quietly enable a cloud provider.

Only after capture is dependable choose a license-approved module and a local text model.
Test summary/selected editing with preview, raw fallback, grounded citations and unknown values.
No real meetings, automatic recording, live coaching, calendar OAuth, biometric enrollment,
external MCP or uploads are part of this first setup. No iPhone install/build is prepared.
