"""Upload validated Phase 3 assets (landmarks, templates, hdris, audio) to Cloudflare R2."""

import argparse
import hashlib
import os
import pathlib
import sys
import requests

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import precheck_licenses
from scripts.verify_phase2 import load_dotenv, sign_r2_request, validate_env

BUCKET_ASSETS = "landmark-assets"
CATEGORY_DIRS = {
    "landmarks": ("assets/landmarks", {".blend"}),
    "templates": ("assets/templates", {".blend"}),
    "hdris": ("assets/hdris", {".exr", ".hdr"}),
    "audio_cc0": ("assets/audio_cc0", {".wav", ".mp3", ".flac", ".ogg"}),
}


def upload_file_to_r2(local_path: pathlib.Path, key: str, env_map=None, dry_run: bool = False) -> None:
    """Upload a single file to Cloudflare R2 landmark-assets bucket via AWS SigV4 PUT."""
    if env_map is None:
        env_map = os.environ

    payload = local_path.read_bytes()
    payload_hash = hashlib.sha256(payload).hexdigest()
    url, headers = sign_r2_request(
        method="PUT",
        endpoint=env_map["R2_ENDPOINT"],
        bucket=BUCKET_ASSETS,
        key=key,
        payload_hash=payload_hash,
        access_key=env_map["R2_ACCESS_KEY_ID"],
        secret_key=env_map["R2_SECRET_ACCESS_KEY"],
        content_type="application/octet-stream",
    )
    if dry_run:
        print(f"[DRY-RUN] PUT {local_path.relative_to(REPO_ROOT)} -> r2:{BUCKET_ASSETS}/{key} ({len(payload)} bytes)")
        return

    resp = requests.put(url, headers=headers, data=payload, timeout=300)
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"Upload failed for {key}: HTTP {resp.status_code} ({resp.text})")
    print(f"[UPLOADED] {local_path.relative_to(REPO_ROOT)} -> r2:{BUCKET_ASSETS}/{key} ({len(payload)} bytes)")


def main(argv=None) -> int:
    if load_dotenv is not None:
        load_dotenv(override=False)

    parser = argparse.ArgumentParser(description="Upload Gate-1-verified assets to Cloudflare R2.")
    parser.add_argument("--dry-run", action="store_true", help="Validate Gate 1 and list uploads without uploading")
    parser.add_argument("--only", choices=list(CATEGORY_DIRS), help="Upload only one asset category")
    args = parser.parse_args(argv)

    # Always enforce Gate 1 license & IP blacklist checks before touching R2
    gate1_errors = precheck_licenses.validate_assets(REPO_ROOT)
    if gate1_errors:
        print("UPLOAD ABORTED — GATE 1 FAILED:\n - " + "\n - ".join(gate1_errors), file=sys.stderr)
        return 1

    env_errors = validate_env()
    if env_errors:
        print("UPLOAD ABORTED — ENV INVALID:\n - " + "\n - ".join(env_errors), file=sys.stderr)
        return 1

    categories = [args.only] if args.only else list(CATEGORY_DIRS)
    uploaded = 0
    for cat in categories:
        rel_dir, allowed_exts = CATEGORY_DIRS[cat]
        folder = REPO_ROOT / rel_dir
        if not folder.exists():
            continue
        for path in sorted(folder.iterdir()):
            if not path.is_file() or path.name.startswith(".") or path.suffix.lower() not in allowed_exts:
                continue
            upload_file_to_r2(path, f"{cat}/{path.name}", dry_run=args.dry_run)
            uploaded += 1

    if uploaded == 0:
        print("No asset files found to upload yet.")
    else:
        print(f"Done: {uploaded} asset(s) {'validated' if args.dry_run else 'uploaded'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
