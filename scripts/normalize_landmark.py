"""Normalize a downloaded CC0 landmark into a Gate 2-compliant .blend file.

Example:
    & "$HOME\\Apps\\blender-5.3.1-windows-x64\\blender.exe" --factory-startup --background --python-exit-code 1 --python scripts\\normalize_landmark.py -- --input Downloads\\colosseum.glb --output assets\\landmarks\\colosseum_cc0.blend
"""

import argparse
import pathlib
import sys
import bpy

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import validate_scene


def parse_args(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Normalize a 3D landmark for the physics pipeline.")
    parser.add_argument("--input", required=True, help="Source .blend, .glb, .gltf, .fbx, or .obj file")
    parser.add_argument("--output", required=True, help="Destination standardized .blend path")
    parser.add_argument("--target-height", type=float, default=10.0, help="Uniform target height in meters")
    parser.add_argument("--voxel-size", type=float, default=0.12, help="Remesh voxel size for watertight collider")
    return parser.parse_args(argv)


def _import_source(source_path: pathlib.Path):
    ext = source_path.suffix.lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(source_path))
    elif ext in {".glb", ".gltf"}:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(source_path))
    elif ext == ".fbx":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=str(source_path))
    elif ext == ".obj":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.obj_import(filepath=str(source_path))
    else:
        raise ValueError(f"Unsupported landmark format '{ext}'. Use .blend, .glb, .gltf, .fbx, or .obj.")


def normalize(source_path: pathlib.Path, output_path: pathlib.Path, target_height: float = 10.0, voxel_size: float = 0.12):
    if not source_path.is_file():
        raise FileNotFoundError(f"Source model not found: {source_path}")

    _import_source(source_path)

    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH" and len(obj.data.vertices) > 0]
    if not meshes:
        raise RuntimeError(f"No mesh geometry found in {source_path}")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.hide_set(False)
        obj.hide_render = False
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()

    hero = bpy.context.view_layer.objects.active
    hero.name = "HERO_LANDMARK"
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")

    # Remove non-mesh objects (cameras/lights/empties imported with source file)
    for obj in list(bpy.context.scene.objects):
        if obj != hero:
            bpy.data.objects.remove(obj, do_unlink=True)

    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    height = hero.dimensions.z
    if height <= 0:
        raise RuntimeError("Landmark has zero height.")

    scale_factor = target_height / height
    hero.scale = (scale_factor, scale_factor, scale_factor)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # Seat min Z at 0 and center X/Y bounding box at (0, 0)
    verts_world = [hero.matrix_world @ v.co for v in hero.data.vertices]
    cx = 0.5 * (min(v.x for v in verts_world) + max(v.x for v in verts_world))
    cy = 0.5 * (min(v.y for v in verts_world) + max(v.y for v in verts_world))
    min_z = min(v.z for v in verts_world)
    hero.location = (-cx, -cy, -min_z)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Build watertight COLLIDER_PROXY: Solidify thin shells first, then Voxel Remesh into a single manifold skin
    collider = hero.copy()
    collider.data = hero.data.copy()
    collider.name = "COLLIDER_PROXY"
    collider.data.materials.clear()
    bpy.context.scene.collection.objects.link(collider)

    bpy.ops.object.select_all(action="DESELECT")
    collider.select_set(True)
    bpy.context.view_layer.objects.active = collider

    solidify = collider.modifiers.new(name="Solidify", type="SOLIDIFY")
    solidify.thickness = 0.15
    solidify.offset = 0.0
    bpy.ops.object.modifier_apply(modifier=solidify.name)

    remesh = collider.modifiers.new(name="Remesh", type="REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = voxel_size
    bpy.ops.object.modifier_apply(modifier=remesh.name)

    collider.hide_render = True
    eff = collider.modifiers.new(name="Fluid", type="FLUID")
    eff.fluid_type = "EFFECTOR"
    eff.effector_settings.effector_type = "COLLISION"

    bpy.ops.file.pack_all()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output_path))
    print(f"[NORMALIZE] Saved {output_path}")

    errors = validate_scene.validate_current_scene()
    if errors:
        raise RuntimeError("Gate 2 failed after normalization:\n - " + "\n - ".join(errors))
    print("[NORMALIZE] Gate 2 PASSED.")


def main():
    args = parse_args()
    normalize(pathlib.Path(args.input), pathlib.Path(args.output), args.target_height, args.voxel_size)


if __name__ == "__main__":
    main()
