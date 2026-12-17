"""Unified setup contracts; real local staging tests use disposable homes."""
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("elkashyel_setup", str(ROOT / "bin/elkashyel-setup"))
spec = importlib.util.spec_from_loader(loader.name, loader)
setup = importlib.util.module_from_spec(spec)
loader.exec_module(setup)


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.env = dict(os.environ, HOME=str(self.home))
        for name in ("XDG_CONFIG_HOME", "ZDOTDIR", "NVIM_APPNAME"):
            self.env.pop(name, None)

    def cli(self, *args, success=True):
        result = subprocess.run(["bash", str(ROOT / "install.sh"), *args], cwd=self.home,
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def transactions(self):
        return sorted((self.home / ".local/state/elkashyel/transactions").glob("*.json"))

    def test_default_is_full_local_plan(self):
        args = setup.parse([])
        self.assertEqual(args.profile, "full")
        self.assertFalse(args.apply)
        self.assertEqual(args.components, ())
        for name in ("development_tools", "plugins", "atuin", "direnv", "ignideck", "containers", "select_theme"):
            self.assertFalse(getattr(args, name))

    def test_clean_desktop_defaults_to_theme_and_can_opt_out(self):
        for component in ("hyprland", "shell"):
            args = ("--clean", "--activate", component)
            self.assertTrue(setup.parse(args).select_theme)
            self.assertFalse(setup.parse((*args, "--keep-theme")).select_theme)
        self.assertFalse(setup.parse(["--activate", "hyprland"]).select_theme)
        self.assertFalse(setup.parse(["--clean", "--activate", "nvim"]).select_theme)
        self.assertTrue(setup.parse(["--containers"]).containers)

    def test_containers_and_theme_are_sequenced_after_preflight(self):
        args = setup.parse(["--apply", "--clean", "--activate", "hyprland", "--containers"])
        calls = []
        def record(label, command, **kwargs):
            calls.append(label)
            return ""
        with patch.object(setup, "preflight", return_value=0), \
             patch.object(setup, "stage_plan", return_value=0), \
             patch.object(setup, "activation_plans"), \
             patch.object(setup, "run", side_effect=record):
            setup.apply(args, self.home)
        self.assertEqual(calls, ["Provision container packages", "Activate hyprland", "Select native Elkashyel theme"])

    def test_core_expansion_deduplicates_and_orders(self):
        args = setup.parse(["--activate", "tmux", "--activate", "core", "--activate", "zsh"])
        self.assertEqual(args.components, setup.CORE)

    def test_incompatible_profile_is_rejected(self):
        for profile, component in (("foundation", "nvim"), ("desktop", "zsh"), ("developer", "core")):
            with self.subTest(profile=profile), self.assertRaises(SystemExit):
                setup.parse(["--profile", profile, "--activate", component])

    def test_optional_hooks_require_explicit_zsh(self):
        for flag in ("--ignideck", "--atuin", "--direnv"):
            with self.subTest(flag=flag), self.assertRaises(SystemExit):
                setup.parse([flag])
            self.assertIn("zsh", setup.parse([flag, "--activate", "zsh"]).components)

    def test_apply_dry_run_exclusive(self):
        with self.assertRaises(SystemExit):
            setup.parse(["--apply", "--dry-run"])

    def test_root_refused(self):
        with patch.object(setup.os, "geteuid", return_value=0):
            with self.assertRaisesRegex(ValueError, "never sudo"):
                setup.environment(self.home)

    def test_nonstandard_paths_refused(self):
        with patch.dict(os.environ, {"ZDOTDIR": str(self.home / "other")}):
            with self.assertRaisesRegex(ValueError, "Nonstandard"):
                setup.environment(self.home)

    def test_default_plan_does_not_write_home(self):
        output = self.cli()
        self.assertIn("PLAN ONLY", output)
        self.assertIn("Profile: full", output)
        self.assertIn("Plan complete", output)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_fresh_plan_defers_activation_and_is_read_only(self):
        output = self.cli("--dry-run", "--activate", "fastfetch")
        self.assertIn("DEFER activation checks", output)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_stage_only_and_repeated_apply(self):
        self.cli("--apply")
        self.assertEqual(len(self.transactions()), 1)
        self.assertFalse((self.home / ".zshrc").exists())
        self.assertFalse((self.home / ".config/elkashyel/enable-ignideck").exists())
        self.assertIn("SKIP staging", self.cli("--apply"))
        self.assertEqual(len(self.transactions()), 1)

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_core_activation_and_repeat_on_active_home(self):
        command = ("--apply", "--activate", "core")
        self.cli(*command)
        self.assertEqual(len(self.transactions()), 5)
        state = self.home / ".local/state/elkashyel/activation.json"
        self.assertEqual(set(json.loads(state.read_text())), set(setup.CORE))
        before = (self.home / ".zshrc").read_bytes()
        self.assertIn("SKIP staging", self.cli(*command))
        self.assertEqual(len(self.transactions()), 5)
        self.assertEqual((self.home / ".zshrc").read_bytes(), before)

    def test_unmanaged_stage_conflict_preserved(self):
        path = self.home / ".config/elkashyel/starship.toml"
        path.parent.mkdir(parents=True)
        path.write_text("my configuration")
        self.cli("--apply", "--activate", "core", success=False)
        self.assertEqual(path.read_text(), "my configuration")
        self.assertEqual(self.transactions(), [])

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_all_activation_plans_checked_before_any_activation(self):
        # Hyprland needs the captured legacy blocks; they do not exist here.
        output = self.cli("--apply", "--activate", "core", "--activate", "hyprland", success=False)
        self.assertIn("Setup stopped", output)
        self.assertEqual(len(self.transactions()), 1)  # staging only
        self.assertFalse((self.home / ".zshrc").exists())
        self.assertFalse((self.home / ".local/state/elkashyel/activation.json").exists())
        # A corrected scope can reuse the staged sources.
        self.cli("--apply", "--activate", "core")
        self.assertEqual(len(self.transactions()), 5)

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_active_stage_drift_refused_without_deactivation(self):
        self.cli("--apply", "--activate", "core")
        source = self.home / ".config/elkashyel/starship.toml"
        source.write_text("# earlier managed version\n")
        receipt = self.home / ".local/state/elkashyel/receipt.json"
        owned = json.loads(receipt.read_text())
        owned[".config/elkashyel/starship.toml"] = hashlib.sha256(source.read_bytes()).hexdigest()
        receipt.write_text(json.dumps(owned))
        before = (self.home / ".zshrc").read_bytes()
        output = self.cli("--apply", "--activate", "core", success=False)
        self.assertIn("Staging changes with active components", output)
        self.assertEqual(len(self.transactions()), 5)
        self.assertEqual((self.home / ".zshrc").read_bytes(), before)

    def test_modified_active_target_refused(self):
        self.cli("--apply", "--activate", "zsh")
        target = self.home / ".zshrc"
        target.write_bytes(target.read_bytes() + b"\n# personal edit\n")
        before = target.read_bytes()
        self.cli("--apply", "--activate", "zsh", success=False)
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(len(self.transactions()), 2)

    def test_setup_lock_blocks_parallel_setup(self):
        with setup.lock(self.home):
            with self.assertRaisesRegex(ValueError, "Another"):
                with setup.lock(self.home):
                    pass

    def test_symlink_lock_rejected(self):
        state = self.home / ".local/state/elkashyel"
        state.mkdir(parents=True)
        (state / "setup.lock").symlink_to(self.home / "other")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            with setup.lock(self.home):
                pass

    def test_hook_markers_opt_in_and_preserve_existing_bytes(self):
        path = setup.hook_path(self.home, "atuin")
        self.assertFalse(path.exists())
        with patch.object(setup.shutil, "which", return_value="/bin/atuin"):
            setup.check_hook(self.home, "atuin")
        self.assertFalse(path.exists())
        setup.enable_hook(self.home, "atuin")
        path.write_text("user marker")
        setup.enable_hook(self.home, "atuin")
        self.assertEqual(path.read_text(), "user marker")
        self.assertFalse(setup.hook_path(self.home, "direnv").exists())

    def test_hook_refuses_symlink_and_missing_tool(self):
        path = self.home / ".config/elkashyel/enable-atuin"
        path.parent.mkdir(parents=True)
        path.symlink_to(self.home / "other")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            setup.enable_hook(self.home, "atuin")
        with patch.object(setup.shutil, "which", return_value=None):
            with self.assertRaisesRegex(ValueError, "Missing direnv"):
                setup.check_hook(self.home, "direnv")

    def test_development_and_ignideck_order_without_network(self):
        args = setup.parse(["--apply", "--activate", "zsh", "--development-tools", "--plugins", "--ignideck"])
        calls = []
        def record(label, command, **kwargs):
            calls.append((label, command, kwargs))
            return ""
        with patch.object(setup, "preflight", return_value=0), \
             patch.object(setup, "stage_plan", return_value=0), \
             patch.object(setup, "activation_plans"), \
             patch.object(setup, "run", side_effect=record):
            setup.apply(args, self.home)
        labels = [c[0] for c in calls]
        self.assertLess(labels.index("Provision pinned fnm"), labels.index("Provision pinned Node, pnpm and .NET"))
        self.assertLess(labels.index("Review native Ignideck plan"), labels.index("Apply native Ignideck"))
        self.assertLess(labels.index("Apply native Ignideck"), labels.index("Activate zsh"))
        self.assertLess(labels.index("Activate zsh"), labels.index("Enable Ignideck Zsh hook"))
        command = calls[labels.index("Provision pinned Node, pnpm and .NET")][1]
        self.assertEqual(command[:4], ["mise", "exec", "aqua:Schniz/fnm@1.39.0", "--"])
        self.assertIn(str(setup.PINS), command)
        for _, command, _ in calls:
            self.assertNotIn("sudo", command)
            self.assertNotIn("--force", command)

    def test_ignideck_preview_deferred_and_routed_state_refused(self):
        with patch.object(setup, "run") as run, patch.object(setup.shutil, "which", return_value="/bin/tool"):
            setup.check_ignideck(self.home)
            self.assertEqual(run.call_count, 1)
            self.assertIn("checkout", run.call_args.args[1])
            self.assertNotIn("native", run.call_args.args[1])
            state = self.home / ".local/share/ignideck/state/install-state.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"run": {"status": "completed", "components": ["omniroute"]}}))
            with self.assertRaisesRegex(ValueError, "Previously routed"):
                setup.check_ignideck(self.home)
            state.write_text(json.dumps({"run": {"status": "failed", "components": ["shell"]}}))
            with self.assertRaisesRegex(ValueError, "Unfinished"):
                setup.check_ignideck(self.home)

    def test_failed_external_step_stops_following_actions(self):
        args = setup.parse(["--apply", "--activate", "zsh", "--plugins", "--ignideck"])
        calls = []
        def record(label, command, **kwargs):
            calls.append(label)
            if label == "Provision pinned shell plugins":
                raise setup.StepFailure("simulated failure")
        with patch.object(setup, "preflight", return_value=0), \
             patch.object(setup, "run", side_effect=record):
            with self.assertRaises(setup.StepFailure):
                setup.apply(args, self.home)
        self.assertEqual(calls, ["Provision pinned shell plugins"])

    def test_unexpected_stage_plan_format_fails_closed(self):
        with patch.object(setup, "run", return_value="unexpected output"):
            with self.assertRaisesRegex(ValueError, "Unexpected configuration plan"):
                setup.stage_plan("full")


if __name__ == "__main__":
    unittest.main()
