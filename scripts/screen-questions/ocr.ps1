# Reads every PNG in -Pictures with Windows' own text recognition and writes <name>.txt to -Out.
param([Parameter(Mandatory)][string]$Pictures, [Parameter(Mandatory)][string]$Out,
  # Drawn this much larger first: small screen text is read better.
  [double]$Scale = 2)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Storage.StorageFile, Windows.Foundation, ContentType = WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
  $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Wait-For($operation, [type]$type) {
  $task = $asTask.MakeGenericMethod($type).Invoke($null, @($operation))
  [void]$task.Wait(); $task.Result
}
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
foreach ($png in Get-ChildItem $Pictures -Filter *.png) {
  $file = Wait-For ([Windows.Storage.StorageFile]::GetFileFromPathAsync($png.FullName)) ([Windows.Storage.StorageFile])
  $stream = Wait-For ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $decoder = Wait-For ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $larger = [Windows.Graphics.Imaging.BitmapTransform]::new()
  $larger.ScaledWidth = [uint32]($decoder.PixelWidth * $Scale)
  $larger.ScaledHeight = [uint32]($decoder.PixelHeight * $Scale)
  $larger.InterpolationMode = [Windows.Graphics.Imaging.BitmapInterpolationMode]::Cubic
  $bitmap = Wait-For ($decoder.GetSoftwareBitmapAsync([Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8,
      [Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied, $larger,
      [Windows.Graphics.Imaging.ExifOrientationMode]::IgnoreExifOrientation,
      [Windows.Graphics.Imaging.ColorManagementMode]::DoNotColorManage)) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $clock = [Diagnostics.Stopwatch]::StartNew()
  $read = Wait-For ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
  $ms = $clock.ElapsedMilliseconds
  # Words on one height are one row, left to right, so a table keeps its rows.
  $words = foreach ($line in $read.Lines) { foreach ($w in $line.Words) {
      [pscustomobject]@{ t = $w.Text; x = $w.BoundingRect.X; y = $w.BoundingRect.Y + $w.BoundingRect.Height / 2; h = $w.BoundingRect.Height; r = $w.BoundingRect.Right } } }
  $rows = @(); foreach ($w in $words | Sort-Object y) {
    $row = $rows | Where-Object { [math]::Abs($_.y - $w.y) -lt 8 * $Scale } | Select-Object -First 1
    if ($row) { $row.words += $w } else { $rows += [pscustomobject]@{ y = $w.y; words = @($w) } } }
  $text = foreach ($row in $rows) {
    $line = ''; $end = $null
    foreach ($w in $row.words | Sort-Object x) {
      if ($null -ne $end) { $line += $(if ($w.x - $end -gt 14 * $Scale) { '  |  ' } else { ' ' }) }
      $line += $w.t; $end = $w.r }
    $line }
  [IO.File]::WriteAllText((Join-Path $Out "$($png.BaseName).txt"), ($text -join "`n"))
  "$($png.BaseName) $ms ms, $(@($words).Count) words"
}
