"""Add two editable one-way camera moves to the animated Blender garden."""
import argparse
from pathlib import Path
import sys


def progress(u):
    """Minimum-jerk displacement with zero endpoint speed and acceleration."""
    if not 0 <= u <= 1:
        raise ValueError("Expected normalized shot time")
    return u**3 * (10 + u * (6*u - 15))


def moving_camera(scene, source, *, sideways, advance, lift, reframe):
    from mathutils import Vector
    if (source.type != "CAMERA" or source.parent or source.library or source.constraints
            or source.animation_data or source.data.animation_data or source.rotation_mode != "XYZ"):
        raise ValueError("Expected an unrigged garden camera")
    name = source.name + ".Move"
    if name in scene.objects:
        raise ValueError(f"Camera already exists: {name}")
    camera = source.copy()
    camera.data = source.data.copy()
    camera.name = name
    scene.collection.objects.link(camera)
    origin = source.location.copy()
    basis = source.rotation_euler.to_matrix()
    forward = basis @ Vector((0, 0, -1))
    right = basis @ Vector((1, 0, 0))
    up = Vector((0, 0, 1))
    # Hold a fixed composition anchor near the bloom. Only focus follows the wind.
    flower = scene.objects["Flower.0"].matrix_world.translation
    depth = (flower-origin).dot(forward)
    if not 0 < advance < depth:
        raise ValueError("Camera travel must stop before the flower")
    anchor = origin + forward*depth
    for frame in range(scene.frame_start, scene.frame_end+1):
        u = progress((frame-scene.frame_start)/(scene.frame_end-scene.frame_start))
        camera.location = (origin + (forward*advance + right*sideways)*u
                           + up*(lift*u*(2-u)))
        target = anchor.lerp(flower, reframe*u)
        camera.rotation_euler = (target-camera.location).to_track_quat("-Z", "Y").to_euler(
            "XYZ", camera.rotation_euler)
        for prop in ("location", "rotation_euler"):
            if not camera.keyframe_insert(data_path=prop, frame=frame):
                raise RuntimeError(f"Could not animate {name}")
    return camera


def add_moves(scene):
    import bpy
    if ("garden_seed" not in scene or scene.frame_end <= scene.frame_start
            or any(name not in scene.objects for name in ("Flower.0", "Portrait", "Street"))
            or any(name+".Move" in bpy.data.objects for name in ("Street", "Portrait"))):
        raise ValueError("Expected the generated garden with two static cameras")
    scene.frame_set(scene.frame_start)
    street = moving_camera(scene, scene.objects["Street"], sideways=-.60, advance=.25,
                           lift=.06, reframe=.15)
    moving_camera(scene, scene.objects["Portrait"], sideways=.24, advance=1.15,
                  lift=-.095, reframe=.86)
    scene.camera = street
    scene.frame_set(scene.frame_start)


def main():
    import bpy
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    dest = args.out.resolve()
    if not bpy.app.background or not bpy.data.filepath:
        parser.error("Use a background process with an input .blend")
    if args.out.is_symlink() or dest.exists() or dest.suffix != ".blend" or not dest.parent.is_dir():
        parser.error("Supply a new .blend path in an existing directory")
    add_moves(bpy.context.scene)
    bpy.context.scene.render.filepath = "//moving-frames/"
    remap = bool(bpy.utils.blend_paths(packed=False))
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=remap):
        raise RuntimeError("Could not save the camera study")


if __name__ == "__main__":
    main()
