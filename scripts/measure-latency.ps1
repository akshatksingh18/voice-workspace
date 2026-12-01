<#
.SYNOPSIS
  Summarize release-to-paste timing from the desktop app's content-free INFO log.
.DESCRIPTION
  Read-only. Prints counts and milliseconds; never transcript text. Times in the log are UTC;
  -Since/-Until take local time. stop_to_paste_ms runs until the paste call returns, so the text is
  visible about 150 ms earlier. p95 uses the nearest rank and is shown only from 20 samples up.
.EXAMPLE
  .\scripts\measure-latency.ps1 -Since '2026-11-30 18:00'
#>
[CmdletBinding()]
param(
    [datetime]$Since = [datetime]::MinValue,
    [datetime]$Until = [datetime]::MaxValue,
    # Dictations with at most this much speech count as short.
    [double]$ShortSeconds = 10,
    # A dictation that starts after at least this much idle time counts as "after idle".
    [int]$IdleSeconds = 300,
    [string]$LogPath,
    # Print one timing row per dictation as well.
    [switch]$Each
)

$ErrorActionPreference = 'Stop'
if (-not $LogPath) { $LogPath = Join-Path $PSScriptRoot '../runtime/desktop/Data/logs/voice-workspace.log' }
if (-not (Test-Path -LiteralPath $LogPath)) { throw "Log not found: $LogPath" }
$utc = [Globalization.DateTimeStyles]'AssumeUniversal, AdjustToUniversal'
$culture = [Globalization.CultureInfo]::InvariantCulture

$rows = New-Object Collections.Generic.List[object]
$counts = @{ starts = 0; recordings = 0; cancels = 0; pasteFailures = 0 }
$firstAfterStart = $false
$idle = $null; $rewarm = $null; $audio = $null; $tail = $null; $chunks = 0; $hold = $null

# The app may be running, so share the file for reading and writing.
$stream = [IO.File]::Open((Resolve-Path -LiteralPath $LogPath), 'Open', 'Read', 'ReadWrite')
$reader = New-Object IO.StreamReader($stream)
try {
    while ($null -ne ($line = $reader.ReadLine())) {
        if ($line -notmatch '^\[(\d{4}-\d\d-\d\d)\]\[(\d\d:\d\d:\d\d)\]') { continue }
        $at = [datetime]::ParseExact("$($Matches[1]) $($Matches[2])", 'yyyy-MM-dd HH:mm:ss', $culture, $utc).ToLocalTime()
        if ($at -lt $Since -or $at -gt $Until) { continue }

        if ($line -match 'dictation_warmup_ms=') { $counts.starts++; $firstAfterStart = $true }
        elseif ($line -match 'dictation_rewarm_ms=(\d+) idle_s=(\d+)') { $rewarm = [int]$Matches[1]; $idle = [int]$Matches[2] }
        elseif ($line -match 'recording stopped after ([\d.]+) s') {
            $counts.recordings++
            $hold = [double]::Parse($Matches[1], $culture); $audio = $null; $tail = $null; $chunks = 0
        }
        elseif ($line -match 'early_chunks count=(\d+) early_audio_ms=(\d+) early_decode_ms=\d+ tail_audio_ms=(\d+)') {
            $chunks = [int]$Matches[1]; $tail = [int]$Matches[3]
            $audio = ([int]$Matches[2] + $tail) / 1000.0
        }
        elseif ($line -match 'Transcription completed in [\d.]+s for ([\d.]+)s of audio' -and $null -eq $audio) {
            $audio = [double]::Parse($Matches[1], $culture)
        }
        elseif ($line -match 'Initiating operation cancellation') { $counts.cancels++ }
        elseif ($line -match 'Failed to paste transcription') { $counts.pasteFailures++ }
        elseif ($line -match 'dictation_latency capture_ms=(\d+) asr_ms=(\d+) output_ms=(\d+) paste_ms=(\d+) stop_to_paste_ms=(\d+)') {
            $m = $Matches
            $speech = if ($null -ne $audio) { $audio } else { $hold }
            $kind = if ($firstAfterStart) { 'first after start' }
            elseif ($null -ne $idle -and $idle -ge $IdleSeconds) { 'after idle' }
            elseif ($speech -le $ShortSeconds) { 'warm, short' }
            else { 'warm, long' }
            $rows.Add([pscustomobject]@{
                    Time = $at.ToString('yyyy-MM-dd HH:mm:ss'); Kind = $kind; Speech_s = $speech
                    Idle_s = $idle; Rewarm_ms = $rewarm; Chunks = $chunks
                    Capture = [int]$m[1]; Asr = [int]$m[2]; Output = [int]$m[3]; Paste = [int]$m[4]; Total = [int]$m[5]
                })
            $firstAfterStart = $false; $idle = $null; $rewarm = $null; $audio = $null; $hold = $null; $chunks = 0
        }
    }
}
finally { $reader.Dispose() }

function Get-Rank([int[]]$Sorted, [double]$Quantile) {
    $Sorted[[Math]::Max(0, [Math]::Ceiling($Quantile * $Sorted.Count) - 1)]
}

# The old Handy-era log does not record each stop, so the difference means nothing there.
$noPaste = if ($counts.recordings -ge $rows.Count) { $counts.recordings - $rows.Count } else { 'not logged' }
Write-Output ("App starts {0}; pasted {1}; ended without a paste {2} (Escape cancels logged {3}); paste failures {4}." -f
    $counts.starts, $rows.Count, $noPaste, $counts.cancels, $counts.pasteFailures)
if ($rows.Count -eq 0) { Write-Output 'No pasted dictations in this period.'; return }
if ($Each) { $rows | Format-Table -Property * -AutoSize | Out-String -Width 200 }

$groups = @($rows | Group-Object Kind) + @([pscustomobject]@{ Name = 'all'; Group = $rows })
$groups | ForEach-Object {
    [int[]]$total = @($_.Group | ForEach-Object { $_.Total } | Sort-Object)
    [int[]]$asr = @($_.Group | ForEach-Object { $_.Asr } | Sort-Object)
    [pscustomobject]@{
        Dictations = $_.Name; Count = $total.Count; 'Median ms' = Get-Rank $total 0.5
        'p95 ms' = if ($total.Count -ge 20) { Get-Rank $total 0.95 } else { 'n<20' }
        'Max ms' = $total[-1]; 'Under 1 s' = '{0}/{1}' -f @($total | Where-Object { $_ -lt 1000 }).Count, $total.Count
        'Median ASR ms' = Get-Rank $asr 0.5
    }
} | Format-Table -AutoSize | Out-String -Width 200
