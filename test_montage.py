from array import array
from pathlib import Path
import subprocess
import tempfile
import unittest

from montage import assemble
from limon import inspect


class MontageTests(unittest.TestCase):
    def test_cut_and_audio_alignment(self):
        with tempfile.TemporaryDirectory() as folder:
            red, blue, out = [Path(folder) / name for name in
                              ("short red.mp4", "blue.mp4", "out.mp4")]
            base = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i"]
            subprocess.run(base + ["color=red:s=320x180:r=24:d=0.2", str(red)], check=True)
            subprocess.run(base + ["color=blue:s=180x320:r=60:d=1", "-f", "lavfi",
                                   "-i", "sine=frequency=440:duration=1", str(blue)], check=True)
            assemble([red, blue], out, 0.5)
            data = inspect(out)
            self.assertEqual((data["width"], data["height"], data["fps"]), (1080, 1920, 30))
            self.assertAlmostEqual(data["seconds"], 1, delta=0.034)
            decode = ["ffmpeg", "-v", "error", "-i", str(out)]
            pixels = subprocess.check_output(decode + [
                "-vf", "crop=4:4:540:960,scale=1:1", "-pix_fmt", "rgb24",
                "-f", "rawvideo", "-"])
            self.assertEqual(len(pixels), 30 * 3)
            for frame in range(30):
                self.assertGreater(pixels[3 * frame + (0 if frame < 15 else 2)], 200)
            pcm = array("h", subprocess.check_output(decode + [
                "-ac", "1", "-ar", "48000", "-f", "s16le", "-"]))
            self.assertLess(max(map(abs, pcm[:22000])), 10)
            self.assertGreater(max(map(abs, pcm[26000:46000])), 500)
            with self.assertRaises(ValueError):
                assemble([blue, red], out)

    def test_invalid_limits(self):
        for seconds in (0, -1, float("nan"), float("inf"), 121):
            with self.assertRaisesRegex(ValueError, "seconds"):
                assemble([Path("a"), Path("b")], Path("out.mp4"), seconds)

    def test_single_input(self):
        with self.assertRaisesRegex(ValueError, "two clips"):
            assemble([Path("a")], Path("out.mp4"))
