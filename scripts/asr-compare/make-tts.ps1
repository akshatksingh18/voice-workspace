# Writes one 16 kHz mono 16-bit WAV per fixture and Windows voice into <work>\tts\<ID>-<Voice>.wav.
# Synthetic speech only; no microphone, network or user data.
param(
  [string]$Work = (Join-Path $PSScriptRoot '..\..\runtime\asr-compare'),
  [string[]]$Voices = @('Microsoft David Desktop', 'Microsoft Zira Desktop')
)
Add-Type -AssemblyName System.Speech
$out = Join-Path $Work 'tts'
New-Item -ItemType Directory -Force $out | Out-Null
$format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000,
  [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
foreach ($line in Get-Content -Encoding UTF8 (Join-Path $PSScriptRoot 'fixtures.txt')) {
  $id, $text = $line -split "`t", 2
  foreach ($voice in $Voices) {
    $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $synth.SelectVoice($voice)
    $synth.SetOutputToWaveFile((Join-Path $out "$id-$(($voice -split ' ')[1]).wav"), $format)
    $synth.Speak($text)
    $synth.Dispose()
  }
}
