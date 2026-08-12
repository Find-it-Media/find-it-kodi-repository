import hashlib
import subprocess
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]


class RepositoryTests(unittest.TestCase):
    def test_generated_files_are_current(self):
        subprocess.run(["python3", "tools/build_repository.py", "--check"], cwd=ROOT, check=True)

    def test_checksum_matches_index(self):
        expected = hashlib.md5((ROOT / "addons.xml").read_bytes()).hexdigest()
        self.assertEqual(expected, (ROOT / "addons.xml.md5").read_text().strip())

    def test_every_indexed_addon_has_matching_package(self):
        root = ET.parse(ROOT / "addons.xml").getroot()
        self.assertEqual(3, len(root.findall("addon")))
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


if __name__ == "__main__":
    unittest.main()

