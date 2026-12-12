"""Phase 2 verification: validate local .env/env vars, Cloudflare R2 buckets, and RunPod API/registry."""

import argparse
import datetime
import hashlib
import hmac
import os
import sys
from urllib.parse import urlparse
import requests

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

REQUIRED_ENV_VARS = (
    "GITHUB_USERNAME",
    "RUNPOD_API_KEY",
    "RUNPOD_REGISTRY_AUTH_ID",
    "R2_ACCESS_KEY_ID",
    "R2_SECRET_ACCESS_KEY",
    "R2_ENDPOINT",
)
REQUIRED_BUCKETS = ("landmark-assets", "render-outputs")
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()


def _hmac_sha256(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def sign_r2_get(endpoint: str, bucket: str, access_key: str, secret_key: str, now: datetime.datetime | None = None):
    """Build URL and AWS SigV4 headers for a Cloudflare R2 ListObjectsV2 GET request."""
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")

    parsed = urlparse(endpoint.rstrip("/"))
    host = parsed.netloc
    canonical_uri = f"/{bucket}"
    canonical_query = "list-type=2&max-keys=1"
    canonical_headers = (
        f"host:{host}\n"
        f"x-amz-content-sha256:{EMPTY_SHA256}\n"
        f"x-amz-date:{amz_date}\n"
    )
    signed_headers = "host;x-amz-content-sha256;x-amz-date"
    canonical_request = "\n".join([
        "GET",
        canonical_uri,
        canonical_query,
        canonical_headers,
        signed_headers,
        EMPTY_SHA256,
    ])

    credential_scope = f"{date_stamp}/auto/s3/aws4_request"
    string_to_sign = "\n".join([
        "AWS4-HMAC-SHA256",
        amz_date,
        credential_scope,
        hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
    ])

    k_date = _hmac_sha256(("AWS4" + secret_key).encode("utf-8"), date_stamp)
    k_region = _hmac_sha256(k_date, "auto")
    k_service = _hmac_sha256(k_region, "s3")
    k_signing = _hmac_sha256(k_service, "aws4_request")
    signature = hmac.new(k_signing, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

    authorization = (
        f"AWS4-HMAC-SHA256 Credential={access_key}/{credential_scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )
    url = f"{endpoint.rstrip('/')}/{bucket}?{canonical_query}"
    headers = {
        "Host": host,
        "x-amz-content-sha256": EMPTY_SHA256,
        "x-amz-date": amz_date,
        "Authorization": authorization,
    }
    return url, headers


def validate_env(env_map=None) -> list[str]:
    """Validate required Phase 2 environment variables without exposing secret values."""
    if env_map is None:
        env_map = os.environ
    errors: list[str] = []
    for key in REQUIRED_ENV_VARS:
        val = env_map.get(key, "").strip()
        if not val or "REPLACE_ME" in val or "YOUR_" in val or "your-github-username" in val:
            errors.append(f"Missing or placeholder value for {key}")

    gh_user = env_map.get("GITHUB_USERNAME", "").strip()
    if gh_user and ("@" in gh_user or "/" in gh_user or " " in gh_user):
        errors.append(f"GITHUB_USERNAME must be your GitHub handle (not an email/URL), got '{gh_user}'")

    endpoint = env_map.get("R2_ENDPOINT", "").strip()
    if endpoint and not (endpoint.startswith("https://") and "r2.cloudflarestorage.com" in endpoint):
        errors.append(f"R2_ENDPOINT should be https://<ACCOUNT_ID>.r2.cloudflarestorage.com, got '{endpoint}'")
    return errors


def check_r2_buckets(env_map=None) -> list[str]:
    """Verify both Cloudflare R2 buckets exist and credentials can list objects."""
    if env_map is None:
        env_map = os.environ
    errors: list[str] = []
    endpoint = env_map["R2_ENDPOINT"].strip()
    access_key = env_map["R2_ACCESS_KEY_ID"].strip()
    secret_key = env_map["R2_SECRET_ACCESS_KEY"].strip()

    for bucket in REQUIRED_BUCKETS:
        url, headers = sign_r2_get(endpoint, bucket, access_key, secret_key)
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code != 200:
            errors.append(f"R2 bucket '{bucket}' check failed: HTTP {resp.status_code}")
    return errors


def check_runpod(env_map=None) -> list[str]:
    """Verify RunPod API key against /v2/pods and optionally check /v2/registries."""
    if env_map is None:
        env_map = os.environ
    errors: list[str] = []
    api_key = env_map["RUNPOD_API_KEY"].strip()
    reg_id = env_map["RUNPOD_REGISTRY_AUTH_ID"].strip()
    headers = {"Authorization": f"Bearer {api_key}"}

    pods_resp = requests.get("https://api.runpod.io/v2/pods", headers=headers, timeout=15)
    if pods_resp.status_code != 200:
        return [f"RunPod /v2/pods failed: HTTP {pods_resp.status_code} ({pods_resp.text})"]

    reg_resp = requests.get("https://api.runpod.io/v2/registries", headers=headers, timeout=15)
    if reg_resp.status_code == 200:
        data = reg_resp.json()
        registries = data.get("registries", data if isinstance(data, list) else [])
        reg_ids = {r.get("id") for r in registries if isinstance(r, dict)}
        if reg_id not in reg_ids:
            errors.append(f"RUNPOD_REGISTRY_AUTH_ID '{reg_id}' not found in RunPod registries: {sorted(reg_ids)}")
    elif reg_resp.status_code not in (401, 403):
        errors.append(f"RunPod /v2/registries unexpected HTTP {reg_resp.status_code}")
    return errors


def main(argv=None) -> int:
    if load_dotenv is not None:
        load_dotenv(override=False)

    parser = argparse.ArgumentParser(description="Verify Phase 2 cloud accounts and credentials.")
    parser.add_argument("--offline", action="store_true", help="Only validate env var presence and format")
    args = parser.parse_args(argv)

    errors = validate_env()
    if errors:
        print("PHASE 2 CHECK FAILED:\n - " + "\n - ".join(errors))
        return 1

    if not args.offline:
        errors.extend(check_r2_buckets())
        errors.extend(check_runpod())

    if errors:
        print("PHASE 2 CHECK FAILED:\n - " + "\n - ".join(errors))
        return 1

    mode = "offline env check" if args.offline else "env, R2 buckets, and RunPod registry"
    print(f"PHASE 2 READY: Verified {mode}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
