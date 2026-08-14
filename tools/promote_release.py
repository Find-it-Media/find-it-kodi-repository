#!/usr/bin/env python3
"""Promote exact product release ZIPs into the Find It Kodi feed."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
MATRIX_PATH = ROOT / "release-matrix.json"
HISTORY_PATH = ROOT / "release-history.json"
SOURCES = {
    "plugin.video.findit": "Find-it-Media/find-it-kodi-video-plugin",
    "skin.findit": "Find-it-Media/find-it-kodi-skin",
}
CHANNELS = {"plugin.video.findit": "stable", "skin.findit": "preview"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package_identity(path: Path) -> tuple[str, str, str, tuple[str, bytes], tuple[str, bytes]]:
    with zipfile.ZipFile(path) as archive:
        metadata_names = [name for name in archive.namelist() if name.endswith("/addon.xml")]
        if len(metadata_names) != 1:
            raise ValueError(f"{path}: expected exactly one addon.xml")
        metadata = ET.fromstring(archive.read(metadata_names[0]))
        addon_id = metadata.get("id", "")
        version = metadata.get("version", "")
        prefix = addon_id + "/"
        if not addon_id or not version or not all(name.startswith(prefix) for name in archive.namelist()):
            raise ValueError(f"{path}: invalid package identity or top-level directory")
        assets = metadata.find("./extension[@point='xbmc.addon.metadata']/assets")
        icon_path = assets.findtext("icon") if assets is not None else ""
        fanart_path = assets.findtext("fanart") if assets is not None else ""
        if not icon_path or not fanart_path:
            raise ValueError(f"{path}: metadata must declare icon and fanart assets")
        icon = archive.read(prefix + icon_path)
        fanart = archive.read(prefix + fanart_path)
    return addon_id, version, digest(path), (icon_path, icon), (fanart_path, fanart)


def promote(path: Path, changelog: Path | None, matrix: dict, history: dict) -> None:
    addon_id, version, sha256, icon_asset, fanart_asset = package_identity(path)
    if addon_id not in SOURCES:
        raise ValueError(f"{path}: {addon_id!r} is not a promotable Find It product")
    recorded = history.setdefault(addon_id, {}).get(version)
    if recorded and recorded != sha256:
        raise ValueError(
            f"immutable version violation: {addon_id} {version} was already recorded as {recorded}"
        )

    destination_dir = ROOT / addon_id
    destination = destination_dir / f"{addon_id}-{version}.zip"
    destination_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination_dir, delete=False) as staged:
        staged.write(path.read_bytes())
        staged_path = Path(staged.name)
    staged_path.replace(destination)
    for candidate in destination_dir.glob(f"{addon_id}-*.zip"):
        if candidate != destination:
            candidate.unlink()
    icon_path, icon = icon_asset
    fanart_path, fanart = fanart_asset
    for relative, content in ((icon_path, icon), (fanart_path, fanart)):
        asset_target = destination_dir / relative
        asset_target.parent.mkdir(parents=True, exist_ok=True)
        asset_target.write_bytes(content)
    # Stable root previews are kept for README cards and repository browsers.
    (destination_dir / "icon.png").write_bytes(icon)
    (destination_dir / "fanart.jpg").write_bytes(fanart)
    for old in destination_dir.glob("changelog-*.txt"):
        old.unlink()
    change_target = destination_dir / f"changelog-{version}.txt"
    if changelog:
        shutil.copyfile(changelog, change_target)
    else:
        change_target.write_text(f"{addon_id} {version}\n", encoding="utf-8")

    history[addon_id][version] = sha256
    matrix[addon_id] = {
        "channel": CHANNELS[addon_id],
        "sha256": sha256,
        "source": SOURCES[addon_id],
        "tag": f"v{version}",
        "version": version,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plugin-zip", type=Path)
    parser.add_argument("--plugin-changelog", type=Path)
    parser.add_argument("--skin-zip", type=Path)
    parser.add_argument("--skin-changelog", type=Path)
    args = parser.parse_args()
    if not args.plugin_zip and not args.skin_zip:
        parser.error("provide at least one product ZIP")

    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    requested = [path for path in (args.plugin_zip, args.skin_zip) if path]
    # Validate the full batch and every immutable version before changing any
    # feed file. A malformed second product cannot leave the first half-applied.
    for path in requested:
        addon_id, version, sha256, _, _ = package_identity(path)
        if addon_id not in SOURCES:
            raise ValueError(f"{path}: {addon_id!r} is not a promotable Find It product")
        recorded = history.get(addon_id, {}).get(version)
        if recorded and recorded != sha256:
            raise ValueError(
                f"immutable version violation: {addon_id} {version} was already recorded as {recorded}"
            )
    if args.plugin_zip:
        promote(args.plugin_zip, args.plugin_changelog, matrix, history)
    if args.skin_zip:
        promote(args.skin_zip, args.skin_changelog, matrix, history)
    MATRIX_PATH.write_text(json.dumps(matrix, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    HISTORY_PATH.write_text(json.dumps(history, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    subprocess.run(["python3", "tools/build_repository.py"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
