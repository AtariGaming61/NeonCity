import unittest
import xml.etree.ElementTree as ET
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "create_appinstaller", Path(__file__).resolve().parents[1] / "packaging" / "create_appinstaller.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
make_appinstaller, NS = module.make_appinstaller, module.NS


class AppInstallerTests(unittest.TestCase):
    def test_metadata(self):
        xml = make_appinstaller("NeonCity.Game", "CN=Example", "0.1.2.0",
                                "https://example.com/game.msix",
                                "https://example.com/game.appinstaller")
        root = ET.fromstring(xml)
        package = root.find(f"{{{NS}}}MainPackage")
        self.assertEqual(package.attrib["Version"], "0.1.2.0")
        self.assertEqual(package.attrib["ProcessorArchitecture"], "x64")
        self.assertIsNotNone(root.find(f"{{{NS}}}UpdateSettings/{{{NS}}}OnLaunch"))

    def test_invalid_version(self):
        with self.assertRaises(ValueError):
            make_appinstaller("Game", "CN=Example", "1.2", "a", "b")
