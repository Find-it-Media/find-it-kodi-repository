#!/usr/bin/env python3
"""Build and verify the deterministic Find It Kodi repository index."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ADDONS = ("plugin.video.findit", "plugin.video.tidb", "repository.findit", "service.tvtunes", "skin.findit")
ZIP_TIMESTAMP = (2026, 1, 1, 0, 0, 0)


def addon_from_zip(path: Path) -> ET.Element:
    with zipfile.ZipFile(path) as archive:
        members = [name for name in archive.namelist() if name.endswith("/addon.xml")]
        if len(members) != 1:
            raise ValueError(f"{path}: expected exactly one addon.xml")
        addon = ET.fromstring(archive.read(members[0]))
    expected = path.parent.name
    if addon.get("id") != expected:
        raise ValueError(f"{path}: add-on id {addon.get('id')!r} does not match {expected!r}")
    if path.name != f"{expected}-{addon.get('version')}.zip":
        raise ValueError(f"{path}: package filename does not match add-on version")
    return addon


def deterministic_zip(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(source.rglob("*")):
            if not path.is_file() or path.suffix == ".zip":
                continue
            relative = Path(source.name) / path.relative_to(source)
            info = zipfile.ZipInfo(relative.as_posix(), ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())


def latest_package(addon_id: str) -> Path:
    packages = sorted((ROOT / addon_id).glob(f"{addon_id}-*.zip"))
    if len(packages) != 1:
        raise ValueError(f"{addon_id}: expected exactly one versioned package")
    return packages[0]


def render_index() -> bytes:
    root = ET.Element("addons")
    for addon_id in ADDONS:
        root.append(addon_from_zip(latest_package(addon_id)))
    ET.indent(root, space="    ")
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8") + b"\n"


def expected_outputs() -> dict[Path, bytes]:
    index = render_index()
    checksum = hashlib.md5(index).hexdigest().encode() + b"\n"
    sums = []
    for addon_id in ADDONS:
        package = latest_package(addon_id)
        sums.append(f"{hashlib.sha256(package.read_bytes()).hexdigest()}  {package.relative_to(ROOT)}")
    return {
        ROOT / "addons.xml": index,
        ROOT / "addons.xml.md5": checksum,
        ROOT / "SHA256SUMS": ("\n".join(sums) + "\n").encode(),
    }


def build() -> None:
    repository = ROOT / "repository.findit"
    metadata = ET.parse(repository / "addon.xml").getroot()
    package = repository / f"repository.findit-{metadata.get('version')}.zip"
    deterministic_zip(repository, package)
    for path, content in expected_outputs().items():
        path.write_bytes(content)


def check() -> None:
    repository = ROOT / "repository.findit"
    metadata = ET.parse(repository / "addon.xml").getroot()
    package = repository / f"repository.findit-{metadata.get('version')}.zip"
    with tempfile.TemporaryDirectory() as directory:
        candidate = Path(directory) / package.name
        deterministic_zip(repository, candidate)
        if not package.exists() or package.read_bytes() != candidate.read_bytes():
            raise SystemExit("repository bootstrap ZIP is stale; run tools/build_repository.py")
    for path, content in expected_outputs().items():
        if not path.exists() or path.read_bytes() != content:
            raise SystemExit(f"{path.name} is stale; run tools/build_repository.py")
    matrix = json.loads((ROOT / "release-matrix.json").read_text(encoding="utf-8"))
    history = json.loads((ROOT / "release-history.json").read_text(encoding="utf-8"))
    for addon_id in ADDONS:
        package = latest_package(addon_id)
        addon = addon_from_zip(package)
        version = addon.get("version")
        sha256 = hashlib.sha256(package.read_bytes()).hexdigest()
        entry = matrix.get(addon_id, {})
        if entry.get("version") != version or entry.get("sha256") != sha256:
            raise SystemExit(f"release-matrix.json disagrees with {package.name}")
        if history.get(addon_id, {}).get(version) != sha256:
            raise SystemExit(f"release-history.json does not lock {package.name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verify committed generated files")
    args = parser.parse_args()
    check() if args.check else build()


if __name__ == "__main__":
    main()
