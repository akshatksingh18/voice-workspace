#!/bin/bash
# Usage: run_app.sh <app-dir> <out.jsonl>
# Runs the app's headless transcription over every clip: synthetic clips in the work folder,
# Akshat's gold clips in private-tests/, and his saved recordings (timing only).
app="$1"; out="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; : > "$out"
here="$(cd "$(dirname "$0")" && pwd)"
work="${ASR_COMPARE_DIR:-$here/../../runtime/asr-compare}"
clips=( "$work"/tts/*.wav "$work"/../../private-tests/english/e0*.wav "$work"/../desktop/Data/recordings/*.wav )
cd "$app"
for f in "${clips[@]}"; do
  [ -f "$f" ] || continue
  r=$(timeout 300 ./voice-workspace.exe --transcribe-file "$f" --json 2>/dev/null | tail -1)
  printf '{"file":"%s","r":%s}\n' "$(basename "$f")" "${r:-null}" >> "$out"
done
echo done
