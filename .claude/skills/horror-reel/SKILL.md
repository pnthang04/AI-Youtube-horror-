---
name: horror-reel
description: Makes a short vertical ghost reel (Facebook Reels, YouTube Shorts) for AI-YouTube-Horror - studies many high-view reels with rea-video, builds a story that is clear on first watch, then draws, voices and checks it. Use for "làm reel", "video ngắn", "bản Facebook", "REA reel", "xem không hiểu", "nhồi nhét", "nhịp nhanh quá", or when a long episode needs a short version.
---

# Horror reel, from study to file
Voices, drawing and commands are in the horror-video skill (sections 4-7). This file covers what is different in a short one. Reply in short, simple Vietnamese.

Why it exists: on 2027-01-01 our first reel (Corpse Walker 1, 2:43) had good pictures and a good mystery, but the user watched it and understood nothing: "cảm giác nhồi nhét quá, xem chả hiểu gì". All the technical checks had passed. **Clear on first watch comes before mysterious.**

## 1. Study (skip if the numbers below are under about 3 months old)
Many reels, never one. Take 8-15: mostly small channels with big views (there the story did the work), in both languages, and some close to our own subject.

    python scripts/reel_find.py "truyện ma" "scary story animated"        # public Shorts by views
    yt-dlp -S "res:480,ext:mp4" ...                                       # user must have agreed to downloads; 403/429 = leave it
    yt-dlp --skip-download --write-auto-subs --sub-langs vi-orig (or en-orig) --sub-format vtt ...   # one at a time
    python scripts/reel_measure.py A.mp4 B.mp4 OURS.mp4                   # cuts, words a minute, quiet
    python scripts/reel_story.py A.vi-orig.vtt 5                          # what is said when
    bash scripts/reel_sheet.sh A.mp4 A.jpg                                # 36 pictures: look at them
    python scripts/guarded.py 0.7 400 <full path>\.venv\Scripts\rea-video.exe --lang en decompose A.mp4 -o references/analyses/reel-A --lang en --ocr-lang en --no-vlm --no-moments

rea-video: one at a time, nothing heavy beside it, about 5 minutes for a 1-minute reel. It tells how a reel is made (shots, captions, music, effects). It does not tell whether the story works: that comes from the words by second and the sheet. Facebook does not show reel views in search, so Shorts stand in for it; say so.

Put OURS on the same table and the same kind of sheet, then write two lists: what is fine, what is not. Add findings to references/channels/formula.md. Technique only: never their words, pictures or sound.

## 2. What the study showed (14 reels, 300K-9.9M views, 2027-01-01)
- Speed is not the difference: they speak 120-320 words a minute, we spoke 171; "Mom Counts Us" cuts every 2.4 s, we cut every 2.7 s.
- The difference is **how much is new**. Theirs return to the same one to three places and the same two or three faces. Ours had about ten places and five or six separate mysteries.
- The rule or strange habit is said in plain words at the start, and the whole reel is about that one thing.
- The end goes back to the first thing and turns it over (the count comes out wrong; the seventh cup stands at my door; the whistle sounds far away).
- The viewer knows the danger before the character does. That makes fear; not knowing what is going on only makes confusion.
- Hit reels run 22-170 s. The long ones are as simple as the short ones.
This is a pattern in what was seen, not proof, and never a view forecast.

## 3. Story: fill this in before writing
| Part | Share | Job | Example: Mom Counts Us |
|---|---|---|---|
| 1. Rule | first 5-10% | one plain sentence: the sign and what it means | every night mom counts us |
| 2. Normal | 15-20% | who, where, the rule working as usual | one, two, three |
| 3. Break | 15-20% | the sign appears; the viewer sees it first | four |
| 4. Follow | 30-35% | one goal, one path, one clue leading to the next | look around, find the photo |
| 5. Turn | 15-20% | the answer, shown in one picture | I am not in the photo |
| 6. Callback | last 5-10% | the same words or picture as part 1, now wrong; then stop | this time she didn't count me |

Limits. Over one of them: cut, do not speed up.
- one rule, one question, one turn plus the callback
- at most 3 places and 3 people who matter; a name only if it is used again
- told in order; never open with the ending if the viewer cannot know who the people are
- an unusual custom (corpse walking, ghost wedding) gets one plain sentence before it matters
- one new fact per sentence; each scene exists *because of* the one before, not "and then"
- every strange detail serves the one question; the others go to the long film or the next episode
- in a series each reel is a whole story; check the series file for secrets and false leads
- length follows the story: 1:00-2:15, about 330 Vietnamese words at most

**Clarity test before recording.** From the script alone answer in one short sentence each: Who? What do they want? What is the rule? What goes wrong? How does it end? Then retell it in four sentences. If that needs a "by the way", the script is not ready. Then paste the whole text in the chat and ask the user whether they get it on one reading. Recording starts after their yes.

## 4. Pictures and pace
- List the places first (2-3), then the shots. Inside a place change only the distance: wide, face, hand or object, wide again. Come back to the same set-up when something has changed in it.
- First picture of each new place is wide and stays 4-6 s. Ordinary shots 3-5 s, the turn 6-8 s. A quick cut only for a shock.
- What the voice names is what the picture shows, in the same second.
- Count and repeat on screen when the story counts (five papers, then four).
- Faces in the upper third, text clear of the top 10%, bottom 20% and right edge. Captions large, two lines at most, key word in colour.
- First frame works without sound: one picture and 3-6 words.

- Loop: where the story allows it, let the last line feed the first one and end without an end card, so a second watch starts by itself.
- Counting: storyboard `nums()` puts a number over each head as it is spoken. Key words in captions: storyboard/keys.fb.<lang>.json (list of phrases shown in yellow).
- Worked example: episodes/002-corpse-walker/storyboard/shots.fb.ink.js (shots tied to paragraphs with P(paragraph, +seconds)), sound.fb.json.

## 5. Voice and sound
Đức Trí, temperature 1.0, pace about 1.04, line pause about .42 s; 1-1.6 s of silence after the break, the turn and the last line. One recurring sound for the rule. Room sound never stops completely except at the turn.

## 6. Gates
1. script passes the limits and the clarity test -> **user approves the text**
2. stills of every shot on one sheet: can the story be followed without words? -> fix
3. render, mix, join (horror-video section 5, CUT=fb TALL=1)
4. measure it with reel_measure.py and put it beside the table in section 2; check size, loudness, captions
5. **user watches and approves.** Ask "bạn hiểu truyện không?" before asking about looks. Never post without a clear yes. AI label stays off (user's decision).
6. after a week: 3-second views, average watch time, shares -> one lesson here

## Skills found on the web (read 2027-01-01, none installed)
| Skill | What we took | Why not installed |
|---|---|---|
| iart-ai/tiktok-video-skills, short-form-video | one idea per video, ending that loops, safe zone | built for Remotion; its percentages have no source |
| edotheDev/claude-video-kit, story-reel | final voice before pictures, key word highlighted, each language rewritten | true stories over real footage and music |
| mohitagw15856/pm-claude-skills, short-form-script | "long-form structure crammed into 30s" named as a mistake | marketing scripts with a call to action |
| ameerbashak/claude-skills, reel-craft | measures 30 reels frame by frame, like our study | only its summary was read; promo reels |
| Animated Horror Reels Skill | | paid (Rs 1,499), closed, so not read |
| LearnPrompt/goodcase, horror-suspense-short | scare lands on the bystander's face | prompts for AI video |

Lessons from the user, newest first:
- 2027-01-01, v4 (clear, 2:21, three places): "sao sao, không hay", and "có vẻ như bạn rea từ video dài". Clear was not enough. Causes found: it was still a ten-minute plot made shorter; the narrator told everything in one voice; and it was the stillest of 12 reels measured (scripts/reel_energy.py: movement 1.2 against 1.7-5.6). So: **invent the reel as a reel** - one room, one situation, people talking to each other in their own voices (scripts/narrate_cast.py), movement about 2.5-3, and a last line that changes what was seen.
- 2027-01-01: story and drawing fine, build from start to end not fine, crammed, could not be understood.
