# Voice Workspace lab

The test lab for Akshat's local-first voice app, Voice Workspace: speak into any supported
desktop text field, keep personal notes, and record consented meetings without a meeting bot.
The app, and its product requirements, architecture and open work, live in
[voice-workspace-desktop](https://github.com/akshatksingh18/voice-workspace-desktop) (started
from Handy, now maintained on its own). This repository holds how the app is tested: per-laptop
runtimes, test procedures, measurements, scripts and pinned reference sources.

Source home: [Akshat's public voice-workspace repository](https://github.com/akshatksingh18/voice-workspace).

## Start here

This Windows machine has a separate desktop-app test runtime under ignored `runtime/desktop/`,
with an English-first local model profile. No cloud key is needed. Read
[setup.md](setup.md) for exact verification boundaries and [testing-guide.md](testing-guide.md)
for microphone selection and the first test. Runtimes/models are not included in GitHub.

Active scope is **English only**, superseding the earlier Hindi/Hinglish requirement.
Hindi work is deferred; the experimental converter is off and existing data is preserved.
Current status is in [CLAUDE.md](CLAUDE.md). The English test candidate is Parakeet Unified EN Q8,
with startup warm-up and no AI cleanup or translation.
Spoken Corrections (opt-in rules) and Local Cleanup (an experimental local model on a llama.cpp
server the app runs) are built in the app but stay off in the test profile; the app's `features.md`
describes them and [test-cases.md](test-cases.md) holds the spoken-correction tests. See
[performance.md](performance.md) for comparisons, rejected options and verification boundaries.
Recognition-only timings are not an insertion guarantee.

From PowerShell, in this repository's folder:

```powershell
.\scripts\verify-workspace.ps1 -CheckRuntime -HashModel
.\scripts\start-test.ps1
```

Close other dictation apps first. The launcher opens Voice Workspace; it does not start recording.
Focus Notepad, hold the Transcribe shortcut shown in the app (currently Left Alt+Space), speak, then
release. Escape cancels. If the shortcut cannot be registered, choose an unused shortcut in the
app and update your test notes. Never test in a real
terminal command line, password field, chat send box, or confidential meeting first.

## Lab documents

- [testing-guide.md](testing-guide.md) and [test-cases.md](test-cases.md): settings and synthetic tests.
- [setup.md](setup.md): actual local readiness, not advertised capabilities.
- [performance.md](performance.md): measured latency, user speed acceptance and remaining accuracy/reliability gates.
- [repositories.json](repositories.json): exact reference revisions and license qualifications.
- [CLAUDE.md](CLAUDE.md): canonical instructions for any coding agent.

Requirements, architecture, decisions and open work are in the app repository
(`product-framework.md`, `architecture.md`, `todo.md`, `plans/meeting-notes.md`).

## Local copies and recovery

`references/` contains seven real source checkouts: OpenWhispr, Anarlog, Minutes, Open Granola,
Omascribe, Meetily, and Steno. The app (`../voice-workspace-desktop/`) and Akshat's Granola alternative (a requirements reference,
now only on GitHub in the private, archived `akshatksingh18/granola-alt` repository) are sibling projects; repositories.json keeps their
upstream and license boundaries under `siblingProjects`. The references are pinned Git
submodules, not merged dependencies. Their history and licenses stay separate. Push is disabled
in the local reference copies. Read the manifest before considering code reuse.

Clone this repository, then run:

```powershell
.\scripts\restore-references.ps1
.\scripts\verify-workspace.ps1
```

Do not use `--recurse-submodules`: some upstream repositories refer to premium/private code that
is not needed or authorized. Public upstream pins depend on upstream availability. A gitlink is not a permanent offline
mirror. Runtimes can be rebuilt/redownloaded using setup.md; GitHub does not back up private
recordings, note databases, or test profiles. No private-data backup destination is configured.

## Scope

Windows first; macOS/Linux and iPhone need independent implementation/device checks. Notes and
meetings are built in the app itself; no Granola/Natively code enters it, because the Natively
license prohibits treating it as permissive source.
Local ASR and a local language model are different capabilities. AI rewriting, meeting capture,
speaker identification, and note intelligence must earn separate acceptance tests.
