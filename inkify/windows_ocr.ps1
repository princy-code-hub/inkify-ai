param([Parameter(Mandatory=$true)][string]$ImagePath, [switch]$AsJson)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
# Convert a WinRT asynchronous operation into a .NET task.
$method = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Wait-WinRtResult($Operation, [Type]$ResultType) {
    # Wait for the typed WinRT operation and return its result.
    $task = $method.MakeGenericMethod($ResultType).Invoke($null, @($Operation))
    $task.Wait()
    $task.Result
}
$file = Wait-WinRtResult ([Windows.Storage.StorageFile]::GetFileFromPathAsync($ImagePath)) ([Windows.Storage.StorageFile])
$stream = Wait-WinRtResult ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream, Windows.Storage.Streams, ContentType=WindowsRuntime])
$decoder = Wait-WinRtResult ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream) ) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Wait-WinRtResult ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) { throw "No Windows OCR language installed." }
$result = Wait-WinRtResult ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType=WindowsRuntime])
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
if ($AsJson) {
    $words = @(foreach ($line in $result.Lines) {
        foreach ($word in $line.Words) {
            $r = $word.BoundingRect
            @{ text = $word.Text; x = $r.X; y = $r.Y; w = $r.Width; h = $r.Height }
        }
    })
    $lines = @(foreach ($line in $result.Lines) {
        $ws = @($line.Words)
        if ($ws.Count -eq 0) { continue }
        $top = ($ws | ForEach-Object { $_.BoundingRect.Y } | Measure-Object -Minimum).Minimum
        @{ text = $line.Text; y = $top }
    })
    ConvertTo-Json -InputObject @{ text = $result.Text; words = $words; lines = $lines } -Depth 5 -Compress
    exit
}
# Preserve line boundaries and paragraph gaps from OCR word coordinates.
$previousBottom = $null
$previousHeight = 0
foreach ($line in $result.Lines) {
    $words = @($line.Words)
    if ($words.Count -eq 0) { continue }
    $top = ($words | ForEach-Object { $_.BoundingRect.Y } | Measure-Object -Minimum).Minimum
    $bottom = ($words | ForEach-Object { $_.BoundingRect.Y + $_.BoundingRect.Height } | Measure-Object -Maximum).Maximum
    $height = $bottom - $top
    if ($null -ne $previousBottom -and ($top - $previousBottom) -gt ([Math]::Max($height, $previousHeight) * 0.65)) {
        [Console]::WriteLine("")
    }
    [Console]::WriteLine($line.Text)
    $previousBottom = $bottom
    $previousHeight = $height
}
