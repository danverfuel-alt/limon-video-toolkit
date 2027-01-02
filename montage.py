"""Cut the opening seconds of each clip into a portrait reel.

python3 montage.py first.mp4 second.mov -o reel.mp4 --seconds 2

Use trusted square-pixel SDR inputs with aligned audio and video starts.
Short shots hold their last frame. Missing or short audio gets silence.
The first audio stream is used. Output always includes stereo AAC.
"""
import argparse
import math
from pathlib import Path
import subprocess

from limon import inspect


def assemble(clips, output, seconds=2):
    if len(clips) < 2:
        raise ValueError("Provide at least two clips")
    if not math.isfinite(seconds) or not 1 / 30 <= seconds <= 120:
        raise ValueError("Choose between one frame and 120 seconds per shot")
    if output.exists() or output.suffix.lower() != ".mp4":
        raise ValueError("Choose a new .mp4 path")

    frames = round(seconds * 30)
    samples = frames * 1600  # 48000 Hz / 30 fps
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-n"]
    filters = []
    pairs = []
    for i, path in enumerate(clips):
        info = inspect(path)
        cmd.extend(["-protocol_whitelist", "file", "-i", str(path.resolve())])
        filters.append(
            f"[{i}:V:0]setpts=PTS-STARTPTS,fps=30:round=up,"
            "scale=1080:1920:force_original_aspect_ratio=decrease:"
            "force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,format=yuv420p,tpad=stop_mode=clone:stop=-1,"
            f"trim=end_frame={frames},setpts=N/(30*TB)[v{i}]"
        )
        audio = (f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,apad"
                 if info["audio"] else "anullsrc=r=48000:cl=stereo")
        filters.append(f"{audio},atrim=end_sample={samples},asetpts=N/SR/TB[a{i}]")
        pairs.append(f"[v{i}][a{i}]")

    filters.append("".join(pairs) + f"concat=n={len(clips)}:v=1:a=1[v][a]")
    subprocess.run(cmd + [
        "-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]",
        "-map_metadata", "-1", "-map_chapters", "-1", "-r", "30",
        "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(output.resolve())
    ], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("clips", nargs="+", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--seconds", type=float, default=2, help="per shot, rounded to 30 fps")
    args = parser.parse_args()
    try:
        assemble(args.clips, args.output, args.seconds)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
