#!/usr/bin/env python3
"""Audit upstream integration versions and refresh approved mirrored packages."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "integration-catalog.json"
MATRIX_PATH = ROOT / "release-matrix.json"
HISTORY_PATH = ROOT / "release-history.json"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "Find-It-release-audit/1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def parse_index(payload: bytes, addon_id: str) -> ET.Element:
    if payload.startswith(b"\x1f\x8b"):
        payload = gzip.decompress(payload)
    # Some third-party Kodi indexes concatenate a second XML declaration
    # inside the outer <addons> document. Kodi accepts these in practice, but
    # ElementTree does not. Declarations do not affect add-on metadata, so
    # remove all of them before strict structural and identity validation.
    payload = re.sub(br"<\?xml[^?]*\?>", b"", payload).strip()
    root = ET.fromstring(payload)
    matches = [addon for addon in root.findall("addon") if addon.get("id") == addon_id]
    if not matches:
        raise ValueError(f"{addon_id}: not present in upstream index")
    versions = {addon.get("version", "") for addon in matches}
    if len(versions) != 1:
        raise ValueError(f"{addon_id}: upstream index contains conflicting versions {sorted(versions)}")
    return matches[0]


def package_identity(payload: bytes) -> tuple[str, str, ET.Element]:
    with tempfile.NamedTemporaryFile(suffix=".zip") as temporary:
        temporary.write(payload)
        temporary.flush()
        with zipfile.ZipFile(temporary.name) as archive:
            names = [name for name in archive.namelist() if name.endswith("/addon.xml")]
            if len(names) != 1:
                raise ValueError("mirrored package must contain exactly one addon.xml")
            addon = ET.fromstring(archive.read(names[0]))
    return addon.get("id", ""), addon.get("version", ""), addon


def audit(catalog: dict) -> list[tuple[str, str, str]]:
    results = []
    indexes: dict[str, bytes] = {}
    for addon_id, entry in catalog["integrations"].items():
        url = entry["upstream_index"]
        indexes.setdefault(url, fetch(url))
        addon = parse_index(indexes[url], addon_id)
        results.append((addon_id, entry["verified_version"], addon.get("version", "")))
    return results


def refresh_mirror(addon_id: str, entry: dict, version: str, matrix: dict, history: dict) -> None:
    if entry.get("package_url"):
        url = entry["package_url"].format(addon_id=addon_id, version=version)
    else:
        url = f"{entry['package_base'].rstrip('/')}/{addon_id}/{addon_id}-{version}.zip"
    payload = fetch(url)
    packaged_id, packaged_version, metadata = package_identity(payload)
    if (packaged_id, packaged_version) != (addon_id, version):
        raise ValueError(f"{url}: package identity does not match upstream index")
    digest = hashlib.sha256(payload).hexdigest()
    recorded = history.setdefault(addon_id, {}).get(version)
    if recorded and recorded != digest:
        raise ValueError(f"immutable version violation for {addon_id} {version}")

    destination_dir = ROOT / addon_id
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / f"{addon_id}-{version}.zip"
    destination.write_bytes(payload)
    for old in destination_dir.glob(f"{addon_id}-*.zip"):
        if old != destination:
            old.unlink()
    with zipfile.ZipFile(destination) as archive:
        prefix = addon_id + "/"
        assets = metadata.find("./extension[@point='xbmc.addon.metadata']/assets")
        for kind in ("icon", "fanart"):
            relative = assets.findtext(kind) if assets is not None else ""
            if relative:
                content = archive.read(prefix + relative)
                asset_target = destination_dir / relative
                asset_target.parent.mkdir(parents=True, exist_ok=True)
                asset_target.write_bytes(content)
                # Stable root previews remain convenient in repository browsers.
                (destination_dir / Path(relative).name).write_bytes(content)
        changelog = prefix + "changelog.txt"
        if changelog in archive.namelist():
            (destination_dir / f"changelog-{version}.txt").write_bytes(archive.read(changelog))
    history[addon_id][version] = digest
    matrix[addon_id] = {
        "channel": "upstream",
        "sha256": digest,
        "source": entry["source"],
        "tag": f"upstream-{version}",
        "version": version,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-upstream", action="store_true")
    mode.add_argument("--refresh", action="store_true")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    results = audit(catalog)
    changed = [(addon_id, old, new) for addon_id, old, new in results if old != new]
    if args.check_upstream:
        for addon_id, old, new in results:
            print(f"{addon_id}: recorded {old}, upstream {new}")
        if changed:
            raise SystemExit("integration updates are available; run tools/refresh_integrations.py --refresh")
        return

    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    for addon_id, _, version in results:
        entry = catalog["integrations"][addon_id]
        entry["verified_version"] = version
        if entry["distribution"] == "findit_mirror":
            refresh_mirror(addon_id, entry, version, matrix, history)
    CATALOG_PATH.write_text(json.dumps(catalog, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    MATRIX_PATH.write_text(json.dumps(matrix, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    HISTORY_PATH.write_text(json.dumps(history, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    subprocess.run(["python3", "tools/build_repository.py"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
