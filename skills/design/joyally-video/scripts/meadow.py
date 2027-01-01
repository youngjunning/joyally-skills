"""Generate a standalone motion study in a new output directory (Blender background)."""
import argparse
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from breeze import bake_breeze


def object_at(name, mesh, location, parent=None):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def pigment(name, color):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.68
    mat.diffuse_color = (*color, 1)
    if name in {"Leaf", "Petal"}:
        coords = nodes.new("ShaderNodeTexCoord")
        xyz = nodes.new("ShaderNodeSeparateXYZ")
        gradient = nodes.new("ShaderNodeValToRGB")
        gradient.color_ramp.elements[0].color = (*(v*.12 for v in color), 1)
        gradient.color_ramp.elements[1].color = (*color, 1)
        links.new(coords.outputs["Generated"], xyz.inputs[0])
        links.new(xyz.outputs["X"], gradient.inputs[0])
        links.new(gradient.outputs[0], shader.inputs["Base Color"])
    return mat


def surface(name, color, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(pigment(name, color))
    return mesh


def blade(name, color, width, bend):
    # A cupped strip with tapered ends and raised edges.
    vertices, faces = [], []
    for row in range(13):
        t = row / 12
        w = width * (0.025 + sin(pi * t ** 1.45) ** 0.65)
        for column in range(5):
            v = (column - 2) / 2
            vertices.append((t, w * v, bend * t * t + 0.26 * w * v * v + 0.04 * sin(5*t)))
            if row and column:
                n = len(vertices) - 1
                faces.append((n - 6, n - 1, n, n - 5))
    return surface(name, color, vertices, faces)


def assets():
    rings = [(cos(i*tau/10), sin(i*tau/10)) for i in range(10)]
    stem = surface("Stalk", (.07, .19, .025),
                   [(x, y, z) for z in (-.01, 1.01) for x, y in rings],
                   [(i, (i+1)%10, (i+1)%10+10, i+10) for i in range(10)])
    leaf = blade("Leaf", (.055, .225, .049), .095, -.42)
    petals = [blade("Petal", c, .135, .20) for c in (
        (.09, .18, .96), (.23, .30, .99), (.96, .87, .78))]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
    core = bpy.context.object
    core.data.materials.append(pigment("Pollen", (1.0, .39, .008)))
    pollen = core.data
    bpy.data.objects.remove(core, do_unlink=True)
    return stem, leaf, petals, pollen


def flower(index, origin, size, white, meshes, period):
    rng = Random(index)
    stem, leaf, petals, pollen = meshes
    joints = []
    length = size / 4
    for i in range(4):
        joint = object_at(f"Reed{index}.{i}", None, (0, 0, length) if i else origin,
                          joints[-1] if i else None)
        joint.empty_display_size = .025
        joint.rotation_euler = (rng.uniform(-.13, .13), rng.uniform(-.18, .18), 0)
        joints.append(joint)
        stalk = object_at("Stem", stem, (0, 0, 0), joint)
        stalk.scale = (.006*size, .006*size, length)
        if i < 3:
            for side in (0, pi):
                blade_obj = object_at("Blade", leaf, (0, 0, length*.65), joint)
                blade_obj.rotation_euler = (rng.uniform(-.75, .75), rng.uniform(-1.2, -.2), index+i*2.4+side)
                blade_obj.scale *= size * rng.uniform(.24, .52)
    head = object_at(f"Bloom{index}", None, (0, 0, length), joints[-1])
    head.rotation_euler = (rng.uniform(.45, 1.3), rng.uniform(-.65, .65), 0)
    head.empty_display_size = .02
    radius = size * (.085 if white else .132)
    for i in range(22):
        petal = object_at("Ray", petals[2 if white else rng.randrange(2)], (0, 0, 0), head)
        petal.rotation_euler = (rng.uniform(-.36, .36), rng.uniform(-.23, .2), tau*i/22)
        petal.scale *= radius * rng.uniform(.81, 1.1)
    for i in range(40):
        r = .25 * (i / 40)**.5
        dot = object_at("Floret", pollen, radius * Vector((
            r*cos(i*2.4), r*sin(i*2.4), .106-r*r)), head)
        dot.scale *= .052 * radius
    bake_breeze(joints, origin[0], index, period, strength=1.15*size)


def build(out, period, seed):
    # The caller must start a fresh factory process. Never save over its input.
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Run with --background --factory-startup and no input file")
    out.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 768, 432
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, period
    scene.render.filepath = "//frames/"
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (.105, .16, .31)
    rng = Random(seed)
    meshes = assets()
    for i in range(48):
        x, y = rng.uniform(-1.8, 1.8), rng.uniform(-.1, 1.9)
        height = rng.uniform(.36, .9) + .15*y
        if i == 0:
            x, y, height = -.34, -.42, .92
        flower(i, (x, y, 0), height, i % 3 == 1, meshes, period)
    backdrop = surface("Hedge", (.003, .012, .007),
                       [(-8, 3, -4), (8, 3, -4), (8, 3, 6), (-8, 3, 6)], [(0, 1, 2, 3)])
    object_at("Hedge", backdrop, (0, 0, 0))
    # Distant foliage breaks up the silhouette through the shallow focus plane.
    background = Random(seed)
    for _ in range(380):
        leaf = object_at("Thicket", meshes[1], (
            background.uniform(-2.4, 2.4), background.uniform(2, 2.9),
            background.uniform(.05, 1.55)))
        leaf.rotation_euler = (background.uniform(-1, 1), background.uniform(-1, 1),
                               background.uniform(0, tau))
        leaf.scale = (.42, .96, .3)
    sun = bpy.data.lights.new("Late afternoon", "SUN")
    sun.energy, sun.angle, sun.color = 8, .085, (1, .86, .67)
    light = object_at("Sun", sun, (0, 0, 4))
    light.rotation_euler = (.65, -.75, 0)
    # Out-of-shot leaves cast broken shadows, with a small gap for the focal bloom.
    direction = light.rotation_euler.to_matrix() @ Vector((0, 0, 1))
    for i in range(8):
        x = rng.uniform(-1.6, 1.6)
        branch = object_at("Canopy", None, Vector((x, .4, .9)) + 2.4*direction)
        for _ in range(30):
            dx, dy = rng.uniform(-.7, .7), rng.uniform(-1.4, 1.4)
            if (x+dx+.22)**2 + (dy+.82)**2 < .32:
                continue
            shade = object_at("Shade", meshes[1], (dx, dy, rng.uniform(-.2, .2)), branch)
            shade.rotation_euler.z = rng.uniform(0, tau)
            shade.scale = (.43, 1.5, .2)
        bake_breeze([branch], x, i, period, strength=.7)
    camera = object_at("Camera", bpy.data.cameras.new("Lens"), (0, -3.55, 1.38))
    scene.camera = camera
    camera.rotation_euler = (Vector((0, 0, .81)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 62
    camera.data.dof.use_dof = True
    camera.data.dof.focus_object = bpy.data.objects["Bloom0"]
    camera.data.dof.aperture_fstop = 1.5
    scene.frame_set(1)
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(out / "meadow.blend")):
        raise RuntimeError("Failed to save the study")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--frames", type=int, default=96)
    parser.add_argument("--seed", type=int, default=27)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.frames < 2:
        parser.error("Use at least two frames")
    build(args.out.resolve(), args.frames, args.seed)
