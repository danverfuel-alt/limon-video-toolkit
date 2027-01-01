# Lim🍋on Studio · Video Toolkit

Inspect local video clips and prepare a vertical master for review.
Designed for mixed camera and AI-generated footage. No account, Python packages
or cloud services required.

## Quick start

Install Python 3.10+ and FFmpeg with ffprobe, libx264 and AAC on PATH.
Run from this directory with a trusted local clip.

    python3 limon.py input.mov
    python3 limon.py input.mov --export portrait.mp4
    python3 -m unittest -v

The first command prints JSON with display dimensions after quarter-turn
rotation, average frame rate, video codec, audio presence and container duration.
Unknown duration or frame rate appears as null.

The second also exports and probes a new 1080 × 1920 MP4 at 30 fps.
It fits the entire image with black padding, uses H.264 CRF 18 and
encodes the first audio track as AAC when present. Silent clips stay silent.
Existing destinations are refused. A failed encode may leave a partial file.

## Try it without personal footage

Run this example from the project directory with both filenames unused.
The first command generates one second of moving test patterns.

```sh
ffmpeg -v error -n -f lavfi -i testsrc2=size=640x360:rate=24 -t 1 -c:v libx264 demo.mp4
python3 limon.py demo.mp4
python3 limon.py demo.mp4 --export portrait.mp4
```

Compare the two sections in the export report.

| JSON field | source | output |
| --- | --- | --- |
| width × height | 640 × 360 | 1080 × 1920 |
| fps | 24.0 | 30.0 |
| codec | h264 | h264 |
| audio | false | false |
| seconds | 1.0 | 1.0 |

Open `portrait.mp4` to check framing. The horizontal test pattern should
appear centered with black space above and below it.

## Troubleshooting

- **Choose a new .mp4 path** — Use a different filename ending in
  `.mp4` and check that the parent directory exists.
- **No video stream** — Select a clip with a video track. An audio file
  with an embedded cover image does not qualify.
- **Missing executable** — Run `ffmpeg -version` and `ffprobe -version`
  in the same terminal you use for Python. Both commands should succeed.

## Scope and contributions

Use square-pixel SDR video. Check HDR, anamorphic footage and unusual rotation
separately. Frame rate conversion can drop or repeat frames. Upscaling cannot
recover missing detail. Audio detection only checks for a stream.

For bug reports include software versions, expected output and a minimal
synthetic reproduction. Keep private media out of issues and commits.
Run the test suite before submitting changes. Tests generate temporary clips.
