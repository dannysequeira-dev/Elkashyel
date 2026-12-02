"""Offline checks for explicit plugin provisioning and Zsh syntax."""
import importlib.machinery
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("elkashyel_plugins", str(ROOT / "bin/elkashyel-plugins"))
spec = importlib.util.spec_from_loader(loader.name, loader)
plugins = importlib.util.module_from_spec(spec)
loader.exec_module(plugins)


class PluginTests(unittest.TestCase):
    def test_fixed_commit_pins(self):
        for url, revision, entry in plugins.PLUGINS.values():
            self.assertTrue(url.startswith("https://github.com/"))
            self.assertRegex(revision, r"^[0-9a-f]{40}$")
            self.assertNotIn("/", entry)

    def test_missing_status_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(plugins, "git") as git:
            root = plugins.safe_root(Path(tmp))
            self.assertEqual(plugins.status(root, "fzf-git"), "missing")
            self.assertFalse(root.exists())
            git.assert_not_called()

    def test_existing_unmanaged_directory_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "fzf-git").mkdir()
            with self.assertRaisesRegex(ValueError, "Unmanaged"):
                plugins.status(root, "fzf-git")

    def test_symlink_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "fzf-git").symlink_to(root, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                plugins.status(root, "fzf-git")

    def test_modified_checkout_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "fzf-git"
            (target / ".git").mkdir(parents=True)
            url, revision, _ = plugins.PLUGINS["fzf-git"]
            with patch.object(plugins, "git", side_effect=[url, revision, " M fzf-git.sh"]):
                with self.assertRaisesRegex(ValueError, "modified"):
                    plugins.status(root, "fzf-git")

    def test_verified_install_is_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(plugins, "status", return_value="verified"), patch.object(plugins, "git") as git:
                plugins.install(Path(tmp), "fzf-git")
                git.assert_not_called()

    @unittest.skipUnless(shutil.which("zsh"), "Zsh not installed")
    def test_zsh_overlay_parses(self):
        subprocess.run(["zsh", "-n", str(ROOT / "modules/terminal/.config/elkashyel/zsh/interactive.zsh")], check=True)


if __name__ == "__main__":
    unittest.main()
