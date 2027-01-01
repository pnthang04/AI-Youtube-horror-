---
name: horror-video
description: Makes a YouTube episode for the AI-YouTube-Horror project from start to finish - reference analysis with rea-video, folklore research with sources, a spoken-style script in English and Vietnamese, natural local voices, eerie ink-wash visuals drawn by code, QA and the publishing kit. Use when the user wants a new episode, says "làm video", "làm tập mới", "viết kịch bản", "làm tiếp", "đổi giọng", "phân tích video mẫu", or names a ghost or legend to cover.
---

# Horror video, start to finish

Work from the project root (the folder with AGENTS.md). AGENTS.md holds the rules, file layout and approval gates; this file is the order of work and the commands. Reply in simple, short Vietnamese. Do the next step yourself instead of listing tasks for the user.

| Step | Tool or skill |
|---|---|
| find and read reference videos | yt-dlp, scripts/reference_info.py, yt-viral; rea-video only if needed |
| story | references/story-craft.md, long-form-youtube, storytelling-hooks, yt-script, humanizer-vi |
| voices | scripts/narrate_local.py (VieNeu Đức Trí, Kokoro am_onyx) |
| pictures | external/ink-wash through scripts/render_ink.mjs |
| sound | scripts/mix_episode.py |
| short reels | the horror-reel skill |
| title, description, chapters | yt-package, yt-seo, yt-chapters, scripts/publish_kit.py |
| after release | yt-retention |

Start: read `episodes/<id>/status.json` and continue at the first stage that is not `done`. New episode:

    python scripts/new_episode.py 002-kuchisake-onna "Working title"

Update status.json after every stage.

## 1. Reference videos
What we want from them: how the story is told and how it is paced. Two or three are enough. Skip this stage if references/channels/formula.md already covers the format.
1. List candidates without downloading: `yt-dlp --flat-playlist --print "%(view_count)s|%(duration)s|%(channel)s|%(title)s|%(id)s" "ytsearch30:<query>"`. Several queries at once are fine. Keep 4-17 minute narrated ones.
2. Compare them: `python scripts/reference_info.py ID ID ...` gives views per day, views per follower and the most replayed seconds. Prefer a small channel with a big video: there the story did the work. Look at that channel's failures too.
3. Ask before downloading: YouTube's terms usually forbid it, so the user decides. "Take one and analyse it" is a yes for the number they named. If refused (403, 429), try once more later, then go on without it. No cookies, no workarounds.
4. Story: read the public captions with their times (`yt-dlp --skip-download --write-subs --sub-langs en --sub-format vtt`), next to the most replayed seconds. Note the first line, the rules or promise, what is held back, where the turn is, and what comes after it.
5. Pictures: one frame every 5 s on a contact sheet (`ffmpeg -vf "fps=1/5,scale=460:-1,tile=5x6"`), plus the opening and the most replayed part at one frame a second. Look at them yourself.
6. rea-video is optional and heavy. A full run on a 7.5 minute video was stopped by the system for low memory. If its shot list or sound split is really needed, run it alone through `python scripts/guarded.py 2.5 900 <full path>\.venv\Scripts\rea-video.exe --lang en decompose references\videos\X.mp4 -o references\analyses\X --lang en --ocr-lang en --no-vlm --no-moments`. It says how a video is made, not whether the script is good. Its speech recognition is not installed.
7. Add what is new to references/channels/formula.md. Learn technique only; never reuse their words, pictures or sound.

## 2. Research
Search in English and in the legend's own language. Open the pages; a search summary is not a source. Fill research/sources.md and research/claims.md (LEGEND, FACT or FICTION). Attribute a number to whoever actually published it. Drop a claim whose page cannot be read or does not say it.

## 3. Script, English and Vietnamese
Read references/story-craft.md first and fill in its list before writing.
Use long-form-youtube for structure, storytelling-hooks and yt-script for hooks, and humanizer-vi for the Vietnamese. Write script/script.md and script/script.vi.md with the same `## ` sections.

The user's standing rule: it must sound like a person telling a story.
- Write each language on its own; do not translate line by line. Vietnamese set in the south uses southern speech.
- Vietnamese speaks to "các bạn", never "bạn" (user, 2027-01-01). No "không phải X mà là Y", no neat closing lines.
- Order: the scary call first, then a spoken introduction of about 20 s for international viewers (which country, what people say the ghost is), then the story. After the last line, a few seconds of silence and a spoken ending of about 20 s: would you have done it, what is legend and what is made up, safety advice, a question for the comments. The user asked for both.
- Plain words, uneven sentence lengths, small asides. The narrator may say "I".
- Cut: strings of short dramatic fragments, "not X but Y", morals that explain the story, rhetorical-question chains, "tell us in the comments".
- Run the Vietnamese through the humanizer-vi skill if it is installed.
- Check the plot for holes: what does the ghost know, and when did it learn it? The last line should pay off a detail planted early.
- An invented story gets a title card with a small "fiction, inspired by the legend" line, and the description says so too. The narrator never announces "we made this up" before the story: the user finds it stiff and it kills the mood.

Score five hooks: `.venv\Scripts\python.exe .claude\skills\yt-script\hookscore.py episodes\<id>\script\hooks.txt`. It is a heuristic, so report the score honestly and never as a view forecast.

Both languages need the same number of paragraphs in every section, because the pictures are tied to paragraph numbers. Count them. Keep the older script as script.vi.vN.md before replacing it.

**Stop: the user approves the script.** Paste the whole Vietnamese text in the chat (the user is often on a phone); a file path is not enough. Number the sections so they can answer "section 5, scarier".

## 4. Voices (local, free)
Never edge-tts: the user rejected it as unnatural.

    $env:PYTHONUTF8=1
    .venv-tts\Scripts\python.exe scripts\voice_samples.py vi output\voices "Thái Sơn" "Minh Triết"
    .venv-tts\Scripts\python.exe scripts\narrate_local.py vi episodes\<id>\script\script.vi.md episodes\<id>\audio\narration.vi "Đức Trí"
    .venv-tts\Scripts\python.exe scripts\narrate_local.py en episodes\<id>\script\script.md episodes\<id>\audio\narration.en am_onyx

audio/direction.json holds extra silence and the ghost-voice filters by paragraph number: renumber it whenever paragraphs are added or removed.

Vietnamese settings chosen by the user live in direction.json: `"temperature": {"vi": 1.0}, "pace": {"vi": 1.08}, "line_pause": {"vi": 0.36}` (shorter pauses inside lines, 8% faster). Kokoro has no temperature, only voice and speed. Faster: two runs at once with PART=0/2 and PART=1/2, then one run without PART to join. Have the user hear one passage before recording everything.

Run long narration in the background. Paragraphs are cached, so after an edit only the changed ones are read again. You cannot hear the result: say so, and ask the user to listen. The voices in use are in configs/production.json; the user picked Đức Trí for Vietnamese and am_onyx for English.

## 5. Pictures (ink wash, drawn by code)
The user's taste, learned the hard way: everything drawn by code, no AI images. Eerie, not lively: fog, one small lamp, nearly still figures, slow camera, shots of 4-8 s, the ghost small or hidden, her face once and late. No whoosh or cloth sounds on movement.

How it works: external/ink-wash (MIT, CostaCX) paints wet ink, dry ink and colour on paper with a shader. We use only its brushes; its robot, seal and name are not covered by the licence.
- `scripts/render_ink.mjs`: opens headless Chrome, patches ink.js to 1920x1080 while serving it, pipes frames to ffmpeg, adds captions.
- `CUT=fb` reads audio/fb/ (renderer, render_film, mix_episode). Full short-cut example: episodes/002-corpse-walker/storyboard/shots.fb.ink.js with sound.fb.json. People of the Corpse Walker series are in scripts/ink_walker.js (./walker.js in shot files). Brighten for phones when joining: -vf eq=gamma=1.28:contrast=1.05:saturation=1.06.
- `TALL=1` before the command draws 1080x1920 (Facebook, Shorts) in 720x1280 units; shots get a third argument `tall` and place the same pieces differently instead of cropping. Example: episodes/002-corpse-walker/storyboard/test.ink.js.
- `scripts/ink_page.js`: ink at 15 pictures a second; camera, fog, lamp light and grain at 30.
- `scripts/ink_kit.js`: our people and places. `fig` (any small person; hair hat/short/long/bun/mom/old, pose stand/sit/kneel), `face` (close-up, one half in shadow), `hand` and `finger` (skip = a missing finger, claw = long nails), `hairBack`, `locks`, `deadFace` (ghost), `sunk` (body on the river bed), `house`, `dock`, `room`, `bed`, `table`, `nightRiver`, `straw`, `palm`, `nipa`, `boat`, `lamp`.
- `episodes/<id>/storyboard/shots.ink.js`: every shot of the episode. `S(paragraph, part 0-1, {cam, ink, light, after})`, in 1280x720 units, tied to paragraphs so both languages use one file. Episode 001 is the example to copy from.
- Put scenery in `still(name, ...)` so it is drawn once; a pale thing (hand, cloth) inside a faded `still` turns black, so draw it directly. Many blurred strokes in one frame crash the graphics driver and give black frames. `stroke` from the kit, not from ink.js: the original drops the first and last point of short lines.

What made it eerie: close faces lit from one side with the other half black, tired eyes, small mouth; the ghost first as hair, hand and one eye, the whole face once near the end; a shot with nothing in it after a scare. What looked wrong: round clean cartoon faces, fingers drawn as separate sticks (draw the back of the hand behind them), bodies cut off with a flat edge.

Look at stills first, 20 pictures per call (13 s), for every shot, then a few in the second language:

    bash scripts/ink_sheet.sh <id> SECONDS vi output/stills/a.png 1 8 16 22 ...

Then the whole film, in the background, resumable (run the same command again after a stop; a last argument like 3,17 redraws only those 10-second parts):

    node scripts/render_film.mjs <id> vi shots.ink.js SECONDS output/film.vi.mp4
    .venv-tts\Scripts\python.exe scripts\mix_episode.py <id> vi output\mix.vi.wav sound.film.json
    ffmpeg -i output/film.vi.mp4 -i output/mix.vi.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart episodes/<id>/render/final.vi.mp4

10 minutes of film take about 17 minutes with 3 browsers. Both languages can run together (3 + 2 browsers) with 6 GB RAM free.

Sound cues are [paragraph, position 0-1 or "+seconds", kind, level] in storyboard/sound.film.json; the film length (narration end + about 5 s) is the 5th argument of mix_episode.py and the SECONDS of render_film.mjs; `end_hit_at` is the paragraph of the last story line. Few sounds; silence before a scare.

Thumbnail: storyboard/thumb.ink.js, drawn with the same brushes. Its words must not repeat the title. Vietnamese text needs Times New Roman (Georgia breaks the letter "Ế").

**Stop: the user approves a preview** when the style is new. The ink style was shown on 2027-01-01 and the user preferred it to the earlier looks.

The older stickman kits were rejected by the user and deleted.

## 6. QA
Check with ffprobe (size, length, audio), extracted frames, loudness near -14 LUFS, captions against the script, claims against sources, and a licence for every asset. Write qa/report.md. List what you could not check.

## 7. Publishing kit
English goes to YouTube (one channel, the main product), Vietnamese goes to Facebook (user, 2027-01-01). Never upload the Vietnamese one to YouTube as a second video. Render the Vietnamese one first so the user can comment, then the English one. For Facebook: a lighter Full HD copy render/facebook.vi.mp4 (crf 24), the post in publishing/vi/facebook.txt, and Meta's AI label stays off (user's decision 2027-01-01); the post text says the voice is synthetic. Send the user light copies (720p, about 18 MB) to watch on the phone.

Only if the user later wants a Vietnamese track on the same video: a picture without captions plus two audio files of the same length:

    .venv-tts\Scripts\python.exe scripts\shared_timeline.py <id>     # one timeline that fits both voices
    CLEAN=1 node scripts/render_film.mjs <id> multi-en shots.ink.js SECONDS output/film.multi.mp4
    .venv-tts\Scripts\python.exe scripts\mix_episode.py <id> multi-vi output\mix.multi-vi.wav sound.film.json SECONDS

SECONDS = the narration end + about 5. Captions go up as SRT files. Steps for the user: publishing/CACH-DANG.md.

yt-package (title and thumbnail text), yt-seo, and yt-chapters on the final .srt. Title shape comes from references/channels/formula.md ("Title lessons"): "If you hear X, never do Y | Country Ghost Story"; a high title.py score alone is not enough. YouTube "AI use" question: answer No for these drawn films, never tick Yes on your own; if a film fits one of the four listed cases, ask the user. Ask before any choice viewers can see. Per language in publishing/<lang>/: title.txt, keywords.txt, intro.md, marks.json (paragraph -> chapter name); `scripts/publish_kit.py <id>` builds chapters.txt and description.md from them. The thumbnail comes from storyboard/thumb.ink.js (section 5). Say in the description that the narrator is a synthetic voice; the YouTube AI-use setting is No (see the packaging section). Never upload; the user does.

## 8. After release
The user exports the retention CSV from YouTube Studio; read it with yt-retention and write one lesson to publishing/analytics/lessons.md. If a lesson applies to every episode, add it to this skill.
