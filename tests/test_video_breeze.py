"""Pure wind checks plus an optional fresh-process Blender integration test."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/design/joyally-video/scripts"
sys.path.insert(0, str(SCRIPTS))
from breeze import angles

BLENDER = os.environ.get("BLENDER") or shutil.which("blender")


class BreezeTests(unittest.TestCase):
    def test_loop_and_travel(self):
        for frame in (0, 59.25, 95, -4):
            value = angles(frame, 96, 0, 1, 1)
            self.assertAlmostEqual(value, angles(frame+96, 96, 0, 1, 1))
            self.assertAlmostEqual(value, angles(frame+24, 96, 1, 1, 1))
        self.assertNotEqual(angles(0, 96, 0, 1, 1), angles(0, 96, 0, 1, 2))
        with self.assertRaises(ValueError):
            angles(0, 96, 0, 1, 1, travel=0)

    @unittest.skipUnless(BLENDER, "Set BLENDER to run the .blend round-trip")
    def test_scene(self):
        with TemporaryDirectory() as base:
            out = Path(base) / "study"
            generate = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
                        "-P", str(SCRIPTS / "meadow.py"), "--", "--out", str(out)]
            subprocess.run(generate, check=True)
            blend = out / "meadow.blend"
            self.assertTrue(blend.is_file())
            self.assertNotEqual(subprocess.run(generate, capture_output=True).returncode, 0)
            subprocess.run([BLENDER, "-b", str(blend), "--python-exit-code", "1",
                            "--python-expr", CHECK], check=True)


CHECK = """
import bpy
s = bpy.context.scene
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 96, 24)
def track(i, f):
    s.frame_set(f)
    return [bpy.data.objects[f"Reed{i}.{j}"].matrix_world.translation.copy()
            for j in range(4)] + [bpy.data.objects[f"Bloom{i}"].matrix_world.translation.copy()]

for i in (0, 1, 23):
    first = track(i, 1)
    end = track(i, 97)
    mid = track(i, 36)
    again = track(i, 1)
    assert (first[0]-mid[0]).length < 1e-6
    assert (first[-1]-mid[-1]).length > .001
    for other in (end, again):
        assert max((a-b).length for a,b in zip(first, other)) < 1e-5
    for j in range(4):
        assert abs((mid[j+1]-mid[j]).length - (first[j+1]-first[j]).length) < 1e-5
"""


if __name__ == "__main__":
    unittest.main()
