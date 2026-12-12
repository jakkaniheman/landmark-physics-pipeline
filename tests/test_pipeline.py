"""Unit tests for landmark physics pipeline scripts, configs, and cloud worker logic."""

import importlib
import json
import os
import pathlib
import sys
import types
from contextlib import contextmanager
from unittest.mock import MagicMock

import pytest
import yaml

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))


def _make_vec(x, y, z):
    v = MagicMock()
    v.x, v.y, v.z = x, y, z
    v.co = (x, y, z)
    return v


def _build_fake_bpy(version=(5, 2, 5)):
    """Create minimal bpy and bmesh mocks for testing render_job and validate_scene."""
    bpy = types.ModuleType("bpy")
    bpy.app = types.SimpleNamespace(version=version)

    scene = MagicMock()
    scene.frame_start = 1
    scene.frame_end = 450
    scene.world = None
    scene.rigidbody_world = None
    scene.render.image_settings = types.SimpleNamespace(file_format="PNG", media_type="IMAGE")
    scene.render.ffmpeg = types.SimpleNamespace(format="", codec="", constant_rate_factor="")
    scene.cycles = types.SimpleNamespace()

    optix_dev = types.SimpleNamespace(type="OPTIX", use=False)
    cycles_prefs = types.SimpleNamespace(compute_device_type="", devices=[optix_dev], get_devices=lambda: None)
    addon_entry = types.SimpleNamespace(preferences=cycles_prefs)

    class _FakeCollectionObjects:
        def __init__(self):
            self._items = {}

        def link(self, obj):
            self._items[obj.name] = obj

        def __contains__(self, name):
            return name in self._items

    bpy.context = MagicMock()
    bpy.context.scene = scene
    scene.collection = types.SimpleNamespace(objects=_FakeCollectionObjects())
    bpy.context.collection = scene.collection
    bpy.context.preferences.addons = {"cycles": addon_entry}
    bpy.context.temp_override = lambda **kwargs: _noop_ctx()

    bpy.data = MagicMock()
    bpy.data.images = MagicMock()
    bpy.ops = MagicMock()
    bpy.ops.fluid = MagicMock()
    bpy.ops.ptcache = MagicMock()
    bpy.ops.render = MagicMock()

    bmesh = types.ModuleType("bmesh")
    return bpy, bmesh


@contextmanager
def _noop_ctx():
    yield


def test_shell_and_docker_line_endings_and_safety():
    sh_bytes = (REPO_ROOT / "cloud" / "entrypoint.sh").read_bytes()
    assert b"\r\n" not in sh_bytes, "entrypoint.sh must use LF line endings for Linux"
    sh_text = sh_bytes.decode("utf-8")
    assert sh_text.startswith("#!/usr/bin/env bash")
    assert "set +e" in sh_text
    assert "api.runpod.io/v2/pods/${RUNPOD_POD_ID}" in sh_text
    assert "timeout --kill-after=30 7200" in sh_text
    assert "--python-exit-code 1" in sh_text
    assert "rclone copyto" in sh_text

    dockerfile = (REPO_ROOT / "cloud" / "Dockerfile").read_text(encoding="utf-8")
    assert "NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics" in dockerfile
    assert "BLENDER_VERSION=5.3.1" in dockerfile
    assert "BLENDER_MAJOR=5.3" in dockerfile
    assert "libwayland-client0" in dockerfile
    assert "libopengl0" in dockerfile
    assert "sed -i 's/\\r$//' /app/entrypoint.sh" in dockerfile


def test_yaml_workflows_and_n8n_compose():
    wf = yaml.safe_load((REPO_ROOT / ".github" / "workflows" / "build-image.yml").read_text(encoding="utf-8"))
    steps = wf["jobs"]["build-and-push"]["steps"]
    step_uses = [s.get("uses", "") for s in steps]
    assert "docker/setup-buildx-action@v3" in step_uses
    assert any("GITHUB_REPOSITORY_OWNER,," in s.get("run", "") for s in steps)

    compose = yaml.safe_load((REPO_ROOT / "deploy" / "n8n" / "docker-compose.yml").read_text(encoding="utf-8"))
    assert "caddy_config:/config" in compose["services"]["caddy"]["volumes"]
    n8n_env = compose["services"]["n8n"]["environment"]
    assert any("NODES_EXCLUDE" in e and "executeCommand" not in e for e in n8n_env)

    n8n_df = (REPO_ROOT / "deploy" / "n8n" / "Dockerfile").read_text(encoding="utf-8")
    assert "mwader/static-ffmpeg" in n8n_df
    assert "/usr/local/bin/ffmpeg" in n8n_df


def test_precheck_licenses_skips_gitkeep_and_catches_violations(tmp_path):
    from scripts.precheck_licenses import format_attributions, validate_assets

    # Mirror empty repo folders with .gitkeep
    for sub in ("assets/landmarks", "assets/hdris", "assets/audio_cc0", "licenses"):
        (tmp_path / sub).mkdir(parents=True)
    (tmp_path / "assets" / "landmarks" / ".gitkeep").write_text("\n", encoding="utf-8")
    (tmp_path / "licenses" / "asset_audit_log.csv").write_text(
        "filename,asset_type,source_platform,source_url,license,author,date_added\n",
        encoding="utf-8",
    )
    assert validate_assets(tmp_path) == []

    # Add valid CC0 landmark and CC-BY-4.0 landmark with author
    (tmp_path / "assets" / "landmarks" / "colosseum_cc0.blend").write_text("x", encoding="utf-8")
    (tmp_path / "assets" / "landmarks" / "taj_mahal_ccby.blend").write_text("x", encoding="utf-8")
    (tmp_path / "licenses" / "asset_audit_log.csv").write_text(
        "filename,asset_type,source_platform,source_url,license,author,date_added\n"
        "colosseum_cc0.blend,landmark,Sketchfab,https://sketchfab.com/models/123,CC0,Alice,2026-12-12\n"
        "taj_mahal_ccby.blend,landmark,Sketchfab,https://sketchfab.com/models/456,CC-BY-4.0,NeyoZ,2026-12-12\n",
        encoding="utf-8",
    )
    assert validate_assets(tmp_path) == []
    credits = format_attributions(tmp_path)
    assert len(credits) == 1 and "NeyoZ" in credits[0]

    # CC-BY without author fails; NC license & blacklist fail
    (tmp_path / "assets" / "landmarks" / "Sydney-Opera-House.blend").write_text("x", encoding="utf-8")
    (tmp_path / "assets" / "audio_cc0" / "bad_sfx.wav").write_text("x", encoding="utf-8")
    (tmp_path / "licenses" / "asset_audit_log.csv").write_text(
        "filename,asset_type,source_platform,source_url,license,author,date_added\n"
        "colosseum_cc0.blend,landmark,Sketchfab,https://sketchfab.com/models/EXAMPLE,CC0,Alice,2026-12-12\n"
        "taj_mahal_ccby.blend,landmark,Sketchfab,https://sketchfab.com/models/456,CC-BY-4.0,,2026-12-12\n"
        "Sydney-Opera-House.blend,landmark,Sketchfab,https://sketchfab.com/models/2,CC0,Bob,2026-12-12\n"
        "bad_sfx.wav,audio,Freesound,https://freesound.org/s/3,CC-BY-NC,Carol,2026-12-12\n",
        encoding="utf-8",
    )
    errs = validate_assets(tmp_path)
    assert any("BLACKLIST HIT" in e for e in errs)
    assert any("INVALID LICENSE" in e for e in errs)
    assert any("MISSING AUTHOR" in e for e in errs)
    assert any("PLACEHOLDER SOURCE URL" in e for e in errs)


def test_smoke_test_payload_and_cli(monkeypatch, capsys):
    from scripts import smoke_test_runpod as st

    env = {
        "GITHUB_USERNAME": "MixedCaseUser",
        "RUNPOD_API_KEY": "rpa_test",
        "RUNPOD_REGISTRY_AUTH_ID": "reg_123",
        "R2_ACCESS_KEY_ID": "ak_test",
        "R2_SECRET_ACCESS_KEY": "sk_test",
        "R2_ENDPOINT": "https://acct.r2.cloudflarestorage.com",
    }
    args = st.parse_args(["--forced-crash"])
    payload = st.build_payload(args, env_map=env)
    assert payload["image"] == "ghcr.io/mixedcaseuser/blender-cloud-worker:latest"
    assert payload["registry"] == "reg_123"
    assert payload["restarts"] == {"policy": "NEVER", "terminateOnExit": True}
    assert payload["stopAt"].endswith("Z")
    assert payload["env"]["LANDMARK_FILE"] == "DOES_NOT_EXIST.blend"
    assert payload["env"]["JOB_ID"] == "smoke_001_crash"

    # Placeholder or email username rejected
    with pytest.raises(ValueError, match="Container image not configured"):
        st.resolve_image(st.parse_args([]), env_map={"GITHUB_USERNAME": "your-github-username"})
    with pytest.raises(ValueError, match="GITHUB_USERNAME must be your GitHub handle"):
        st.resolve_image(st.parse_args([]), env_map={"GITHUB_USERNAME": "user@example.com"})

    # Dry-run redacts secrets
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    rc = st.main(["--dry-run"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["env"]["RUNPOD_API_KEY"] == "***REDACTED***"
    assert out["env"]["R2_SECRET_ACCESS_KEY"] == "***REDACTED***"


def test_render_job_blender5_and_modular_bake(monkeypatch, tmp_path):
    bpy, bmesh = _build_fake_bpy(version=(5, 3, 1))
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setitem(sys.modules, "bmesh", bmesh)
    sys.modules.pop("cloud.render_job", None)
    rj = importlib.import_module("cloud.render_job")

    # Video output Blender 5.x vs 4.x
    out_file = tmp_path / "out.mp4"
    rj.configure_video_output(bpy.context.scene, "bare_relative.mp4")
    assert bpy.context.scene.render.image_settings.media_type == "VIDEO"
    assert bpy.context.scene.render.image_settings.file_format == "PNG"

    bpy.app.version = (4, 5, 0)
    rj.configure_video_output(bpy.context.scene, str(out_file))
    assert bpy.context.scene.render.image_settings.file_format == "FFMPEG"
    bpy.app.version = (5, 3, 1)

    # Modular bake for MAT_CHOCOLATE vs MAT_WATER
    ds = types.SimpleNamespace(
        resolution_max=32,
        cache_type="ALL",
        cache_directory=str(tmp_path / "cache"),
        cache_frame_start=1,
        cache_frame_end=10,
        use_mesh=False,
        use_viscosity=False,
        viscosity_value=0.0,
        use_foam_particles=False,
        use_spray_particles=False,
        use_bubble_particles=False,
    )
    fluid_mod = types.SimpleNamespace(type="FLUID", fluid_type="DOMAIN", domain_settings=ds)
    domain = MagicMock()
    domain.name = "FLUID_DOMAIN"
    domain.modifiers = MagicMock()
    domain.modifiers.get.return_value = fluid_mod
    bpy.data.materials.get.side_effect = (
        lambda name: MagicMock(name=name) if name in {"MAT_CHOCOLATE", "MAT_MUD", "MAT_WATER"} else None
    )

    cache_dir = str(tmp_path / "cache")
    rj.configure_physics(domain, "MAT_CHOCOLATE", 64, 1, 50, cache_dir=cache_dir)
    assert ds.cache_type == "MODULAR"
    assert ds.viscosity_value == 0.0012
    bpy.ops.fluid.bake_data.assert_called_once()
    bpy.ops.fluid.bake_mesh.assert_called_once()
    bpy.ops.fluid.bake_particles.assert_not_called()
    bpy.ops.fluid.bake_all.assert_not_called()

    bpy.ops.fluid.reset_mock()
    rj.configure_physics(domain, "MAT_WATER", 128, 1, 100, cache_dir=cache_dir)
    assert ds.use_viscosity is False
    assert ds.use_foam_particles is True
    bpy.ops.fluid.bake_data.assert_called_once()
    bpy.ops.fluid.bake_particles.assert_called_once()
    bpy.ops.fluid.bake_mesh.assert_called_once()

    with pytest.raises(ValueError, match="Material 'MAT_MISSING' not found"):
        rj.configure_physics(domain, "MAT_MISSING", 64, 1, 10, cache_dir=cache_dir)

    # Guard against Blender 5.3.1 toggle-on-set quirk for particle booleans
    class _ToggleFluidDomain:
        def __init__(self):
            self._flags = {
                "use_foam_particles": False,
                "use_spray_particles": False,
                "use_bubble_particles": False,
            }

        def __getattr__(self, name):
            if name in self._flags:
                return self._flags[name]
            raise AttributeError(name)

        def __setattr__(self, name, value):
            if name == "_flags":
                super().__setattr__(name, value)
            elif name in self._flags:
                self._flags[name] = not self._flags[name]  # Blender C toggle quirk
            else:
                super().__setattr__(name, value)

    toggle_ds = _ToggleFluidDomain()
    rj._set_fluid_bool(toggle_ds, "use_foam_particles", False)
    assert toggle_ds.use_foam_particles is False
    rj._set_fluid_bool(toggle_ds, "use_foam_particles", True)
    assert toggle_ds.use_foam_particles is True
    rj._set_fluid_bool(toggle_ds, "use_foam_particles", True)
    assert toggle_ds.use_foam_particles is True
    rj._set_fluid_bool(toggle_ds, "use_foam_particles", False)
    assert toggle_ds.use_foam_particles is False

    # HDRI setup avoids deprecated world.use_nodes when node_tree exists on Blender 5.x
    hdri = tmp_path / "test.exr"
    hdri.write_text("exr", encoding="utf-8")
    world = MagicMock()
    world.node_tree = MagicMock()
    bpy.context.scene.world = world
    rj.setup_hdri(bpy.context.scene, str(hdri))
    assert not any(call[0] == "use_nodes" for call in world.mock_calls)


def test_render_job_rigid_body_syncs_point_cache(monkeypatch, tmp_path):
    bpy, bmesh = _build_fake_bpy(version=(5, 3, 1))
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setitem(sys.modules, "bmesh", bmesh)
    sys.modules.pop("cloud.render_job", None)
    rj = importlib.import_module("cloud.render_job")

    landmark = tmp_path / "colosseum.blend"
    landmark.write_text("blend", encoding="utf-8")
    hdri = tmp_path / "sky.exr"
    hdri.write_text("exr", encoding="utf-8")

    hero = MagicMock()
    hero.name = "HERO_LANDMARK"
    hero.rigid_body = None

    @contextmanager
    def fake_load(path, link=False):
        data_from = types.SimpleNamespace(objects=["HERO_LANDMARK"])
        data_to = types.SimpleNamespace(objects=[])
        yield data_from, data_to
        data_to.objects = [hero]

    bpy.data.libraries.load = fake_load
    rb_pc = types.SimpleNamespace(frame_start=1, frame_end=250)
    bpy.context.scene.rigidbody_world = types.SimpleNamespace(point_cache=rb_pc, collection=None)
    bpy.data.objects.get.side_effect = lambda name: MagicMock() if name == "CAM_VERTICAL" else None

    out_mp4 = tmp_path / "render" / "out.mp4"
    rj.main([
        "--landmark", str(landmark),
        "--hdri", str(hdri),
        "--frame_start", "5",
        "--frame_end", "15",
        "--output", str(out_mp4),
    ])
    assert rb_pc.frame_start == 5
    assert rb_pc.frame_end == 15
    bpy.ops.ptcache.bake_all.assert_called_once_with(bake=True)
    bpy.ops.render.render.assert_called_once_with(animation=True)


def test_validate_scene_checks(monkeypatch):
    bpy, bmesh = _build_fake_bpy(version=(5, 3, 1))
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setitem(sys.modules, "bmesh", bmesh)
    sys.modules.pop("scripts.validate_scene", None)
    vs = importlib.import_module("scripts.validate_scene")

    class _Mat:
        def __matmul__(self, co):
            return types.SimpleNamespace(x=co[0], y=co[1], z=co[2])

    hero = types.SimpleNamespace(
        type="MESH",
        hide_render=False,
        scale=(1.0, 1.0, 1.0),
        rotation_euler=(0.0, 0.0, 0.0),
        dimensions=types.SimpleNamespace(z=10.0),
        matrix_world=_Mat(),
        data=types.SimpleNamespace(vertices=[_make_vec(-1.0, -1.0, 0.0), _make_vec(1.0, 1.0, 10.0)]),
    )
    effector_mod = types.SimpleNamespace(
        type="FLUID",
        fluid_type="EFFECTOR",
        effector_settings=types.SimpleNamespace(effector_type="COLLISION"),
    )
    collider = types.SimpleNamespace(
        type="MESH",
        hide_render=True,
        scale=(1.0, 1.0, 1.0),
        modifiers=[effector_mod],
        rigid_body=None,
        data=types.SimpleNamespace(vertices=[_make_vec(0, 0, 0)]),
    )
    bm_inst = MagicMock()
    bm_inst.edges = [types.SimpleNamespace(is_manifold=True)]
    bmesh.new = lambda: bm_inst

    bpy.data.objects.get.side_effect = lambda n: {"HERO_LANDMARK": hero, "COLLIDER_PROXY": collider}.get(n)
    bpy.data.images = []
    assert vs.validate_current_scene() == []

    # Break collider manifold, effector, hide_render, and add unpacked image
    bm_inst.edges = [types.SimpleNamespace(is_manifold=False)]
    collider.hide_render = False
    collider.modifiers = []
    bpy.data.images = [
        types.SimpleNamespace(name="tex.png", source="FILE", filepath="//tex.png", packed_file=None)
    ]
    errs = vs.validate_current_scene()
    assert len(errs) == 4


def test_verify_phase2_env_and_r2_signing():
    import datetime
    from scripts import verify_phase2 as vp2

    assert len(vp2.validate_env({})) == len(vp2.REQUIRED_ENV_VARS)
    assert any("GITHUB_USERNAME" in e for e in vp2.validate_env({"GITHUB_USERNAME": "user@example.com"}))

    valid_env = {
        "GITHUB_USERNAME": "myuser",
        "RUNPOD_API_KEY": "rpa_123",
        "RUNPOD_REGISTRY_AUTH_ID": "reg_123",
        "R2_ACCESS_KEY_ID": "ak_123",
        "R2_SECRET_ACCESS_KEY": "sk_123",
        "R2_ENDPOINT": "https://abc123.r2.cloudflarestorage.com",
    }
    assert vp2.validate_env(valid_env) == []

    now = datetime.datetime(2026, 12, 12, 13, 0, 0, tzinfo=datetime.timezone.utc)
    url, headers = vp2.sign_r2_get(valid_env["R2_ENDPOINT"], "landmark-assets", "ak_123", "sk_123", now=now)
    assert url == "https://abc123.r2.cloudflarestorage.com/landmark-assets?list-type=2&max-keys=1"
    assert headers["Host"] == "abc123.r2.cloudflarestorage.com"
    assert headers["x-amz-date"] == "20261212T130000Z"
    assert "Credential=ak_123/20261212/auto/s3/aws4_request" in headers["Authorization"]
    assert "SignedHeaders=host;x-amz-content-sha256;x-amz-date" in headers["Authorization"]

    # Least-privilege key (pods:read/write ok, registries 403) passes check_runpod
    from unittest.mock import patch
    r_pods = MagicMock(status_code=200)
    r_reg_forbidden = MagicMock(status_code=403)
    with patch("scripts.verify_phase2.requests.get", side_effect=[r_pods, r_reg_forbidden]):
        assert vp2.check_runpod(valid_env) == []

    # Key with registries read catches wrong RUNPOD_REGISTRY_AUTH_ID
    r_reg_ok = MagicMock(status_code=200)
    r_reg_ok.json.return_value = {"registries": [{"id": "reg_other"}]}
    with patch("scripts.verify_phase2.requests.get", side_effect=[r_pods, r_reg_ok]):
        errs = vp2.check_runpod(valid_env)
        assert len(errs) == 1 and "reg_123" in errs[0]


def test_r2_upload_dry_run_and_gate1_enforcement(monkeypatch, tmp_path):
    from scripts import r2_upload

    monkeypatch.setattr(r2_upload, "REPO_ROOT", tmp_path)
    for sub in ("assets/landmarks", "assets/templates", "assets/hdris", "assets/audio_cc0", "licenses"):
        (tmp_path / sub).mkdir(parents=True)
    (tmp_path / "assets" / "templates" / "master_fluid_v1.blend").write_bytes(b"BLENDER")
    (tmp_path / "licenses" / "asset_audit_log.csv").write_text(
        "filename,asset_type,source_platform,source_url,license,author,date_added\n",
        encoding="utf-8",
    )

    for k, v in {
        "GITHUB_USERNAME": "myuser",
        "RUNPOD_API_KEY": "rpa_123",
        "RUNPOD_REGISTRY_AUTH_ID": "reg_123",
        "R2_ACCESS_KEY_ID": "ak_123",
        "R2_SECRET_ACCESS_KEY": "sk_123",
        "R2_ENDPOINT": "https://abc123.r2.cloudflarestorage.com",
    }.items():
        monkeypatch.setenv(k, v)

    assert r2_upload.main(["--dry-run"]) == 0

    # Blacklisted landmark aborts upload via Gate 1
    (tmp_path / "assets" / "landmarks" / "louvre_pyramid.blend").write_bytes(b"BAD")
    assert r2_upload.main(["--dry-run"]) == 1
