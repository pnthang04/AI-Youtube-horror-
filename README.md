# AI-YouTube-Horror
Local pipeline for ~10 minute English videos on Asian horror folklore. Rules and pipeline: AGENTS.md.

## Use
    powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
    powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1
    powershell -ExecutionPolicy Bypass -File tests\smoke.ps1

Then open Claude Code in this folder and say: "Continue episode 001-ma-da".

## Status
Set up only. No research, script or video has been produced yet.
Stickman engine: B4 setup and doctor passed (2026-12-31). No stickman animation has been rendered yet.

## Cost
No API key is required. edge-tts is free but unofficial. Image generation for some stickman styles, and a VLM for rea-video, are optional and may cost money.
