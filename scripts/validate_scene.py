"""Gate 2: Headless Blender validation of landmark scale, grounding, collider, and packed textures."""

import sys
import bpy
import bmesh


def _has_collision_physics(obj) -> bool:
    """Return True if collider has a Fluid Collision Effector or Rigid Body."""
    for mod in getattr(obj, "modifiers", []):
        if mod.type == "FLUID" and mod.fluid_type == "EFFECTOR":
            effector = getattr(mod, "effector_settings", None)
            if effector is None or getattr(effector, "effector_type", "COLLISION") == "COLLISION":
                return True
    if getattr(obj, "rigid_body", None) is not None:
        return True
    return False


def validate_current_scene() -> list[str]:
    """Validate active Blender scene and return list of errors."""
    errors: list[str] = []

    hero = bpy.data.objects.get("HERO_LANDMARK")
    collider = bpy.data.objects.get("COLLIDER_PROXY")

    if not hero:
        errors.append("Missing object: HERO_LANDMARK")
    elif hero.type != "MESH" or not hero.data or len(hero.data.vertices) == 0:
        errors.append("HERO_LANDMARK must be a non-empty MESH object")
    else:
        if hero.hide_render:
            errors.append("HERO_LANDMARK must have hide_render=False")
        if any(abs(s - 1.0) > 0.01 for s in hero.scale):
            errors.append(f"HERO_LANDMARK scale not applied: {tuple(hero.scale)}")
        if any(abs(r) > 0.01 for r in hero.rotation_euler):
            errors.append(f"HERO_LANDMARK rotation not applied: {tuple(hero.rotation_euler)}")
        if not (9.5 <= hero.dimensions.z <= 10.5):
            errors.append(f"HERO_LANDMARK height must be ~10.0m, got {hero.dimensions.z:.2f}m")

        world_verts = [hero.matrix_world @ v.co for v in hero.data.vertices]
        min_z = min(v.z for v in world_verts)
        if abs(min_z) > 0.15:
            errors.append(f"HERO_LANDMARK base not seated at Z=0 (min_z={min_z:.2f}m)")

        center_x = 0.5 * (min(v.x for v in world_verts) + max(v.x for v in world_verts))
        center_y = 0.5 * (min(v.y for v in world_verts) + max(v.y for v in world_verts))
        if abs(center_x) > 0.5 or abs(center_y) > 0.5:
            errors.append(f"HERO_LANDMARK not centered at X=0,Y=0 (center=({center_x:.2f}, {center_y:.2f}))")

    if not collider:
        errors.append("Missing object: COLLIDER_PROXY")
    elif collider.type != "MESH" or not collider.data or len(collider.data.vertices) == 0:
        errors.append("COLLIDER_PROXY must be a non-empty MESH object")
    else:
        if not collider.hide_render:
            errors.append("COLLIDER_PROXY must have hide_render=True")
        if any(abs(s - 1.0) > 0.01 for s in collider.scale):
            errors.append(f"COLLIDER_PROXY scale not applied: {tuple(collider.scale)}")
        if not _has_collision_physics(collider):
            errors.append("COLLIDER_PROXY missing Fluid Effector (Collision) modifier or Rigid Body physics")

        bm = bmesh.new()
        try:
            bm.from_mesh(collider.data)
            non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
        finally:
            bm.free()
        if non_manifold > 0:
            errors.append(f"COLLIDER_PROXY has {non_manifold} non-manifold edges (liquid will leak)")

    unpacked = [
        img.name
        for img in bpy.data.images
        if img.source in {"FILE", "SEQUENCE", "MOVIE"}
        and img.name not in {"Render Result", "Viewer Node"}
        and getattr(img, "filepath", "")
        and not img.packed_file
    ]
    if unpacked:
        errors.append(f"Unpacked external textures (will render pink in cloud): {unpacked}")

    return errors


def main() -> int:
    errors = validate_current_scene()
    if errors:
        print("GATE 2 FAILED:\n - " + "\n - ".join(errors))
        return 1
    print("GATE 2 PASSED: Landmark scale, watertight collider, and packed textures verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
