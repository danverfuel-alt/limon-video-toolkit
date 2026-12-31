import subprocess
import tempfile
import unittest
from pathlib import Path
from limon import inspect, export


class VideoTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name) / "test clip.mp4"
        self.dst = self.src.with_name("out.mp4")

    def render(self, audio):
        extra = ["-f", "lavfi", "-i", "anullsrc"] if audio else []
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=s=320x180:r=24", *extra, "-t", "0.5",
                        str(self.src)], check=True)
        self.assertEqual(inspect(self.src)["fps"], 24)
        export(self.src, self.dst)
        result = inspect(self.dst)
        self.assertEqual((result["width"], result["height"], result["fps"],
                          result["codec"], result["audio"]),
                         (1080, 1920, 30, "h264", audio))

    def test_audio(self):
        self.render(True)

    def test_silent(self):
        self.render(False)

    def test_missing(self):
        with self.assertRaises(ValueError):
            inspect(self.src)

    def test_no_overwrite(self):
        self.dst.write_bytes(b"keep")
        with self.assertRaises(ValueError):
            export(self.src, self.dst)
        self.assertEqual(self.dst.read_bytes(), b"keep")
