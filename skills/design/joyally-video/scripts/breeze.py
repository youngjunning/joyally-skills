"""Loopable local bend tracks for new, upright Blender control chains."""
from math import sin, tau, isfinite
from random import Random


def angles(frame, period, x, depth, variation, strength=1.0, travel=4.0):
    """Local Y rotation in radians. x and travel share scene units, wind runs along +X."""
    if period <= 0 or travel <= 0 or not all(map(isfinite, (
        frame, period, x, depth, variation, strength, travel
    ))):
        raise ValueError("Use finite inputs and positive period and travel")
    # Same gust crosses the set. Higher nodes trail their parent and flex more.
    phase = tau * ((frame % period) / period - x / travel - 0.035 * depth)
    gust = (0.5 + 0.5 * sin(phase)) ** 3
    flutter = sin(5 * phase + variation) + 0.45 * sin(8 * phase - variation)
    return strength * (0.55 + depth) * (
        0.095 * gust + 0.019 * sin(2 * phase - 0.6) + 0.009 * flutter
    )


def bake_breeze(nodes, x, seed, period, *, start=1, strength=1.0, travel=4.0):
    """Key unanimated helper objects only. Export start through start + period - 1."""
    if not nodes or not isinstance(period, int) or period < 2:
        raise ValueError("Supply controls and an integer loop length of at least two frames")
    if len(set(nodes)) != len(nodes) or any(
        obj.type != "EMPTY" or obj.rotation_mode != "XYZ" or obj.animation_data
        or obj.constraints or obj.library for obj in nodes
    ):
        raise ValueError("Use distinct local XYZ empties without animation or constraints")
    rng = Random(seed)
    offset = tau * rng.random()
    gain = strength * rng.uniform(0.82, 1.16) / len(nodes)
    for i, obj in enumerate(nodes):
        depth = (i + 1) / len(nodes)
        rest = obj.rotation_euler.y
        for frame in range(period + 1):
            obj.rotation_euler.y = rest + angles(frame, period, x, depth, offset, gain, travel)
            if not obj.keyframe_insert(data_path="rotation_euler", index=1, frame=start + frame):
                raise RuntimeError(f"Could not key {obj.name}")
