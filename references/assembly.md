# Assembly (clips + voiceover to final video)

## Inputs
- A folder with all clips named in order, for example `clip_01.mp4` to `clip_13.mp4` (natural sort is used, so `clip_2` comes before `clip_10`). If the names are not in order, ask the user for the order or rename them.
- The ElevenLabs voiceover (mp3 or wav)
- Word timestamps `words.json` (from Phase 4) or the script text
- Optional music file. If none, use `--music auto` (a simple generated ambient bed). Tell the user in one line which one is used.

## Step 1: Inspect the clips
For each clip: duration (about 8 s), resolution (vertical), audio present. Extract a frame from the start, middle and end of each clip and look at them. Check:
- Same hero design, same art style, same palette per location
- No text, letters or watermarks burned into the picture
- The clip continues the previous clip's last frame
- No speech or music was added by the generator (sound effects only)
- No melted faces, flicker or broken hands in close ups
Report problems in at most five lines. For a bad clip, write a fixed prompt (same shots, softer wording or simpler action) and ask the user to regenerate only that clip. Do not assemble with a bad clip unless the user says to.

Run `python3 scripts/check_video.py --inspect-clips clips/` first: it lists every clip (duration, size, fps, audio, landscape warning) and saves a start, middle and end sheet per clip in `checks/`.

## Step 2: Get word timestamps
Best: `python3 scripts/transcribe.py voice.mp3 -o words.json --prompt "<script text>"` (installs faster-whisper if needed; the prompt helps spell names). Skip if `words.json` exists from Phase 4.
Check the words against the script and fix mistakes (names, numbers) in `words.json`. If transcription is impossible, save the narration to `script.txt` and use `--script`. Timing is then only approximate, so say so.

## Step 3: Run
```
python3 scripts/assemble.py --clips clips --voice voice.mp3 --words words.json --music auto -o final.mp4
```
The script:
- scales and center crops every clip to 1080x1920 at 24 fps (landscape clips are cropped, not rejected) and joins them in one encode pass
- makes the video end 0.6 s after the voiceover (extra clip time is cut, a short shortfall holds the last frame, and it warns you if the clips are shorter than the voice)
- burns mustard yellow bold subtitles (Montserrat ExtraBold, then Poppins, then DejaVu Sans), 2 to 4 words at a time, about 80 percent down the frame
- burns the credit "Skill provided by Warden AI" at the top center for the full duration (cannot be turned off)
- mixes the voiceover on top, the clip sound effects ducked under it, and the music ducked under it, normalized to a loud but clean level for Shorts

## Step 4: Quality gate
```
python3 scripts/check_video.py final.mp4 --voice voice.mp3 --strips strips
```
It prints PASS, WARN or FAIL for: 1080x1920, 24 fps, codecs, tail after the voice, shot count and average length (1.3 to 2.3 s), low motion shots, 50 to 70 s duration, the credit, loudness (−16 to −12 LUFS), true peak, black and frozen sections. Any FAIL means do not deliver. Open a few filmstrips and a few frames: subtitles in the right place and style, the credit visible at the top, no overlap with the picture's key subject. If a clip is the problem, ask for a regenerated clip and re run. If the sync is off, re check `words.json`.

## Useful options
| Problem | Fix |
|---|---|
| A clip has generator speech or music | regenerate with a stricter AUDIO line; quick fix `--clip-audio 0` mutes all clip audio |
| Effects too loud or quiet | `--clip-audio 0.3` to `0.6` |
| Music too loud | `--music-volume 0.3` |
| Need a quick draft | `--preview` |
| Different font | `--font "Name"` or `--font-file Font.ttf` |
| One clip replaced | replace the file with the same name and re run assemble only |

## When you cannot run code
Give the user these steps for any video editor: put clips in order on the timeline, trim the end to voiceover length plus half a second, put the voiceover on its own track, lower the clip audio to about 45 percent, add music at about 15 to 20 percent under the voice, add mustard yellow (#F2C230) bold word chunk subtitles with a dark outline, about 80 percent down the frame, add the credit text "Skill provided by Warden AI" small at the top center for the whole video, export vertical 9:16.
