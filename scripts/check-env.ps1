$env:PATH = [Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [Environment]::GetEnvironmentVariable("PATH","User") + ";" + $env:PATH
$root = Split-Path $PSScriptRoot
foreach ($t in "git","python","node","npm","uv","ffmpeg","ffprobe","yt-dlp") {
    $c = Get-Command $t -ErrorAction SilentlyContinue
    if ($c) { "OK       $t  $($c.Source)" } else { "MISSING  $t" }
}
foreach ($p in ".venv\Scripts\rea-video.exe",".venv\Scripts\edge-tts.exe",".claude\skills\directing-stickman-videos\SKILL.md") {
    if (Test-Path (Join-Path $root $p)) { "OK       $p" } else { "MISSING  $p" }
}
"Free disk GB: " + [math]::Round((Get-PSDrive C).Free / 1GB, 1)
