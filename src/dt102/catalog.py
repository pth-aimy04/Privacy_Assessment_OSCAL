"""Pinned OSCAL catalog reader and downloader."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from .io import digest_bytes, read_json, write_json

COMMIT = "78650f02ad9321bb7b817846f8fbd4f2bcd620de"
CATALOG_SHA256 = "01f37cf90ea99d92242c936cbfbdebcc338eef1f71454e2acac36cc56e9bc062"
CATALOG_PATH = "nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json"
SOURCE = "https://github.com/usnistgov/oscal-content"


def load_controls(path: Path, expected_sha256: str):
    path = Path(path)
    raw = path.read_bytes()
    if digest_bytes(raw) != expected_sha256.lower():
        raise ValueError("OSCAL checksum mismatch; prepare the pinned snapshot again")
    content = read_json(path)
    if not isinstance(content, dict) or not isinstance(content.get("catalog"), dict):
        raise ValueError("Invalid catalog root")
    catalog = content["catalog"]
    found = {}

    def walk(node):
        if not isinstance(node, dict) or any(not isinstance(node.get(key, []), list) for key in ("controls", "groups")):
            raise ValueError("Invalid catalog node or container")
        for c in node.get("controls", []):
            if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not c["id"].strip():
                raise ValueError("Invalid catalog: missing control ID")
            cid = c["id"].upper()
            if cid in found:
                raise ValueError(f"Duplicate control ID: {cid}")
            found[cid] = c
            walk(c)
        for group in node.get("groups", []):
            walk(group)
    walk(catalog)
    if not found:
        raise ValueError("Empty catalog contains no controls")
    return found


def prepare_oscal(commit: str, output: Path, cache: Path | None = None):
    if commit != COMMIT:
        raise ValueError("Only the reviewed pinned commit is supported; update pin and checksum together")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    target = output / "catalog.json"
    if target.exists():
        load_controls(target, CATALOG_SHA256)
    else:
        raw = Path(cache).read_bytes() if cache else urlopen(
            f"https://raw.githubusercontent.com/usnistgov/oscal-content/{commit}/{CATALOG_PATH}", timeout=60).read()
        if digest_bytes(raw) != CATALOG_SHA256:
            raise ValueError("OSCAL checksum mismatch")
        target.write_bytes(raw)
    license_path = output / "LICENSE.md"
    if not license_path.exists():
        raw_license = urlopen(f"https://raw.githubusercontent.com/usnistgov/oscal-content/{commit}/LICENSE.md", timeout=60).read()
        license_path.write_bytes(raw_license)
    catalog = read_json(target)["catalog"]
    manifest_path = output / "manifest.json"
    manifest = {
        "source": SOURCE, "commit": commit, "source_path": CATALOG_PATH,
        "sha256": CATALOG_SHA256, "license_sha256": digest_bytes(license_path.read_bytes()),
        "version": catalog["metadata"]["version"], "oscal_version": catalog["metadata"].get("oscal-version"),
        "catalog_last_modified": catalog["metadata"].get("last-modified"),
        "prepared_utc": datetime.now(timezone.utc).isoformat(), "license": "CC0-1.0 / NIST public domain",
        "control_count": len(load_controls(target, CATALOG_SHA256)),
    }
    if manifest_path.exists():
        previous = read_json(manifest_path)
        if any(previous.get(k) != manifest[k] for k in ("commit", "sha256", "license_sha256")):
            raise ValueError("Existing manifest does not match snapshot")
        return previous
    write_json(manifest_path, manifest)
    return manifest
