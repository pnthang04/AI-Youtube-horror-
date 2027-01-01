# Recreates external repos (at locked commits), .venv and project skills. Runs no third-party install script.
# Needs: git, uv, node, and ffmpeg (winget install Gyan.FFmpeg)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot
Set-Location $root
$lock = Get-Content configs\repos.lock.json -Raw | ConvertFrom-Json
foreach ($r in $lock.PSObject.Properties) {
    $dir = "external\$($r.Name)"
    if (-not (Test-Path $dir)) { git clone -q $r.Value.url $dir; git -C $dir checkout -q $r.Value.commit }
}
if (-not (Test-Path .venv)) { uv venv --python 3.12 .venv }
$py = ".venv\Scripts\python.exe"
uv pip install --python $py ".\external\rea-video[ocr]" edge-tts
uv pip uninstall --python $py opencv-python
uv pip install --python $py --reinstall-package opencv-python-headless "opencv-python-headless>=4.8,<5"
New-Item -ItemType Directory -Force .claude\skills | Out-Null
$copies = @{
    "youtube-agent-skill" = "yt-script","yt-package","yt-seo","yt-chapters","yt-retention","yt-viral","yt-edit"
    "storytelling-skills" = "long-form-youtube","storytelling-hooks"
    "rea-video" = @("rea-video")
}
foreach ($repo in $copies.Keys) {
    foreach ($s in $copies[$repo]) {
        if (-not (Test-Path ".claude\skills\$s")) { Copy-Item "external\$repo\skills\$s" ".claude\skills\$s" -Recurse }
    }
}
$j = ".claude\skills\directing-stickman-videos"
if (-not (Test-Path $j)) { New-Item -ItemType Junction -Path $j -Target "$root\external\stickman-video-director\skills\directing-stickman-videos" | Out-Null }

# Stickman B4 runtime (documented upstream setup: npm ci --ignore-scripts plus a private Python env)
Push-Location "$root\external\stickman-video-director\skills\directing-stickman-videos"
node scripts/autopilot.mjs setup --style B4 --install --edge-tts
Pop-Location

# Local voices (VieNeu downloads its own model on first use)
if (-not (Test-Path .venv-tts)) { uv venv --python 3.12 .venv-tts }
uv pip install --python .venv-tts\Scripts\python.exe vieneu==3.9.2 kokoro-onnx==0.7.0
New-Item -ItemType Directory -Force models\kokoro | Out-Null
foreach ($f in "kokoro-v1.0.onnx","voices-v1.0.bin") {
    if (-not (Test-Path "models\kokoro\$f")) { curl.exe -fL -o "models\kokoro\$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f" }
}
