"""Offline release inventory contract and failure cases."""
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("release_audit", str(ROOT / "scripts/release-audit.py"))
spec = importlib.util.spec_from_loader(loader.name, loader)
audit = importlib.util.module_from_spec(spec)
loader.exec_module(audit)


class ReleaseAuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for directory in ("modules", "manifests", "bin", ".github", "docs"):
            shutil.copytree(ROOT / directory, self.root / directory, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(ROOT / "manifest.json", self.root / "manifest.json")

    def test_complete_inventory_covers_existing_resources(self):
        result = audit.audit(self.root)
        self.assertEqual(result["managed_resources"], 31)
        self.assertEqual(result["profiles"]["full"], 31)
        self.assertEqual(result["provenance"]["omarchy-upstream"], 11)
        self.assertEqual(result["provenance"]["owner-declared-ai-generated"], 2)

    def test_unlisted_resource_refused(self):
        (self.root / "modules/assets/extra.txt").write_text("unlisted")
        with self.assertRaisesRegex(ValueError, "coverage differs"):
            audit.audit(self.root)

    def test_modified_resource_refused(self):
        path = self.root / "modules/assets/.config/omarchy/themes/elkashyel/colors.toml"
        path.write_text(path.read_text() + "\n# drift")
        with self.assertRaisesRegex(ValueError, "changed since provenance"):
            audit.audit(self.root)

    def test_duplicate_or_traversal_manifest_refused(self):
        path = self.root / "manifest.json"
        data = json.loads(path.read_text())
        data["modules"]["assets"].append(dict(data["modules"]["assets"][0]))
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Duplicate source or target"):
            audit.audit(self.root)
        data["modules"]["assets"].pop()
        data["modules"]["assets"][0]["source"] = "../outside"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Unsafe relative path"):
            audit.audit(self.root)

    def test_modified_license_refused(self):
        path = self.root / "docs/UPSTREAM-NOTICE.txt"
        path.write_text(path.read_text() + "altered")
        with self.assertRaisesRegex(ValueError, "license notice hash differs"):
            audit.audit(self.root)

    def test_symlink_resource_refused(self):
        path = self.root / "modules/assets/.config/omarchy/themes/elkashyel/colors.toml"
        path.unlink()
        path.symlink_to(self.root / "manifest.json")
        with self.assertRaisesRegex(ValueError, "Symlink refused"):
            audit.audit(self.root)


if __name__ == "__main__":
    unittest.main()
