"""Build Phase 3 master Blender templates: master_fluid_v1.blend and master_balls_v1.blend.

Run via Portable Blender 5.3.1:
    & "$HOME\\Apps\\blender-5.3.1-windows-x64\\blender.exe" --factory-startup --background --python-exit-code 1 --python scripts\\build_templates.py
"""

import math
import pathlib
import random
import bpy

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "assets" / "templates"


def _srgb_hex_to_linear_rgba(hex_code: str) -> tuple[float, float, float, float]:
    """Convert an sRGB hex color string like '#2B140A' to Blender linear RGBA."""
    hex_str = hex_code.lstrip("#")
    channels = [int(hex_str[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return (linear[0], linear[1], linear[2], 1.0)


def _new_material(name: str, fake_user: bool = True):
    """Create a material and return (material, Principled BSDF node)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_fake_user = fake_user
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return mat, bsdf


def _setup_cameras_and_ground(scene):
    """Create GROUND_FLOOR at Z=0, CAM_TARGET at (0,0,5.2), CAM_VERTICAL, and CAM_HORIZONTAL."""
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "GROUND_FLOOR"
    mat_floor, bsdf_floor = _new_material("MAT_GROUND", fake_user=False)
    bsdf_floor.inputs["Base Color"].default_value = _srgb_hex_to_linear_rgba("#1E2126")
    bsdf_floor.inputs["Roughness"].default_value = 0.55
    floor.data.materials.append(mat_floor)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 0.0, 5.2))
    target = bpy.context.active_object
    target.name = "CAM_TARGET"

    cameras = [
        ("CAM_VERTICAL", (0.0, -39.0, 9.5), 34.0),
        ("CAM_HORIZONTAL", (0.0, -30.0, 8.5), 32.0),
    ]
    for cam_name, loc, lens in cameras:
        bpy.ops.object.camera_add(location=loc)
        cam = bpy.context.active_object
        cam.name = cam_name
        cam.data.lens = lens
        cam.data.clip_end = 500.0
        track = cam.constraints.new(type="TRACK_TO")
        track.target = target
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Y"

    scene.camera = bpy.data.objects["CAM_VERTICAL"]
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 450
    return floor


def _create_fluid_materials():
    """Create MAT_CHOCOLATE, MAT_MUD, and MAT_WATER with Fake User enabled."""
    mat_choc, bsdf_choc = _new_material("MAT_CHOCOLATE", fake_user=True)
    bsdf_choc.inputs["Base Color"].default_value = _srgb_hex_to_linear_rgba("#2B140A")
    bsdf_choc.inputs["Roughness"].default_value = 0.12
    bsdf_choc.inputs["Coat Weight"].default_value = 0.8
    bsdf_choc.inputs["Subsurface Weight"].default_value = 0.15

    mat_mud, bsdf_mud = _new_material("MAT_MUD", fake_user=True)
    bsdf_mud.inputs["Base Color"].default_value = _srgb_hex_to_linear_rgba("#3A2A1D")
    bsdf_mud.inputs["Roughness"].default_value = 0.35
    nt_mud = mat_mud.node_tree
    noise = nt_mud.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt_mud.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.05
    nt_mud.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt_mud.links.new(bump.outputs["Normal"], bsdf_mud.inputs["Normal"])

    mat_water, bsdf_water = _new_material("MAT_WATER", fake_user=True)
    bsdf_water.inputs["Base Color"].default_value = (0.88, 0.97, 1.0, 1.0)
    bsdf_water.inputs["Transmission Weight"].default_value = 1.0
    bsdf_water.inputs["IOR"].default_value = 1.333
    bsdf_water.inputs["Roughness"].default_value = 0.02

    return mat_choc


def build_master_fluid(output_path: pathlib.Path):
    """Create master_fluid_v1.blend with domain, inflow, floor effector, cameras, and materials."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    floor = _setup_cameras_and_ground(scene)

    floor_eff = floor.modifiers.new(name="Fluid", type="FLUID")
    floor_eff.fluid_type = "EFFECTOR"
    floor_eff.effector_settings.effector_type = "COLLISION"

    # 24m x 24m x 15m domain centered at Z=7.5m; open side borders prevent invisible wall splashes
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 7.5))
    domain = bpy.context.active_object
    domain.name = "FLUID_DOMAIN"
    domain.scale = (24.0, 24.0, 15.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.shade_smooth()

    dom_mod = domain.modifiers.new(name="Fluid", type="FLUID")
    dom_mod.fluid_type = "DOMAIN"
    ds = dom_mod.domain_settings
    ds.domain_type = "LIQUID"
    ds.resolution_max = 128
    ds.cache_type = "MODULAR"
    ds.cache_directory = "/workspace/cache_fluid"
    ds.cache_data_format = "OPENVDB"
    ds.cache_frame_start = 1
    ds.cache_frame_end = 450
    ds.use_mesh = True
    ds.use_collision_border_front = False
    ds.use_collision_border_back = False
    ds.use_collision_border_left = False
    ds.use_collision_border_right = False
    ds.use_collision_border_top = False
    ds.use_collision_border_bottom = True

    mat_default = _create_fluid_materials()
    domain.data.materials.append(mat_default)

    # Inflow emitter sphere at Z=12.6m with downward initial velocity for immediate pour
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(0.0, 0.0, 12.6))
    inflow = bpy.context.active_object
    inflow.name = "FLUID_INFLOW"
    inflow.hide_render = True
    flow_mod = inflow.modifiers.new(name="Fluid", type="FLUID")
    flow_mod.fluid_type = "FLOW"
    fs = flow_mod.flow_settings
    fs.flow_type = "LIQUID"
    fs.flow_behavior = "INFLOW"
    fs.use_inflow = True
    fs.use_initial_velocity = True
    fs.velocity_coord = (0.0, 0.0, -4.0)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output_path))
    print(f"[TEMPLATE] Saved {output_path}")


def build_master_balls(output_path: pathlib.Path):
    """Create master_balls_v1.blend with passive floor and 400 glossy gold/glass spheres."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    floor = _setup_cameras_and_ground(scene)

    bpy.ops.rigidbody.world_add()
    scene.rigidbody_world.point_cache.frame_start = 1
    scene.rigidbody_world.point_cache.frame_end = 450

    with bpy.context.temp_override(active_object=floor, object=floor, selected_objects=[floor]):
        bpy.ops.rigidbody.object_add(type="PASSIVE")
    floor.rigid_body.collision_shape = "BOX"
    floor.rigid_body.restitution = 0.55
    floor.rigid_body.friction = 0.35

    mat_gold, bsdf_gold = _new_material("MAT_GOLD_BALL", fake_user=True)
    bsdf_gold.inputs["Base Color"].default_value = (1.0, 0.766, 0.336, 1.0)
    bsdf_gold.inputs["Metallic"].default_value = 1.0
    bsdf_gold.inputs["Roughness"].default_value = 0.12

    mat_glass, bsdf_glass = _new_material("MAT_GLASS_BALL", fake_user=True)
    bsdf_glass.inputs["Base Color"].default_value = (0.92, 0.97, 1.0, 1.0)
    bsdf_glass.inputs["Transmission Weight"].default_value = 1.0
    bsdf_glass.inputs["IOR"].default_value = 1.5
    bsdf_glass.inputs["Roughness"].default_value = 0.04

    balls_col = bpy.data.collections.new("BALL_POOL")
    scene.collection.children.link(balls_col)

    rng = random.Random(42)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.22, location=(0.0, 0.0, 12.0))
    proto = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    proto_mesh = proto.data
    proto_mesh.materials.append(mat_gold)
    bpy.data.objects.remove(proto, do_unlink=True)

    # Create 400 spheres stacked in a jittered funnel column above (0, 0) sharing one mesh datablock
    for idx in range(400):
        layer = idx // 16
        slot = idx % 16
        angle = (slot / 16.0) * 2.0 * math.pi + layer * 0.37
        radial = 0.35 + (slot % 4) * 0.65 + rng.uniform(-0.12, 0.12)
        x = radial * math.cos(angle)
        y = radial * math.sin(angle)
        z = 11.5 + layer * 0.55 + rng.uniform(-0.08, 0.08)

        ball = bpy.data.objects.new(f"SPHERE_{idx:03d}", proto_mesh)
        ball.location = (x, y, z)
        ball.material_slots[0].link = "OBJECT"
        ball.material_slots[0].material = mat_gold if idx % 2 == 0 else mat_glass
        balls_col.objects.link(ball)
        scene.rigidbody_world.collection.objects.link(ball)
        with bpy.context.temp_override(active_object=ball, object=ball, selected_objects=[ball]):
            bpy.ops.rigidbody.object_add(type="ACTIVE")
        ball.rigid_body.collision_shape = "SPHERE"
        ball.rigid_body.mass = 1.5
        ball.rigid_body.restitution = 0.65
        ball.rigid_body.friction = 0.2

    output_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output_path))
    print(f"[TEMPLATE] Saved {output_path}")


def main():
    build_master_fluid(TEMPLATES_DIR / "master_fluid_v1.blend")
    build_master_balls(TEMPLATES_DIR / "master_balls_v1.blend")


if __name__ == "__main__":
    main()
