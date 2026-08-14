import hashlib
import json
import subprocess
import unittest
import zipfile
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

from tools.refresh_integrations import parse_index


ROOT = Path(__file__).resolve().parents[1]


class RepositoryTests(unittest.TestCase):
    def test_generated_files_are_current(self):
        subprocess.run(["python3", "tools/build_repository.py", "--check"], cwd=ROOT, check=True)

    def test_local_documentation_links_are_valid(self):
        subprocess.run(["python3", "tools/check_markdown_links.py"], cwd=ROOT, check=True)

    def test_checksum_matches_index(self):
        expected = hashlib.md5((ROOT / "addons.xml").read_bytes()).hexdigest()
        self.assertEqual(expected, (ROOT / "addons.xml.md5").read_text().strip())

    def test_every_indexed_addon_has_matching_package(self):
        root = ET.parse(ROOT / "addons.xml").getroot()
        self.assertEqual(5, len(root.findall("addon")))
        for addon in root.findall("addon"):
            addon_id = addon.get("id")
            version = addon.get("version")
            package = ROOT / addon_id / f"{addon_id}-{version}.zip"
            self.assertTrue(package.is_file(), package)
            with zipfile.ZipFile(package) as archive:
                metadata = [name for name in archive.namelist() if name.endswith("/addon.xml")]
                self.assertEqual(1, len(metadata))
                packaged = ET.fromstring(archive.read(metadata[0]))
                self.assertEqual(addon_id, packaged.get("id"))
                self.assertEqual(version, packaged.get("version"))

    def test_release_matrix_and_immutable_history_match_packages(self):
        matrix = json.loads((ROOT / "release-matrix.json").read_text(encoding="utf-8"))
        history = json.loads((ROOT / "release-history.json").read_text(encoding="utf-8"))
        for addon_id, entry in matrix.items():
            package = ROOT / addon_id / f"{addon_id}-{entry['version']}.zip"
            digest = hashlib.sha256(package.read_bytes()).hexdigest()
            self.assertEqual(entry["sha256"], digest)
            self.assertEqual(history[addon_id][entry["version"]], digest)

    def test_bootstrap_urls_map_to_committed_feed_files(self):
        addon = ET.parse(ROOT / "repository.findit" / "addon.xml").getroot()
        directory = addon.find("./extension[@point='xbmc.addon.repository']/dir")
        self.assertEqual("21.0.0", directory.attrib["minversion"])
        expected = {"info": "addons.xml", "checksum": "addons.xml.md5"}
        for tag, filename in expected.items():
            url = directory.findtext(tag)
            self.assertEqual(filename, Path(urlparse(url).path).name)
            self.assertTrue((ROOT / filename).is_file())
        datadir = directory.findtext("datadir")
        self.assertTrue(datadir.endswith("/main/"))

    def test_every_declared_artwork_path_is_published(self):
        root = ET.parse(ROOT / "addons.xml").getroot()
        for addon in root.findall("addon"):
            addon_id = addon.get("id")
            assets = addon.find("./extension[@point='xbmc.addon.metadata']/assets")
            for kind in ("icon", "fanart"):
                relative = assets.findtext(kind)
                if relative:
                    self.assertTrue((ROOT / addon_id / relative).is_file(), (addon_id, relative))

    def test_integration_catalogue_is_origin_aware(self):
        catalogue = json.loads((ROOT / "integration-catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(1, catalogue["schema"])
        integrations = catalogue["integrations"]
        self.assertEqual(
            {"pvr.iptvsimple", "script.trakt", "service.tvtunes", "plugin.video.tidb"},
            set(integrations),
        )
        self.assertEqual("findit_mirror", integrations["service.tvtunes"]["distribution"])
        self.assertEqual("findit_mirror", integrations["plugin.video.tidb"]["distribution"])
        for addon_id, entry in integrations.items():
            self.assertEqual("21", entry["verified_kodi"])
            self.assertTrue(entry["source"].startswith("https://"), addon_id)
            self.assertTrue(entry["upstream_index"].startswith("https://"), addon_id)

    def test_upstream_index_tolerates_repeated_xml_declarations(self):
        payload = b'''<?xml version="1.0"?><addons>
        <addon id="repository.example" version="1.0.0" />
        <?xml version="1.0"?><addon id="plugin.example" version="2.0.0" />
        </addons>'''
        addon = parse_index(payload, "plugin.example")
        self.assertEqual("2.0.0", addon.get("version"))


if __name__ == "__main__":
    unittest.main()
