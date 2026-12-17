"""Native clean activation fixtures based on the Omarchy 4.5 reference guest."""
import json
import os
from pathlib import Path
import subprocess
import importlib.machinery
import importlib.util
from unittest.mock import patch
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent


class CleanActivationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.env = dict(os.environ, HOME=str(self.home))
        for key in ("XDG_CONFIG_HOME", "ZDOTDIR", "NVIM_APPNAME"):
            self.env.pop(key, None)
        self.cli("install", "--profile", "full", "--apply")

    def cli(self, *args, success=True, setup=False):
        command = ["bash", str(ROOT / "install.sh")] if setup else ["python3", str(ROOT / "bin/elkashyel")]
        r = subprocess.run(command + list(args), env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, success, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def put(self, rel, data):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
        return p

    def files(self, rel):
        return {str(p.relative_to(self.home)): p.read_bytes() for p in (self.home / rel).rglob("*") if p.is_file()}

    def hypr(self):
        self.put(".config/hypr/hyprland.lua", 'require("hypr.looknfeel")\n')
        return self.put(".config/hypr/looknfeel.lua",
                        "-- Change the default Omarchy look'n'feel.\n\n-- hl.config({})\n")

    def shell(self):
        p = self.home / ".config/omarchy/plugins"
        p.mkdir(parents=True, exist_ok=True)
        cfg = {
            "version": 1, "idle": {"screensaver": 150, "lock": 300},
            "bar": {"position": "top", "background": "opaque", "layout": {
                "left": [{"id": "omarchy.menu"}, {"id": "omarchy.workspaces"}],
                "center": [{"id": "omarchy.clock", "format": "dddd HH:mm"}],
                "right": [{"id": "omarchy.audio"}, {"id": "omarchy.power"}]}},
            "dock": {"pinned": ["foot"]}, "plugins": [],
        }
        self.put(".config/omarchy/extensions/omarchy-menu.jsonc",
                 '{\n // native extension comment\n "personal": {"label": "Personal", "action": "https://example.org/a//b"},\n}\n')
        return self.put(".config/omarchy/shell.json", json.dumps(cfg))

    def nvim(self):
        lazy = {"extras": ["lazyvim.plugins.extras.editor.neo-tree"], "version": 8,
                "install_version": 8, "news": {"NEWS.md": "10960"}}
        self.put(".config/nvim/lua/config/options.lua", 'require("config.remote_clipboard").setup()\n')
        self.put(".config/nvim/lua/config/keymaps.lua", "-- native mappings\n")
        return self.put(".config/nvim/lazyvim.json", json.dumps(lazy))

    def activate(self, name, *args, success=True):
        return self.cli("activate", "--component", name, "--clean", *args, success=success)

    def test_clean_flag_restricted(self):
        self.cli("install", "--clean", success=False)
        self.cli("activate", "--component", "fastfetch", "--clean", success=False)
        self.cli("deactivate", "--component", "shell", "--clean", success=False)

    def test_native_hypr_append_repeat_restore(self):
        p = self.hypr()
        p.chmod(0o640)
        old = p.read_bytes()
        self.cli("activate", "--component", "hyprland", success=False)
        self.activate("hyprland", "--dry-run")
        self.assertEqual(p.read_bytes(), old)
        self.activate("hyprland", "--apply")
        self.assertTrue(p.read_bytes().startswith(old))
        self.assertIn(b"-- BEGIN ELKASHYEL MOTION", p.read_bytes())
        self.assertIn("Already active", self.activate("hyprland", "--apply"))
        self.cli("deactivate", "--component", "hyprland", "--apply")
        self.assertEqual(p.read_bytes(), old)
        self.assertEqual(p.stat().st_mode & 0o777, 0o640)

    def test_hypr_refuses_executable_custom_code(self):
        p = self.hypr()
        p.write_bytes(p.read_bytes() + b"hl.config({})\n")
        old = p.read_bytes()
        self.activate("hyprland", "--apply", success=False)
        self.assertEqual(p.read_bytes(), old)

    def test_hypr_refuses_missing_import_and_block_comment(self):
        p = self.hypr()
        self.put(".config/hypr/hyprland.lua", "-- require skipped\n")
        self.activate("hyprland", "--apply", success=False)
        self.put(".config/hypr/hyprland.lua", 'require("hypr.looknfeel")\n')
        p.write_bytes(p.read_bytes() + b"--[[ unterminated\n")
        self.activate("hyprland", "--apply", success=False)

    def test_clean_shell_preserves_native_entries_and_reverses(self):
        p = self.shell()
        old = self.files(".config/omarchy")
        self.cli("activate", "--component", "shell", success=False)
        self.activate("shell", "--dry-run")
        self.assertEqual(self.files(".config/omarchy"), old)
        self.activate("shell", "--apply")
        cfg = json.loads(p.read_text())
        expected = json.loads(old[".config/omarchy/shell.json"])
        expected["bar"]["layout"]["left"][0]["id"] = "elkashyel.menu"
        expected["bar"]["layout"]["left"][1]["id"] = "elkashyel.workspaces"
        expected["bar"]["layout"]["center"][0]["id"] = "elkashyel.clock"
        expected["bar"]["background"] = "glassy"
        expected["disabledPlugins"] = ["omarchy.menu"]
        expected["cloneSourceRestores"] = ["elkashyel.menu"]
        self.assertEqual(cfg, expected)
        self.assertTrue((self.home / ".config/omarchy/plugins/elkashyel.menu/manifest.json").is_file())
        ext = (self.home / ".config/omarchy/extensions/omarchy-menu.jsonc").read_bytes()
        self.assertIn(b'// native extension comment', ext)
        self.assertIn(b'https://example.org/a//b', ext)
        self.assertIn(b'"elkashyel-engineering"', ext)
        self.assertIn("Already active", self.activate("shell", "--apply"))
        self.cli("deactivate", "--component", "shell", "--apply")
        self.assertEqual(self.files(".config/omarchy"), old)
        # Empty directories left by rollback are safe to reuse.
        self.activate("shell", "--apply")
        self.cli("rollback", "--apply")
        self.assertEqual(self.files(".config/omarchy"), old)

    def test_shell_refuses_conflicting_extension_and_duplicate_jsonc(self):
        self.shell()
        for native in ('{"root": {"label": "My own menu"}}', '{"a": {}, "a": {}}'):
            self.put(".config/omarchy/extensions/omarchy-menu.jsonc", native)
            old = self.files(".config/omarchy")
            self.activate("shell", "--apply", success=False)
            self.assertEqual(self.files(".config/omarchy"), old)

    def test_shell_refuses_existing_plugins(self):
        self.shell()
        self.put(".config/omarchy/plugins/custom/manifest.json", "{}")
        old = self.files(".config/omarchy")
        self.activate("shell", "--apply", success=False)
        self.assertEqual(self.files(".config/omarchy"), old)

    def test_shell_refuses_duplicate_widget_or_disabled_source(self):
        p = self.shell()
        cfg = json.loads(p.read_text())
        for modification in ("duplicate", "disabled"):
            c = json.loads(json.dumps(cfg))
            if modification == "duplicate":
                c["bar"]["layout"]["left"].append({"id": "omarchy.clock"})
            else:
                c["disabledPlugins"] = ["omarchy.menu"]
            p.write_text(json.dumps(c))
            old = self.files(".config/omarchy")
            self.activate("shell", "--apply", success=False)
            self.assertEqual(self.files(".config/omarchy"), old)

    def test_shell_refuses_tampered_staged_source(self):
        self.shell()
        self.put(".config/elkashyel/overlays/omarchy/plugins/elkashyel.menu/manifest.json", "{}")
        old = self.files(".config/omarchy")
        self.activate("shell", "--apply", success=False)
        self.assertEqual(self.files(".config/omarchy"), old)

    def test_lazyvim_clean_adds_only_missing_extras_and_reverses(self):
        p = self.nvim()
        old = self.files(".config/nvim")
        self.cli("activate", "--component", "nvim", success=False)
        self.activate("nvim", "--dry-run")
        self.assertEqual(self.files(".config/nvim"), old)
        self.activate("nvim", "--apply")
        cfg = json.loads(p.read_text())
        self.assertEqual(cfg["extras"], ["lazyvim.plugins.extras.editor.neo-tree",
            "lazyvim.plugins.extras.ai.claudecode", "lazyvim.plugins.extras.lang.angular"])
        self.assertEqual(cfg["news"], {"NEWS.md": "10960"})
        self.assertIn(b'remote_clipboard', (self.home / ".config/nvim/lua/config/options.lua").read_bytes())
        self.assertIn("Already active", self.activate("nvim", "--apply"))
        self.cli("deactivate", "--component", "nvim", "--apply")
        self.assertEqual(self.files(".config/nvim"), old)

    def test_lazyvim_clean_refuses_legacy_and_invalid_extras(self):
        p = self.nvim()
        cfg = json.loads(p.read_text())
        cfg["extras"] = [3]
        p.write_text(json.dumps(cfg))
        self.activate("nvim", "--apply", success=False)
        self.nvim()
        self.put(".config/nvim/lua/plugins/zz-midnight-azure.lua", "-- legacy")
        self.activate("nvim", "--apply", success=False)

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_clean_zsh_preserves_bash_and_reverses(self):
        bashrc = self.put(".bashrc", "# native Bash startup\n")
        profile = self.put(".bash_profile", '[[ -f ~/.bashrc ]] && . ~/.bashrc\n')
        before = (bashrc.read_bytes(), profile.read_bytes())
        zshrc = self.home / ".zshrc"
        self.activate("zsh", "--dry-run")
        self.assertFalse(zshrc.exists())
        self.activate("zsh", "--apply")
        data = zshrc.read_bytes()
        self.assertIn(b"/usr/share/omarchy/default/bash/env-bootstrap", data)
        self.assertNotIn(b"source \"$HOME/.bashrc\"", data)
        self.assertIn(b"mise activate zsh", data)
        self.assertIn(b"starship init zsh", data)
        self.assertLess(data.index(b"interactive.zsh"), data.index(b"starship init zsh"))
        self.assertEqual((bashrc.read_bytes(), profile.read_bytes()), before)
        self.assertIn("Already active", self.activate("zsh", "--apply"))
        self.cli("deactivate", "--component", "zsh", "--apply")
        self.assertFalse(zshrc.exists())
        self.assertEqual((bashrc.read_bytes(), profile.read_bytes()), before)

    def test_clean_zsh_refuses_unmanaged_rc(self):
        p = self.put(".zshrc", "# user configuration\n")
        self.activate("zsh", "--apply", success=False)
        self.assertEqual(p.read_bytes(), b"# user configuration\n")

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_generated_clean_zsh_syntax(self):
        self.activate("zsh", "--apply")
        r = subprocess.run(["zsh", "-n", str(self.home / ".zshrc")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_clean_foot_selects_zsh_without_changing_login(self):
        p = self.put(".config/foot/foot.ini", "[main]\nfont=monospace\n")
        before = p.read_bytes()
        self.activate("foot", "--dry-run")
        self.assertEqual(p.read_bytes(), before)
        self.activate("foot", "--apply")
        self.assertIn(b"[main]\nshell=/usr/bin/zsh\n", p.read_bytes())
        self.cli("deactivate", "--component", "foot", "--apply")
        self.assertEqual(p.read_bytes(), before)

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_clean_core_requires_zsh_selection_for_foot(self):
        self.cli("--clean", "--activate", "foot", "--dry-run", setup=True, success=False)
        self.cli("--clean", "--activate", "core", "--dry-run", setup=True)
        self.cli("--clean", "--activate", "core", "--apply", setup=True)
        self.assertIn(b"shell=/usr/bin/zsh", (self.home / ".config/foot/foot.ini").read_bytes())
        self.assertIn("Setup completed", self.cli("--clean", "--activate", "core", "--apply", setup=True))

    def test_zsh_prerequisite_rejects_missing_or_nonexecutable_file(self):
        for helper in ("elkashyel", "elkashyel-setup"):
            loader = importlib.machinery.SourceFileLoader("test_" + helper, str(ROOT / "bin" / helper))
            spec = importlib.util.spec_from_loader(loader.name, loader)
            module = importlib.util.module_from_spec(spec)
            loader.exec_module(module)
            for exists, executable in ((False, False), (True, False), (True, True)):
                with self.subTest(helper=helper, exists=exists, executable=executable):
                    with patch.object(module.os.path, "isfile", return_value=exists), patch.object(module.os, "access", return_value=executable):
                        if exists and executable:
                            module.require_zsh()
                        else:
                            with self.assertRaisesRegex(ValueError, "/usr/bin/zsh"):
                                module.require_zsh()

    @unittest.skipIf(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Requires a guest without Zsh")
    def test_missing_zsh_refuses_activation_and_preserves_native_files(self):
        foot = self.put(".config/foot/foot.ini", "[main]\nfont=monospace\n")
        tmux = self.put(".config/tmux/tmux.conf", "# native tmux\n")
        before = (foot.read_bytes(), tmux.read_bytes())
        for component in ("zsh", "foot", "tmux"):
            for mode in ("--dry-run", "--apply"):
                flags = ("--clean",) if component != "tmux" else ()
                output = self.cli("activate", "--component", component, *flags, mode, success=False)
                self.assertIn("/usr/bin/zsh", output)
        for mode in ("--dry-run", "--apply"):
            output = self.cli("--clean", "--activate", "core", mode, setup=True, success=False)
            self.assertIn("/usr/bin/zsh", output)
        self.assertEqual((foot.read_bytes(), tmux.read_bytes()), before)
        self.assertFalse((self.home / ".zshrc").exists())
        self.assertFalse((self.home / ".local/state/elkashyel/activation.json").exists())

    def test_unified_clean_plan_and_apply(self):
        self.hypr()
        self.shell()
        self.nvim()
        native = self.put("bin/omarchy", """#!/bin/sh
case "$1 $2" in
  "theme current") cat "$HOME/theme-current" ;;
  "theme set") printf '%s\n' "$3" > "$HOME/theme-current" ;;
  *) exit 1 ;;
esac
""")
        native.chmod(0o755)
        current = self.put("theme-current", "Tokyo Night\n")
        self.env["PATH"] = str(native.parent) + ":" + self.env["PATH"]
        args = ("--clean", "--activate", "hyprland", "--activate", "shell", "--activate", "nvim")
        self.cli(*args, "--dry-run", setup=True)
        self.assertEqual(current.read_text().strip(), "Tokyo Night")
        self.cli(*args, "--apply", setup=True)
        self.assertEqual(current.read_text().strip(), "Elkashyel")
        self.assertIn("Setup completed", self.cli(*args, "--apply", setup=True))
        state = json.loads((self.home / ".local/state/elkashyel/activation.json").read_text())
        self.assertEqual(set(state), {"hyprland", "shell", "nvim"})
        receipt = self.home / ".local/state/elkashyel/theme-preference.json"
        self.assertEqual(json.loads(receipt.read_text())["previous"], "Tokyo Night")
        result = subprocess.run(["python3", str(ROOT / "bin/elkashyel-workstation"), "restore-theme", "--apply"],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(current.read_text().strip(), "Tokyo Night")
        self.assertFalse(receipt.exists())


if __name__ == "__main__":
    unittest.main()
