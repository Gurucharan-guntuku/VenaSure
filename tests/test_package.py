"""Hardware-independent integrity and Python syntax checks."""
from pathlib import Path
import ast
import gzip
import tempfile
import unittest
import zipfile
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build import build

class PackageTests(unittest.TestCase):
    def test_original_sources(self):
        for filename, server, depth in (
            ("VenaSure-Depth.pyz", "src/__main__.py", True),
            ("VenaSure-Precision(1).pyz", "legacy/precision_server.py", False),
        ):
            with self.subTest(filename=filename):
                with zipfile.ZipFile(ROOT / "release" / filename) as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertEqual(archive.read("__main__.py"), (ROOT / server).read_bytes())
                    ast.parse(archive.read("__main__.py"))
                    self.assertEqual(gzip.decompress(archive.read("index.html.gz")), (ROOT / "src/index.html").read_bytes())
                    if depth:
                        self.assertEqual(archive.read("depth.html"), (ROOT / "src/depth.html").read_bytes())

    def test_build(self):
        with tempfile.TemporaryDirectory() as folder:
            for depth in (True, False):
                with zipfile.ZipFile(build(Path(folder) / "test.pyz", depth)) as archive:
                    self.assertIsNone(archive.testzip())
                    ast.parse(archive.read("__main__.py"))
                    self.assertEqual(gzip.decompress(archive.read("index.html.gz")), (ROOT / "src/index.html").read_bytes())
                    self.assertEqual("depth.html" in archive.namelist(), depth)

if __name__ == "__main__":
    unittest.main()
