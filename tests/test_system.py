"""Rootless tests for the exact-content system patch planner."""
import gzip
import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("elkashyel_system", str(ROOT / "bin/elkashyel-system"))
spec = importlib.util.spec_from_loader(loader.name, loader)
system = importlib.util.module_from_spec(spec)
loader.exec_module(system)


class SystemPatchTests(unittest.TestCase):
    def setUp(self):
        self.appearance = (
            "import QtQuick\n" +
            "\n".join(old for old, new in system.VISUAL) +
            "\n\n" + system.ANCHOR + "\n"
        ).encode()
        self.display = ("// unchanged authentication\n" + system.DISPLAY_OLD + "\n").encode()
        self.originals = {"appearance": system.digest(self.appearance),
                          "display": system.digest(self.display)}

    def test_appearance_round_trip(self):
        with patch.object(system, "ORIGINAL", self.originals):
            new = system.patch("appearance", self.appearance)
            self.assertEqual(system.classify("appearance", new), ("elkashyel", self.appearance))
            self.assertEqual(system.reverse("appearance", new), self.appearance)
            self.assertIn(b'Quickshell.env("HOME")', new)
            self.assertIn(b"/.config/elkashyel/fastfetch/logo.png", new)
            self.assertEqual(system.classify("appearance", self.appearance), ("native", self.appearance))

    def test_display_round_trip(self):
        with patch.object(system, "ORIGINAL", self.originals):
            new = system.patch("display", self.display)
            self.assertEqual(system.classify("display", new), ("elkashyel", self.display))
            self.assertIn(b"// unchanged authentication", new)
            self.assertIn(b"omarchy-brightness-keyboard off", new)
            self.assertEqual(system.reverse("display", new), self.display)

    def test_known_preview_migrates_without_using_external_backup(self):
        new = system.patch("appearance", self.appearance)
        legacy = new.replace(
            b'"file://" + Quickshell.env("HOME") + "/.config/elkashyel/fastfetch/logo.png"',
            b'"file:///home/example/.config/midnight-azure/fastfetch/logo.png"',
        ).replace(b"import Quickshell\n", b"")
        with patch.object(system, "ORIGINAL", self.originals), patch.object(
            system, "LEGACY", {"appearance": system.digest(legacy)}
        ):
            self.assertEqual(system.classify("appearance", legacy), ("known-preview", self.appearance))
            self.assertEqual(system.patch("appearance", system.reverse("appearance", legacy)), new)

    def test_unknown_change_inside_presentation_rejected(self):
        new = system.patch("appearance", self.appearance).replace(b'opacity: 0.18', b'opacity: 0.22')
        with patch.object(system, "ORIGINAL", self.originals):
            with self.assertRaises(ValueError):
                system.classify("appearance", new)

    def test_unknown_change_outside_presentation_rejected(self):
        new = system.patch("appearance", self.appearance) + b"// unknown local change\n"
        with patch.object(system, "ORIGINAL", self.originals):
            with self.assertRaises(ValueError):
                system.classify("appearance", new)

    def test_duplicate_anchor_rejected(self):
        with self.assertRaises(ValueError):
            system.patch("display", self.display + system.DISPLAY_OLD.encode())

    def test_missing_import_rejected(self):
        with self.assertRaises(ValueError):
            system.patch("appearance", self.appearance.replace(b"import QtQuick\n", b""))



    def test_missing_mtree_requires_explicit_opt_in(self):
        with patch.object(system, "read_regular", side_effect=FileNotFoundError):
            with self.assertRaises(ValueError):
                system.verify_package_metadata("appearance", system.LOCK_DIR / "LockView.qml", False)

    def test_missing_mtree_accepts_exact_pinned_description_only(self):
        desc = ("%DESC%\n" + system.PINNED_DESCRIPTION + "\n\n").encode()
        with patch.object(system, "read_regular", side_effect=[FileNotFoundError(), desc]):
            self.assertEqual(system.verify_package_metadata(
                "appearance", system.LOCK_DIR / "LockView.qml", True), "upstream-pin")
        with patch.object(system, "read_regular", side_effect=[FileNotFoundError(), b"%DESC%\nOther revision\n"]):
            with self.assertRaises(ValueError):
                system.verify_package_metadata("appearance", system.LOCK_DIR / "LockView.qml", True)

    def test_present_invalid_mtree_never_falls_back(self):
        with patch.object(system, "read_regular", return_value=gzip.compress(b"./unknown sha256digest=bad\n")):
            with self.assertRaises(ValueError):
                system.verify_package_metadata("appearance", system.LOCK_DIR / "LockView.qml", True)

    def test_present_valid_mtree(self):
        path = system.LOCK_DIR / "LockView.qml"
        data = gzip.compress(("./" + str(path).lstrip("/") + " sha256digest=" +
                              system.ORIGINAL["appearance"] + "\n").encode())
        with patch.object(system, "read_regular", return_value=data):
            self.assertEqual(system.verify_package_metadata("appearance", path, False), "mtree")

if __name__ == "__main__":
    unittest.main()
