# Offline smoke test. Exit code = number of failures.
$env:PATH = [Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [Environment]::GetEnvironmentVariable("PATH","User") + ";" + $env:PATH
$root = Split-Path $PSScriptRoot
Set-Location $root
$env:PYTHONIOENCODING = "utf-8"
$py = ".venv\Scripts\python.exe"
$tmp = Join-Path $env:TEMP "ayh-smoke"; New-Item -ItemType Directory -Force $tmp | Out-Null
$script:fail = 0
function Test-Step($name, [scriptblock]$cmd) {
    & $cmd *> "$tmp\$name.log"
    if ($LASTEXITCODE -eq 0) { "PASS  $name" } else { "FAIL  $name (see $tmp\$name.log)"; $script:fail++ }
}
& $py tests\make_srt.py "$tmp\t.srt"
Test-Step "ffmpeg-render" { ffmpeg -y -f lavfi -i color=c=black:s=1920x1080:d=2:r=30 -f lavfi -i sine=d=2 -shortest -pix_fmt yuv420p "$tmp\t.mp4" }
Test-Step "ffprobe" { ffprobe -v error -show_streams "$tmp\t.mp4" }
Test-Step "rea-probe" { .venv\Scripts\rea-video.exe probe "$tmp\t.mp4" }
Test-Step "rea-decompose" { .venv\Scripts\rea-video.exe --lang en decompose "$tmp\t.mp4" -o "$tmp\rea" --lang en }
Test-Step "hookscore" { & $py .claude\skills\yt-script\hookscore.py --hook "Never answer the voice that calls you from the river." }
Test-Step "title-lint" { & $py .claude\skills\yt-package\title.py --title "Vietnam's Terrifying Water Ghost" --thumb "DON'T ANSWER" }
Test-Step "chapters" { & $py .claude\skills\yt-chapters\chapters.py "$tmp\t.srt" }
"Failures: $script:fail"
exit $script:fail
