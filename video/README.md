# Regenerate the CEO briefings

The report includes prebuilt videos. Running Flask requires no video tooling, network access or speech credentials. These monthly updates are separate from the take-home screen recording.

## Review the story first

Run `python reconcile.py` from the app environment and compare the selected month in the [report](http://127.0.0.1:5057/) with [scripts.json](scripts.json). Each scene contains a heading, a large display value, a supporting line and the spoken text, in that order. The transcript uses that same spoken text. Review the numbers after every ledger change. The scripts are editorial snapshots and do not update automatically.

| Period | Evidence to check | Proposed action |
| --- | --- | --- |
| January | $8,470.45 in gross profit covered less than half of $18,500 in salaries. All $9,000 of quarterly rent was recorded in January. | Follow up on any expo leads and track profit on resulting orders. |
| February | Revenue fell to $8,549.75 despite a smaller loss. JE-012 reduced revenue by $650.25. | Ask Blue Door about the return before deciding on a remedy. |
| March | The loss fell from $13,230.25 to $9,720.24, a $3,510.01 improvement. Gross profit covered about 53% of salaries. | Test repeat orders and check what remains after discounts and product costs. |

The narration rounds amounts for speech. The frames display exact amounts. Actions are suggestions, not forecasts.

## Build on macOS

Use Python 3.12, FFmpeg with libx264 (tested with 7.1.1), and the macOS supplemental Arial, Arial Bold and Georgia fonts. Install FFmpeg with `brew install ffmpeg` if needed. From the repository root, use a separate environment so the application dependencies stay small.

```sh
python3.12 -m venv video/.venv
video/.venv/bin/python -m pip install -r video/requirements.txt
video/.venv/bin/python video/voice.py
video/.venv/bin/python video/render.py
```

1. **Speech.** The first script sends only the spoken text to Microsoft’s online speech service through edge-tts. Use approved, nonconfidential copy. The voice is en-US-AvaMultilingualNeural at +4%. If service access fails, retry with the pinned environment. Do not silently switch voices. Takes are cached under video/.cache by voice, rate and text.
2. **Rendering.** The second script works offline. Pillow draws the animated scenes, and FFmpeg combines the voice and frames into 1280 × 720 H.264/AAC MP4s. Each scene follows its recorded length. Captions within a scene are timed approximately by text length. Rendering overwrites the three MP4, JPEG and WebVTT sets under [static/briefings](../static/briefings/).
3. **Routing.** [app.py](../app.py) maps exact start and end dates to month names. Q1 highlights March, the last full month. Custom periods without a matching briefing show no player. To add a month, add four scenes, update the map and extend [the period tests](../tests/test_api.py). Restart Flask to reload scripts and transcripts.
4. **Review.** Run `python -m pytest -q` in the app environment. Open each month, play through the last sentence, enable English captions, expand the transcript and compare the figures with the statement. Check that text fits, names sound right and the recommendation follows from the evidence. Test a partial month too. Commit the scripts and generated files together.
