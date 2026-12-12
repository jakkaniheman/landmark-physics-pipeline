"""Headless Blender Cycles render script for cloud GPU execution."""

import argparse
import os
import sys
import bpy


def parse_args(argv=None):
    """Parse CLI arguments passed after `--` to Blender."""
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Headless landmark physics render job.")
    parser.add_argument("--landmark", required=True)
    parser.add_argument("--hdri", required=True)
    parser.add_argument("--material", default="MAT_CHOCOLATE")
    parser.add_argument("--camera", default="CAM_VERTICAL")
    parser.add_argument("--res_div", type=int, default=160)
    parser.add_argument("--frame_start", type=int, default=1)
    parser.add_argument("--frame_end", type=int, default=450)
    parser.add_argument("--samples", type=int, default=128)
    parser.add_argument("--cache_dir", default=os.environ.get("FLUID_CACHE_DIR", "/workspace/cache_fluid"))
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)

    if args.frame_end < args.frame_start:
        raise ValueError(f"frame_end ({args.frame_end}) must be >= frame_start ({args.frame_start})")
    if args.res_div <= 0:
        raise ValueError(f"res_div must be positive, got {args.res_div}")
    if args.samples <= 0:
        raise ValueError(f"samples must be positive, got {args.samples}")
    return args


def activate_gpu(scene):
    """Enable Cycles with NVIDIA OPTIX or CUDA GPU; fail fast if unavailable."""
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for device_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = device_type
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == device_type]
            if gpus:
                for device in prefs.devices:
                    device.use = device.type == device_type
                scene.cycles.device = "GPU"
                print(f"[GPU] Activated Cycles {device_type} on {len(gpus)} GPU(s)", flush=True)
                return
        except Exception as exc:
            print(f"[GPU] {device_type} unavailable: {exc}", flush=True)
    raise RuntimeError("No NVIDIA OPTIX/CUDA GPU detected. Aborting to prevent slow CPU billing.")


def append_landmark(scene, blend_path):
    """Append HERO_LANDMARK and COLLIDER_PROXY from a standardized .blend file."""
    if not os.path.isfile(blend_path):
        raise FileNotFoundError(f"Landmark blend file not found: {blend_path}")

    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in ("HERO_LANDMARK", "COLLIDER_PROXY")]

    linked_names = set()
    for obj in data_to.objects:
        if obj is None:
            continue
        if obj.name not in scene.collection.objects:
            scene.collection.objects.link(obj)
        linked_names.add(obj.name)

        # Ensure rigid-body templates that use a dedicated collection also collide with COLLIDER_PROXY.
        rb_world = getattr(scene, "rigidbody_world", None)
        if rb_world and rb_world.collection and getattr(obj, "rigid_body", None):
            if obj.name not in rb_world.collection.objects:
                rb_world.collection.objects.link(obj)

    if "HERO_LANDMARK" not in linked_names:
        raise RuntimeError(f"HERO_LANDMARK object not found in {blend_path}")
    if "COLLIDER_PROXY" not in linked_names:
        print(f"[WARN] COLLIDER_PROXY not found in {blend_path}; simulation may pass through hero mesh.", flush=True)


def setup_hdri(scene, hdri_path):
    """Load an EXR/HDR environment texture into the active world shader tree."""
    if not os.path.isfile(hdri_path):
        raise FileNotFoundError(f"HDRI file not found: {hdri_path}")

    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    if world.node_tree is None and hasattr(world, "use_nodes"):
        world.use_nodes = True

    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    env.image = bpy.data.images.load(hdri_path)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _get_fluid_domain_modifier(domain):
    """Return the Fluid Domain modifier on `domain`, or None."""
    mod = domain.modifiers.get("Fluid")
    if mod and mod.type == "FLUID" and mod.fluid_type == "DOMAIN":
        return mod
    for candidate in domain.modifiers:
        if candidate.type == "FLUID" and candidate.fluid_type == "DOMAIN":
            return candidate
    return None


def _set_fluid_bool(ds, attr: str, target: bool) -> None:
    """Set a FluidDomainSettings boolean safely (guards Blender's toggle-on-set particle flags)."""
    if bool(getattr(ds, attr, False)) != bool(target):
        setattr(ds, attr, bool(target))
    if bool(getattr(ds, attr, False)) != bool(target):
        setattr(ds, attr, bool(target))


def configure_physics(domain, mat_name, res_div, f_start, f_end, cache_dir=None):
    """Configure fluid viscosity, material, modular cache, and bake simulation."""
    mod = _get_fluid_domain_modifier(domain)
    if not mod:
        raise RuntimeError(f"Object '{domain.name}' has no Fluid Domain modifier.")

    ds = mod.domain_settings
    ds.resolution_max = res_div
    ds.cache_type = "MODULAR"
    ds.cache_directory = cache_dir or os.environ.get("FLUID_CACHE_DIR", "/workspace/cache_fluid")
    os.makedirs(ds.cache_directory, exist_ok=True)
    ds.cache_frame_start = f_start
    ds.cache_frame_end = f_end
    _set_fluid_bool(ds, "use_mesh", True)

    if mat_name == "MAT_CHOCOLATE":
        _set_fluid_bool(ds, "use_viscosity", True)
        ds.viscosity_value = 0.0012
        _set_fluid_bool(ds, "use_foam_particles", False)
        _set_fluid_bool(ds, "use_spray_particles", False)
        _set_fluid_bool(ds, "use_bubble_particles", False)
    elif mat_name == "MAT_MUD":
        _set_fluid_bool(ds, "use_viscosity", True)
        ds.viscosity_value = 0.004
        _set_fluid_bool(ds, "use_foam_particles", False)
        _set_fluid_bool(ds, "use_spray_particles", False)
        _set_fluid_bool(ds, "use_bubble_particles", False)
    elif mat_name == "MAT_WATER":
        _set_fluid_bool(ds, "use_viscosity", False)
        _set_fluid_bool(ds, "use_foam_particles", True)
        _set_fluid_bool(ds, "use_spray_particles", True)
    else:
        print(f"[PHYSICS] Using template defaults for custom material '{mat_name}'", flush=True)

    mat = bpy.data.materials.get(mat_name)
    if not mat:
        raise ValueError(f"Material '{mat_name}' not found in template.")
    domain.data.materials.clear()
    domain.data.materials.append(mat)

    bpy.context.view_layer.objects.active = domain
    domain.select_set(True)

    # MODULAR cache mode requires granular bake operators rather than fluid.bake_all().
    with bpy.context.temp_override(active_object=domain, object=domain):
        print(f"[BAKE] Baking fluid data (res_div={res_div}, frames={f_start}-{f_end})...", flush=True)
        bpy.ops.fluid.bake_data()

        if any((
            getattr(ds, "use_foam_particles", False),
            getattr(ds, "use_spray_particles", False),
            getattr(ds, "use_bubble_particles", False),
        )):
            print("[BAKE] Baking secondary fluid particles...", flush=True)
            bpy.ops.fluid.bake_particles()

        print("[BAKE] Baking fluid mesh...", flush=True)
        bpy.ops.fluid.bake_mesh()


def configure_video_output(scene, output_path):
    """Configure MPEG4/H264 video output across Blender 4.x and 5.x+."""
    out_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(out_dir, exist_ok=True)
    scene.render.filepath = output_path

    # Blender 5.0+ replaced image_settings.file_format='FFMPEG' with media_type='VIDEO'.
    if bpy.app.version >= (5, 0, 0):
        scene.render.image_settings.media_type = "VIDEO"
    else:
        scene.render.image_settings.file_format = "FFMPEG"

    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"


def ensure_rigid_body_collider(scene):
    """Ensure COLLIDER_PROXY participates as a passive MESH rigid body in ball/domino renders."""
    collider = bpy.data.objects.get("COLLIDER_PROXY") or bpy.data.objects.get("HERO_LANDMARK")
    if not collider:
        return
    if not getattr(scene, "rigidbody_world", None):
        bpy.ops.rigidbody.world_add()
    if getattr(collider, "rigid_body", None) is None:
        with bpy.context.temp_override(active_object=collider, object=collider, selected_objects=[collider]):
            bpy.ops.rigidbody.object_add(type="PASSIVE")
        collider.rigid_body.collision_shape = "MESH"
        collider.rigid_body.mesh_source = "FINAL"
        collider.rigid_body.restitution = 0.45
        collider.rigid_body.friction = 0.5
    rb_world = getattr(scene, "rigidbody_world", None)
    if rb_world and rb_world.collection and collider.name not in rb_world.collection.objects:
        rb_world.collection.objects.link(collider)


def main(argv=None):
    args = parse_args(argv)
    scene = bpy.context.scene
    activate_gpu(scene)
    append_landmark(scene, args.landmark)
    setup_hdri(scene, args.hdri)

    scene.frame_start = args.frame_start
    scene.frame_end = args.frame_end

    domain = bpy.data.objects.get("FLUID_DOMAIN")
    if domain:
        configure_physics(domain, args.material, args.res_div, args.frame_start, args.frame_end, args.cache_dir)
    else:
        ensure_rigid_body_collider(scene)
        rb_world = getattr(scene, "rigidbody_world", None)
        if rb_world and rb_world.point_cache:
            rb_world.point_cache.frame_start = args.frame_start
            rb_world.point_cache.frame_end = args.frame_end
        print(f"[BAKE] Baking rigid-body cache (frames={args.frame_start}-{args.frame_end})...", flush=True)
        bpy.ops.ptcache.bake_all(bake=True)

    cam = bpy.data.objects.get(args.camera)
    if not cam:
        raise ValueError(f"Camera '{args.camera}' not found in template.")
    scene.camera = cam

    if args.camera == "CAM_HORIZONTAL":
        scene.render.resolution_x, scene.render.resolution_y = 3840, 2160
    else:
        scene.render.resolution_x, scene.render.resolution_y = 1080, 1920

    scene.render.fps = 30
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8

    configure_video_output(scene, args.output)

    print(f"[RENDER] Starting Cycles render -> {args.output}", flush=True)
    bpy.ops.render.render(animation=True)
    print("[RENDER] Completed successfully.", flush=True)


if __name__ == "__main__":
    main()
