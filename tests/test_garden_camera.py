"""Camera motion checks, including an optional fresh Blender process."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/design/joyally-video/scripts"
sys.path.insert(0, str(SCRIPTS))
from garden_camera import progress

BLENDER = os.environ.get("BLENDER") or shutil.which("blender")


class CameraTests(unittest.TestCase):
    def test_travel(self):
        path = [progress(i/95) for i in range(96)]
        self.assertEqual((path[0], path[-1]), (0, 1))
        self.assertTrue(all(a < b for a, b in zip(path, path[1:])))
        self.assertLess(path[1], .00002)
        for a, b in zip(path, reversed(path)):
            self.assertAlmostEqual(a+b, 1)
        for u in (-.1, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                progress(u)

    @unittest.skipUnless(BLENDER, "Set BLENDER for the camera round trip")
    def test_cameras(self):
        with TemporaryDirectory() as tmp:
            base = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1"]
            source = str(Path(tmp) / "source.blend")
            dest = str(Path(tmp) / "shot.blend")
            subprocess.run(base + ["--python-expr", SETUP + f"\nbpy.ops.wm.save_as_mainfile(filepath={source!r})"],
                           check=True)
            create = base + [source, "-P", str(SCRIPTS / "garden_camera.py"), "--", "--out", dest]
            subprocess.run(create, check=True)
            self.assertNotEqual(subprocess.run(create, capture_output=True).returncode, 0)
            subprocess.run(base + [dest, "--python-expr", CHECK], check=True)


SETUP = """
import bpy
s = bpy.context.scene
s['garden_seed'] = 27
s.frame_start, s.frame_end = 12, 107
flower = bpy.data.objects.new("Flower.0", None)
s.collection.objects.link(flower)
for name, distance in (("Street", 5), ("Portrait", 3)):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    s.collection.objects.link(c)
    c.location = (0, -distance, 1)
    c.rotation_euler = (-c.location).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.focus_object = flower
"""

CHECK = """
import bpy
s = bpy.context.scene
assert s.camera.name == 'Street.Move'
for name in ("Street", "Portrait"):
    original, move = s.objects[name], s.objects[name+".Move"]
    assert not original.animation_data and move.data != original.data
    assert move.data.lens == original.data.lens
    assert move.data.dof.focus_object == s.objects['Flower.0']
    def read(frame):
        s.frame_set(frame)
        return move.matrix_world.copy()
    start = read(12)
    assert max(abs(a-b) for x,y in zip(start,original.matrix_world) for a,b in zip(x,y)) < 1e-5
    end, mid = read(107), read(60)
    assert (start.translation-end.translation).length > .5
    assert start.translation.y < mid.translation.y < end.translation.y
    assert end == read(107)
"""
