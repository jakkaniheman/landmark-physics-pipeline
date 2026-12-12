"""Gate 4: Launch a RunPod REST API v2 smoke test (or forced-crash test) with triple kill-switch."""

import argparse
import datetime
import json
import os
import sys
import requests

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

RUNPOD_PODS_URL = "https://api.runpod.io/v2/pods"


def resolve_image(args, env_map=None) -> str:
    """Resolve the GHCR container image tag and reject placeholder usernames."""
    if env_map is None:
        env_map = os.environ
    image = args.image or env_map.get("GHCR_IMAGE", "").strip()
    if not image:
        owner = env_map.get("GITHUB_USERNAME", "").strip().lower()
        if "@" in owner or "/" in owner or " " in owner:
            raise ValueError(
                f"GITHUB_USERNAME must be your GitHub handle (not an email/URL), got '{owner}'"
            )
        if owner:
            image = f"ghcr.io/{owner}/blender-cloud-worker:latest"
    if not image or "YOUR_GITHUB_USERNAME" in image or "your-github-username" in image:
        raise ValueError(
            "Container image not configured. Set GHCR_IMAGE or GITHUB_USERNAME, "
            "or pass --image ghcr.io/<username>/blender-cloud-worker:latest."
        )
    return image


def get_required_env(name: str) -> str:
    """Read a required environment variable or raise a clear error."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def build_payload(args, env_map=None) -> dict:
    """Build RunPod REST API v2 POST /v2/pods payload."""
    if env_map is None:
        env_map = os.environ

    resolved_image = getattr(args, "resolved_image", None) or resolve_image(args, env_map)

    def req(key: str) -> str:
        val = env_map.get(key, "").strip()
        if not val:
            raise ValueError(f"Missing required environment variable: {key}")
        return val

    r2_endpoint = req("R2_ENDPOINT")
    if not r2_endpoint.startswith("https://"):
        raise ValueError(f"R2_ENDPOINT must start with https://, got '{r2_endpoint}'")

    landmark_file = "DOES_NOT_EXIST.blend" if args.forced_crash else args.landmark
    job_id = f"{args.job_id}_crash" if args.forced_crash else args.job_id

    stop_at = (
        datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=args.lease_hours)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    payload = {
        "name": f"smoke-test-{'crash' if args.forced_crash else '10frames'}",
        "image": resolved_image,
        "cloud": args.cloud,
        "gpu": {"id": args.gpu, "count": 1},
        "disk": args.disk,
        "stopAt": stop_at,
        "restarts": {
            "policy": "NEVER",
            "terminateOnExit": True,
        },
        "env": {
            "JOB_ID": job_id,
            "LANDMARK_FILE": landmark_file,
            "TEMPLATE_FILE": args.template,
            "HDRI_FILE": args.hdri,
            "MATERIAL_PRESET": args.material,
            "CAMERA_NAME": args.camera,
            "RES_DIV": str(args.res_div),
            "FRAME_START": "1",
            "FRAME_END": str(args.frame_end),
            "SAMPLES": str(args.samples),
            "R2_ACCESS_KEY_ID": req("R2_ACCESS_KEY_ID"),
            "R2_SECRET_ACCESS_KEY": req("R2_SECRET_ACCESS_KEY"),
            "R2_ENDPOINT": r2_endpoint,
            "RUNPOD_API_KEY": req("RUNPOD_API_KEY"),
        },
    }

    registry_id = (args.registry or env_map.get("RUNPOD_REGISTRY_AUTH_ID", "")).strip()
    if registry_id:
        payload["registry"] = registry_id

    return payload


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="RunPod Gate 4 smoke test launcher.")
    parser.add_argument("--image", help="Full container image URI (overrides GHCR_IMAGE/GITHUB_USERNAME)")
    parser.add_argument("--registry", help="RunPod Registry Auth ID (overrides RUNPOD_REGISTRY_AUTH_ID)")
    parser.add_argument("--cloud", default="COMMUNITY", choices=["COMMUNITY", "SECURE"])
    parser.add_argument("--gpu", default="NVIDIA GeForce RTX 3090")
    parser.add_argument("--disk", type=int, default=25)
    parser.add_argument("--lease-hours", type=int, default=2)
    parser.add_argument("--job-id", default="smoke_001")
    parser.add_argument("--landmark", default="colosseum_cc0.blend")
    parser.add_argument("--template", default="master_fluid_v1.blend")
    parser.add_argument("--hdri", default="golden_hour_4k.exr")
    parser.add_argument("--material", default="MAT_CHOCOLATE")
    parser.add_argument("--camera", default="CAM_VERTICAL")
    parser.add_argument("--res-div", type=int, default=32)
    parser.add_argument("--frame-end", type=int, default=10)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--forced-crash", action="store_true", help="Pass nonexistent landmark to test auto-terminate")
    parser.add_argument("--dry-run", action="store_true", help="Validate config and print redacted payload without calling RunPod")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    if load_dotenv is not None:
        load_dotenv(override=False)
    args = parse_args(argv)
    args.resolved_image = resolve_image(args)
    payload = build_payload(args)

    if args.dry_run:
        redacted = json.loads(json.dumps(payload))
        for secret_key in ("R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "RUNPOD_API_KEY"):
            redacted["env"][secret_key] = "***REDACTED***"
        print(json.dumps(redacted, indent=2))
        return 0

    api_key = get_required_env("RUNPOD_API_KEY")
    resp = requests.post(
        RUNPOD_PODS_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=30,
    )
    print(f"HTTP {resp.status_code}: {resp.text}")
    resp.raise_for_status()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"SMOKE TEST ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
