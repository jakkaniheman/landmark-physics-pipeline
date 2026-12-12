"""Gate 1: Verify local assets against IP blacklist and licenses/asset_audit_log.csv."""

import csv
import pathlib
import re
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

BLACKLIST = [
    "eiffel_night",
    "louvre_pyramid",
    "empire_state",
    "hollywood_sign",
    "sydney_opera",
    "london_eye",
    "the_shard",
    "the_gherkin",
    "atomium",
    "neuschwanstein",
]
ALLOWED_LICENSES = {"CC0", "CC-BY", "CC-BY-4.0", "COMMERCIAL", "ODBL"}
ATTRIBUTION_LICENSES = {"CC-BY", "CC-BY-4.0"}
ASSET_FOLDERS = ("assets/landmarks", "assets/hdris", "assets/audio_cc0")


def _normalize_name(name: str) -> str:
    """Normalize separators so hyphens/spaces match underscore blacklist tokens."""
    return re.sub(r"[^a-z0-9]+", "_", name.lower())


def format_attributions(repo_root: pathlib.Path = REPO_ROOT) -> list[str]:
    """Return mandatory attribution lines for any CC-BY or ODBL assets in the audit log."""
    audit_path = repo_root / "licenses" / "asset_audit_log.csv"
    if not audit_path.is_file():
        return []
    credits: list[str] = []
    with audit_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lic = (row.get("license") or "").strip().upper()
            filename = (row.get("filename") or "").strip()
            author = (row.get("author") or "").strip()
            url = (row.get("source_url") or "").strip()
            if lic in ATTRIBUTION_LICENSES and filename:
                credits.append(f"{filename} by {author} ({url}) — {lic}")
            elif lic == "ODBL" and filename:
                credits.append(f"Map data © OpenStreetMap contributors ({filename})")
    return credits


def validate_assets(repo_root: pathlib.Path = REPO_ROOT) -> list[str]:
    """Return a list of Gate 1 compliance errors (empty list means pass)."""
    errors: list[str] = []
    audit_path = repo_root / "licenses" / "asset_audit_log.csv"
    if not audit_path.is_file():
        return [f"Missing audit log file: {audit_path}"]

    audit_rows: dict[str, dict[str, str]] = {}
    with audit_path.open(newline="", encoding="utf-8") as f:
        for line_num, row in enumerate(csv.DictReader(f), start=2):
            filename = (row.get("filename") or "").strip()
            if not filename:
                errors.append(f"CSV row {line_num}: empty filename")
                continue
            key = filename.lower()
            if key in audit_rows:
                errors.append(f"CSV row {line_num}: duplicate audit entry for {filename}")
            audit_rows[key] = row

    for folder in ASSET_FOLDERS:
        folder_path = repo_root / folder
        if not folder_path.exists():
            continue
        for path in sorted(folder_path.rglob("*")):
            if not path.is_file() or path.name.startswith("."):
                continue
            normalized = _normalize_name(path.name)
            if any(bad in normalized for bad in BLACKLIST):
                errors.append(f"BLACKLIST HIT: {path.relative_to(repo_root)}")

            meta = audit_rows.get(path.name.lower())
            if not meta:
                errors.append(f"MISSING AUDIT ROW: {path.relative_to(repo_root)}")
                continue

            license_val = (meta.get("license") or "").strip().upper()
            if license_val not in ALLOWED_LICENSES:
                errors.append(f"INVALID LICENSE ({meta.get('license', '')}): {path.name}")

            if license_val in ATTRIBUTION_LICENSES and not (meta.get("author") or "").strip():
                errors.append(f"MISSING AUTHOR FOR ATTRIBUTION LICENSE ({license_val}): {path.name}")

            source_url = (meta.get("source_url") or "").strip()
            if not source_url or "EXAMPLE" in source_url.upper():
                errors.append(f"INVALID OR PLACEHOLDER SOURCE URL: {path.name}")

    return errors


def main() -> int:
    errors = validate_assets(REPO_ROOT)
    if errors:
        print("GATE 1 FAILED:\n - " + "\n - ".join(errors))
        return 1
    print("GATE 1 PASSED: All assets verified CC0/CC-BY/Commercial and IP-safe.")
    credits = format_attributions(REPO_ROOT)
    if credits:
        print("REQUIRED ATTRIBUTION CREDITS (include in video descriptions):\n - " + "\n - ".join(credits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
