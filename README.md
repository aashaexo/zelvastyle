# zelva-story-video

Warden AI skill for 50 to 70 second vertical Shorts that tell a shocking true story in a hand drawn 2D animated style.

It takes you from topic to finished video:
topic → script → ElevenLabs voiceover → 8 second multi shot video prompts → assembly with subtitles, sound and music → quality check.

- `SKILL.md` the workflow
- `references/` style bible, prompt guide, story rules, reference breakdowns, frames
- `scripts/` transcribe, plan clips, assemble, make music, check video, breakdown (all take `--help`)

Needs python 3, ffmpeg with libass, numpy. `transcribe.py` installs faster-whisper on first run.

Skill provided by Warden AI
