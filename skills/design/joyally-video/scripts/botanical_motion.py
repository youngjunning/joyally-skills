"""Secondary wind for the editable garden study. Run on a copy with Blender 5.2."""
import argparse
from math import atan2, cos, hypot, isfinite, sin, tau
from pathlib import Path
from random import Random
import re
import sys


def flap(co, phase, *, petal):
    """Two local bend modes. The flower centre and leaf base stay pinned."""
    x, y, z = co
    radius = hypot(x, y)
    pin = .25 if petal else .07
    if radius <= pin:
        return tuple(co)
    # Rotate around the attachment ring. Adjacent lobes see different airflow.
    azimuth = atan2(y, x)
    reach = radius - pin
    angle = phase + (2.4 * reach if not petal else 2 * azimuth + reach)
    bend = (.16 if petal else .21) * min(1, reach / (1 - pin)) * sin(angle)
    distance = pin + reach*cos(bend) - z*sin(bend)
    return x*distance/radius, y*distance/radius, z*cos(bend) + reach*sin(bend)


def response(frame, period, x, offset, *, petal, travel=4.0):
    """A shared gust plus two oscillatory channels with a stable local phase."""
    if period <= 0 or travel <= 0 or not all(map(isfinite, (frame, period, x, offset, travel))):
        raise ValueError("Use finite inputs and positive period and travel")
    phase = tau*((frame % period)/period - x/travel - .035)
    gust = (.5 + .5*sin(phase))**3
    gain = .21 + .66*gust
    wave = (5 if petal else 3)*phase + offset + .26*sin(phase*2)
    return gain*cos(wave), gain*sin(wave)


def flex(obj, x, seed, period, *, petal, start=1):
    """Add local keys to an unrigged, normalized petal disc or individual leaf."""
    if (obj.type != "MESH" or obj.library or obj.data.library or obj.data.shape_keys
            or obj.modifiers or not isinstance(period, int) or period < 2):
        raise ValueError("Use a local, unmodified mesh without existing shape keys")
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    base = obj.shape_key_add(name="Basis", from_mix=False)
    offset = Random(seed).random()*tau
    for i in range(2):
        key = obj.shape_key_add(name=f"Flutter {i+1}", from_mix=False)
        key.slider_min = -1.0
        for source, target in zip(base.data, key.data):
            target.co = flap(source.co, i*tau/4, petal=petal)
        for frame in range(period+1):
            key.value = response(frame, period, x, offset, petal=petal)[i]
            if not key.keyframe_insert(data_path="value", frame=start+frame):
                raise RuntimeError(f"Could not key {obj.name}")


def primary_wind(scene):
    """Rig the original 88 planted stems, 12 cut flowers and 9 shadow casters."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from breeze import bake_breeze
    if "garden_seed" not in scene or "Flower.0" not in scene.objects:
        raise ValueError("Expected garden.blend from blender_garden.py")
    scene.frame_start, scene.frame_end = 1, 96
    scene.render.fps, scene.render.fps_base = 24, 1
    scene.frame_set(1)
    for i in range(100):
        controls = [scene.objects[f"Stem.{i}.{j}"] for j in range(4)]
        strength = controls[1].location.z * (4.4 if i < 88 else 2.2)
        bake_breeze(controls, controls[0].matrix_world.translation.x, i, 96, strength=strength)
    for i in range(9):
        bake_breeze([scene.objects[f"Shade.{i}"]], (i-4)*.68, i, 96, strength=1.45)


def garden_detail(scene):
    """Target only the wind-ready blender_garden.py study."""
    from mathutils import Matrix
    if "garden_seed" not in scene or scene.objects.get("Flower.0") is None:
        raise ValueError("Expected the generated garden study")
    start, end = scene.frame_start, scene.frame_end
    period = end - start + 1
    if period < 2:
        raise ValueError("Need a multi-frame cycle")
    scene.frame_set(start)
    controls = [ob for ob in scene.objects if ob.type == "EMPTY"
                and re.fullmatch(r"Stem\.\d+\.\d+", ob.name)]
    if not controls or any(not c.animation_data or not c.animation_data.action for c in controls):
        raise ValueError("Bake the primary stem wind first")
    count = 0
    for control in sorted(controls, key=lambda ob: ob.name):
        parent = control
        while parent.parent and parent.parent.name.startswith("Stem."):
            parent = parent.parent
        x = parent.matrix_world.translation.x
        for child in control.children:
            if re.fullmatch(r"Flower\.\d+", child.name):
                for petal in child.children:
                    if (petal.name.partition(".")[0] in {"Outer", "Inner"}
                            and petal.type == "MESH"
                            and petal.data.name.partition(".")[0] in {"Corolla", "Daisy"}):
                        flex(petal, x, petal.name, period, petal=True, start=start)
                        count += 1
            elif (child.name.partition(".")[0] == "Leaf" and child.type == "MESH"
                  and child.data.name.partition(".")[0] == "Leaf"):
                flex(child, x, child.name, period, petal=False, start=start)
                count += 1
    if not count:
        raise ValueError("No compatible leaves or petal discs found")
    # Root-pivoted ground cover shares geometry. Do not duplicate every blade.
    grass = 0
    for obj in scene.objects:
        kind = obj.name.partition(".")[0]
        if (kind not in {"Grass", "Hedge"} or obj.type != "MESH"
                or obj.animation_data or obj.constraints or obj.rotation_mode != "XYZ"
                or obj.parent or obj.library or not obj.data.name.startswith("Tuft")):
            continue
        offset = Random(obj.name).random()*tau
        # The tufts have random yaw and some lean. Tilt in world space so
        # opposite-facing clumps still follow the same +X gust.
        previous = obj.rotation_euler.copy()
        rest = previous.to_matrix()
        for frame in range(period+1):
            phase = tau*((frame % period)/period - obj.location.x/4)
            ripple = sin(phase*3 + offset)
            angle = (.5 + .5*sin(phase))**3 * (.8 + .2*ripple) + .13*ripple
            tilt = Matrix.Rotation((.034 if kind == "Hedge" else .115)*angle, 3, "Y")
            previous = (tilt @ rest).to_euler("XYZ", previous)
            obj.rotation_euler = previous
            if not obj.keyframe_insert(data_path="rotation_euler", frame=start+frame):
                raise RuntimeError(f"Could not key {obj.name}")
        grass += 1
    scene.frame_set(start)
    return count, grass


def diffusion(scene, strength):
    """Soft optical diffusion on scene-linear highlights before the display transform."""
    import bpy
    if scene.compositing_node_group is not None:
        raise ValueError("Preserve the existing compositor and integrate the effect manually")
    tree = bpy.data.node_groups.new("Garden diffusion", "CompositorNodeTree")
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    source = tree.nodes.new("CompositorNodeRLayers")
    source.scene = scene
    glow = tree.nodes.new("CompositorNodeGlare")
    glow.location = (320, 0)
    glow.inputs["Type"].default_value = "Fog Glow"
    glow.inputs["Quality"].default_value = "High"
    glow.inputs["Threshold"].default_value = .21
    glow.inputs["Smoothness"].default_value = .17
    glow.inputs["Strength"].default_value = strength
    glow.inputs["Size"].default_value = .72
    glow.inputs["Tint"].default_value = (1, .90, .78, 1)
    balance = tree.nodes.new("CompositorNodeColorBalance")
    balance.location = (640, 0)
    lift = next(socket for socket in balance.inputs if socket.identifier == "Color Lift")
    lift.default_value = (1.030, 1.045, 1.058, 1)
    balance.inputs["Factor"].default_value = strength*.32
    output = tree.nodes.new("NodeGroupOutput")
    output.location = (970, 0)
    tree.links.new(source.outputs["Image"], glow.inputs["Image"])
    tree.links.new(glow.outputs["Image"], balance.inputs["Image"])
    tree.links.new(balance.outputs["Image"], output.inputs["Image"])
    scene.compositing_node_group = tree
    scene.render.use_compositing = True


def main():
    import bpy
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--glow", type=float, default=.68)
    parser.add_argument("--from-static", action="store_true",
                        help="Bake primary wind first on an untouched garden.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not bpy.app.background or not bpy.data.filepath:
        parser.error("Open the garden .blend in a background process")
    dest = args.out.resolve()
    if args.out.is_symlink() or dest.exists() or dest.suffix != ".blend" or not dest.parent.is_dir():
        parser.error("Supply a new .blend path in an existing directory")
    if not 0 <= args.glow <= 1:
        parser.error("Use glow in the range 0 to 1")
    scene = bpy.context.scene
    if args.glow:
        diffusion(scene, args.glow)
    if args.from_static:
        primary_wind(scene)
    print("Local meshes and tufts:", garden_detail(scene))
    scene.render.filepath = "//detail-frames/"
    remap = bool(bpy.utils.blend_paths(packed=False))
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=remap):
        raise RuntimeError("Could not save the study")


if __name__ == "__main__":
    main()
