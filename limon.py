"""Local preflight and portrait export for short videos."""
import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path


def inspect(path):
    if not path.is_file():
        raise ValueError("Input file not found")
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file",
        "-show_streams", "-show_format", "-of", "json", str(path.resolve())
    ])
    data = json.loads(raw)
    streams = data["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if not video:
        raise ValueError("No video stream")
    w, h = video["width"], video["height"]
    rotation = next((s["rotation"] for s in video.get("side_data_list", [])
                     if "rotation" in s), 0)
    if rotation % 180 == 90:
        w, h = h, w
    try:
        fps = float(Fraction(video["avg_frame_rate"]))
    except (ValueError, KeyError, ZeroDivisionError):
        fps = None
    return dict(width=w, height=h, fps=fps, codec=video["codec_name"],
                audio=any(s["codec_type"] == "audio" for s in streams),
                seconds=float(data["format"].get("duration", 0)) or None)


def export(source, target):
    if target.suffix.lower() != ".mp4" or target.exists():
        raise ValueError("Choose a new .mp4 path")
    filters = ("scale=1080:1920:force_original_aspect_ratio=decrease:"
               "force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,"
               "setsar=1,fps=30,format=yuv420p")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n",
                    "-protocol_whitelist", "file", "-i", str(source.resolve()),
                    "-map", "0:V:0", "-map", "0:a:0?", "-map_metadata", "-1",
                    "-map_chapters", "-1", "-vf", filters, "-c:v", "libx264",
                    "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(target.resolve())], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path)
    parser.add_argument("--export", type=Path, metavar="NEW.mp4")
    args = parser.parse_args()
    try:
        report = {"source": inspect(args.clip)}
        if args.export:
            export(args.clip, args.export)
            report["output"] = inspect(args.export)
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
