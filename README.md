# Data Storytelling Video: "Why are we losing 1 in 4 customers?"

**Summary:** A 5-minute data story for a non-technical leadership team, built from my churn analysis dashboard: context, three insights, a revenue estimate and one clear decision.
**Includes:** 8 annotated slides, a timed narration script, subtitles and a captioned draft video to record my voice-over on.

> Part of my data analytics portfolio · Lesson 63 · builds on Lesson 62 (churn analysis)

## 1. Audience and decision
- **Audience:** leadership team, no analytics background (so no jargon: "churn" is explained in the first 30 seconds).
- **Decision I am asking for:** approve a 90-day retention pilot.

## 2. Story structure

| Part | Slides | Message |
|---|---|---|
| Hook | 1 | 1 in 4 customers leave |
| Context | 2 | 1,869 of 7,032 customers left (26.6%), and they pay more ($74 vs $61 a month) |
| Conflict (insights) | 3, 4, 5 | Contract type (42.7% vs 2.8%), the first year (47.7%), small controllable things (payment method, tech support) |
| Resolution | 6 | Cutting churn 5% protects about $83k a year (about $314k for 5 points) |
| Call to action | 7 | Run a 90-day pilot: approve it today |
| Close | 8 | Patterns are not proof of cause: test first |

Storytelling rules applied: one message per chart, the headline states the message, the key bar is red and annotated, the sequence runs from problem to cause to value to action.

## 3. Files
| File | What |
|---|---|
| `video/data_story_draft.mp4` | 5:00 captioned draft (no voice yet) |
| `video/subtitles.srt` | Subtitles to upload with the final video |
| `script.md` | Timed narration, 662 words, with delivery tips |
| `slides/slide1-8.png` | The slides (1920x1080) |
| `build_story.py` | Regenerates everything from `data/` (numbers come from my Lesson 62 analysis) |

## 4. How to finish the video (record your voice)
1. Open `script.md` and read the narration aloud once or twice. Aim for about 130 words per minute.
2. Play `data_story_draft.mp4` and record your voice with a phone voice memo or any recorder, reading the script in time with the captions. Or screen-record the slides while you talk, using the slide PNGs.
3. To add your recording to the draft with ffmpeg:
   ```bash
   ffmpeg -i video/data_story_draft.mp4 -i my_voice.m4a -map 0:v -map 1:a -c:v copy -shortest final_story.mp4
   ```
   Any editor works too (CapCut, DaVinci Resolve, Clipchamp): put the slides on the timeline and your audio on top.
4. Upload `final_story.mp4` with `subtitles.srt`; check the voice fits the length (5 minutes plus or minus 30 seconds is fine).

## 5. Limitations
- The draft video has captions only; the voice-over is mine to record.
- The data is a public sample dataset, not my employer's. Revenue figures assume saved customers keep paying 12 months and ignore the cost of the offers; the story says so on slide 6 and in the narration.
- The findings are associations, not proven causes: the call to action is a test, not a rollout.

## 6. Rebuild
```bash
pip install matplotlib pandas pillow   # plus ffmpeg installed on your computer
python build_story.py
```
