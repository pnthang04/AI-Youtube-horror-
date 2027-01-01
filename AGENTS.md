# AI-YouTube-Horror: agent guide
Goal: ~10 min YouTube videos, in English for YouTube (one channel) and in Vietnamese for Facebook, on Asian horror folklore (US audience), eerie 2D ink wash drawn by code (dark, fog, one lamp), 1920x1080, rendered locally, no paid APIs without approval. One agent orchestrates the skills; no multi-agent system.

Start of every session: read this file, then `episodes/<id>/status.json`, and continue at the first stage that is not `done`. Settings: configs/production.json. Brand rules: channel/*.md.

Entry point: the `horror-video` skill runs the whole pipeline step by step.

## Skills (.claude/skills/)
| Skill | Use for | Not for |
|---|---|---|
| rea-video | analysing reference videos; re-checking the final render | copying a competitor |
| yt-viral | finding outlier videos in the niche (public listings only) | |
| long-form-youtube | outline, open loops, mid-video re-hook (structure owner) | |
| storytelling-hooks | hook psychology | |
| yt-script | 5 hooks scored with hookscore.py, then spoken script | its talking-head advice |
| yt-package | title + thumbnail text pairing | |
| yt-seo, yt-chapters | description, tags, chapters | |
| yt-edit | required by yt-chapters (shared SRT parser) | |
| yt-retention | reading the Analytics retention CSV | |
| horror-reel | short vertical reels: study many reels, clear story, draw, check | the 10-minute film |
| yt-shorts | picking and rewriting moments for short reels; see horror-reel | |
| directing-stickman-videos | storyboard, stickman animation, voice, captions, sound, render, thumbnail art | writing research or facts |

Left out as duplicates: titles-and-thumbnails (yt-package), retention-audit (yt-retention), and the short-form, email, carousel, wireframe skills.

Overrides: where a yt-* skill says `~/.claude/youtube/voice.md`, use channel/VOICE.md. Never write outside this project. Do not edit external/.

## Pipeline
| # | Stage (status key) | Input | Output (under episodes/<id>/) | Done when | User approval |
|---|---|---|---|---|---|
| 1 | competitor | 3-5 permitted reference videos in references/videos/ | references/analyses/<slug>/VIDEO.md, references/channels/formula.md | formula written | which videos, how obtained |
| 2 | research | topic | research/brief.md, research/sources.md, research/claims.md, research/rights.md | every claim has a status | |
| 3 | script | research/ | script/script.md, script/scenes.json | word and source checks pass | yes: script |
| 4 | storyboard | scenes.json | storyboard/ and assets/ | every scene has a shot | yes: style |
| 5 | preview | storyboard | render/preview.mp4 (first 20 s with sound) | | yes |
| 6 | render | approved preview | audio/, render/final.<lang>.mp4, render/captions.<lang>.srt | ffprobe: 1920x1080, has audio | |
| 7 | qa | final.mp4 | qa/report.md | no open blocker | |
| 8 | publishing | final + qa | publishing/ (video copy in output/<id>/, thumbnail.png, title.txt, description.md, keywords.txt, chapters.txt, sources.md) | files exist | yes: the user uploads |
| 9 | analytics | Studio CSV export | publishing/analytics/metrics.csv, lessons.md | | |

Never upload or publish anything.

`script/scenes.json`: list of {id, start_hint_s, narration, visual, motion, sfx, music, emotion, claim_ids}.

## Naming
Episodes `NNN-kebab-name`. Scenes `s001`. Claims `C01`. Sources `S01`. Files lowercase kebab-case.

## Fact rules
- Each claim in research/claims.md is tagged LEGEND, FACT, or FICTION (our dramatisation).
- FACT needs two independent sources. LEGEND needs at least one source saying people tell it. No invented places, dates, victims or quotes.
- Record URL, author, access date and licence per source. Retell in our own words.
- Shared knowledge goes in knowledge/{folklore,sources,fact-check}/.

## Quality bar (qa/report.md)
Script (1200-1400 words, adjusted to measured voice speed: minutes = words / wpm), claim accuracy, character consistency, motion, voice/caption sync, loudness around -14 LUFS, pacing, rights of every asset (assets/LICENSES.md), YouTube policy (violence, minors, synthetic-content disclosure), retention as a heuristic only. Never predict views.

## Resume and errors
- After a stage: set it to `done` in status.json with the output paths. Never redo a `done` stage unless the user asks.
- Before generating an asset or audio clip, reuse the file if it exists.
- On failure: set `blocked` with the exact error in `note`, do the independent stages, and report. Do not switch to a paid service to get around it.
- Never put keys in files or chat. Do not run third-party install scripts before reading them.

## Commands (PowerShell)
    scripts/setup.ps1        # recreate .venv and skills
    scripts/check-env.ps1    # tools and versions
    tests/smoke.ps1          # offline checks

## Known limits
- Picture style: eerie ink wash drawn by code (external/ink-wash, scripts/render_ink.mjs, scripts/ink_kit.js, scripts/render_film.mjs, storyboard/shots.ink.js). See the horror-video skill, section 5.
- Voices: use scripts/narrate_local.py with .venv-tts (VieNeu-TTS for Vietnamese, Kokoro for English; both Apache-2.0, local, free). The user rejected the edge-tts voices as unnatural; do not go back to them. Chatterbox was tried for English and rejected too; keep am_onyx. Subtitle timing inside a paragraph is estimated.
- B4 setup and doctor passed. B4 locks its narrator to the voice "Brian" (needs an explicit override to change), and its project template defaults to 1280x720: set 1920x1080 and verify with a preview.
