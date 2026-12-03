"""Offline integration contracts; never invoke Ignideck or provider services."""
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("elkashyel_ignideck", str(ROOT / "bin/elkashyel-ignideck"))
spec = importlib.util.spec_from_loader(loader.name, loader)
integration = importlib.util.module_from_spec(spec)
loader.exec_module(integration)


class IgnideckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.p = integration.paths(self.home)

    def test_exact_release_pin(self):
        self.assertEqual(integration.PIN["release"], "v0.1.0-alpha.1")
        self.assertRegex(integration.PIN["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(integration.PIN["repository"], "https://github.com/dannysequeira-dev/ignideck.git")

    def test_missing_checkout_is_read_only(self):
        with patch.object(integration, "git") as git:
            self.assertEqual(integration.checkout_status(self.p["checkout"]), "missing")
            self.assertEqual(integration.ownership(self.p), "new")
            self.assertEqual(list(self.home.iterdir()), [])
            git.assert_not_called()

    def test_safe_path_rejects_symlinks_and_escape(self):
        link = self.home / "linked"
        link.symlink_to(self.home)
        for path in (link / "checkout", self.home / "../escape", self.home.parent / "escape"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                integration.safe(self.home, path)

    def test_unmanaged_checkout_refused(self):
        target = self.p["checkout"]
        target.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "Unmanaged"):
            integration.checkout_status(target)

    def fake_checkout(self):
        target = self.p["checkout"]
        (target / ".git").mkdir(parents=True)
        (target / "bin").mkdir()
        (target / "bin/ignideck.mjs").write_text("// test fixture")
        pin = integration.PIN
        return target, [pin["repository"], pin["commit"], pin["commit"], "", "H bin/ignideck.mjs"]

    def test_checkout_verified_and_repeated_provision_noop(self):
        target, values = self.fake_checkout()
        with patch.object(integration, "git", side_effect=values) as git:
            integration.provision(target)
            self.assertEqual(git.call_count, 5)

    def test_checkout_rejects_remote_commit_tag_and_dirty_index(self):
        target, values = self.fake_checkout()
        for index, bad in ((0, "wrong"), (1, "wrong"), (2, "wrong"), (3, "?? .env"), (4, "S bin/ignideck.mjs")):
            with self.subTest(index=index):
                result = values.copy()
                result[index] = bad
                with patch.object(integration, "git", side_effect=result), self.assertRaises(ValueError):
                    integration.checkout_status(target)

    def test_failed_clone_never_publishes_checkout(self):
        with patch.object(integration, "git", side_effect=subprocess.CalledProcessError(1, "git")):
            with self.assertRaises(subprocess.CalledProcessError):
                integration.provision(self.p["checkout"])
        self.assertFalse(self.p["checkout"].exists())
        self.assertEqual(list(self.p["checkout"].parent.iterdir()), [])

    def test_existing_data_and_legacy_refused(self):
        self.p["data"].mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "not owned"):
            integration.ownership(self.p)
        self.p["legacy"].mkdir()
        with self.assertRaisesRegex(ValueError, "Legacy"):
            integration.ownership(self.p)

    def test_receipt_cannot_adopt_another_checkout(self):
        self.p["state"].mkdir(parents=True)
        integration.receipt_path(self.p).write_text(json.dumps({"checkout": "other"}))
        with self.assertRaisesRegex(ValueError, "receipt differs"):
            integration.ownership(self.p)

    def test_native_command_always_excludes_routing_and_rc_writes(self):
        for apply in (True, False):
            cmd = integration.native_command(self.p, apply)
            self.assertIn("omniroute,user-skills", cmd)
            self.assertIn("--shells=", cmd)
            for flag in ("--start-omniroute", "--secrets-file", "--force", "--install-missing"):
                self.assertNotIn(flag, cmd)
            self.assertEqual("--dry-run" in cmd, not apply)
            self.assertEqual("--offline" in cmd, not apply)

    def test_native_preview_does_not_create_receipt(self):
        with patch.object(integration, "checkout_status", return_value="verified"), patch.object(integration.shutil, "which", return_value="/bin/tool"), patch.object(integration.subprocess, "run") as run:
            integration.native(self.p)
        self.assertFalse(self.p["state"].exists())
        self.assertIn("--dry-run", run.call_args.args[0])

    def test_native_failure_retains_ownership_and_no_shell_marker(self):
        self.p["state"].mkdir(parents=True)
        with patch.object(integration, "checkout_status", return_value="verified"), patch.object(integration.shutil, "which", return_value="/bin/tool"), patch.object(integration.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "node")):
            with self.assertRaises(subprocess.CalledProcessError):
                integration.native(self.p, apply=True)
        self.assertEqual(integration.ownership(self.p), "recorded")
        self.assertFalse(self.p["marker"].exists())

    def test_native_resume_preserves_receipt(self):
        self.p["state"].mkdir(parents=True)
        receipt = integration.receipt_path(self.p)
        receipt.write_text(json.dumps(integration.expected_receipt(self.p)))
        before = receipt.read_bytes()
        with patch.object(integration, "checkout_status", return_value="verified"), patch.object(integration.shutil, "which", return_value="/bin/tool"), patch.object(integration.subprocess, "run") as run:
            integration.native(self.p, apply=True, resume=True)
        self.assertIn("--resume", run.call_args.args[0])
        self.assertEqual(receipt.read_bytes(), before)

    def test_shell_marker_is_explicit_idempotent_and_reversible(self):
        with patch.object(integration, "shell_ready"):
            integration.shell_marker(self.p, True)
            self.assertFalse(self.p["marker"].exists())
            integration.shell_marker(self.p, True, True)
            integration.shell_marker(self.p, True, True)
        self.assertEqual(self.p["marker"].read_text(), integration.MARKER)
        integration.shell_marker(self.p, False, True)
        integration.shell_marker(self.p, False, True)
        self.assertFalse(self.p["marker"].exists())

    def test_unowned_marker_not_deleted(self):
        marker = self.p["marker"]
        marker.parent.mkdir(parents=True)
        marker.write_text("user file")
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            integration.shell_marker(self.p, False, True)
        self.assertEqual(marker.read_text(), "user file")

    def test_shell_ready_refuses_routed_run(self):
        self.p["state"].mkdir(parents=True)
        integration.receipt_path(self.p).write_text(json.dumps(integration.expected_receipt(self.p)))
        data = self.p["data"]
        (data / "shell").mkdir(parents=True)
        (data / "state").mkdir()
        (data / "shell/ignideck.sh").write_text("# Generated by Ignideck (bash and zsh).\nIGNIDECK_CLI='" + str(self.p["checkout"] / "bin/ignideck.mjs") + "'\n")
        state = data / "state/install-state.json"
        state.write_text(json.dumps({"run": {"status": "completed", "components": ["omniroute"]}}))
        with patch.object(integration, "checkout_status", return_value="verified"):
            with self.assertRaisesRegex(ValueError, "native-only"):
                integration.shell_ready(self.p)
            state.write_text(json.dumps({"run": {"status": "completed", "components": ["shell"]}}))
            integration.shell_ready(self.p)

    def test_optional_profile_stays_out_of_full(self):
        loader = importlib.machinery.SourceFileLoader("elkashyel_deps_v12", str(ROOT / "bin/elkashyel-deps"))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        deps = importlib.util.module_from_spec(spec)
        loader.exec_module(deps)
        self.assertNotIn("ignideck", deps.select(["full"]))
        self.assertIn("ignideck", deps.select(["full", "ignideck"]))

    @unittest.skipUnless(shutil.which("zsh"), "Zsh not installed")
    def test_shell_hook_opt_in_and_no_duplicate_source(self):
        import os
        shell = (ROOT / "modules/terminal/.config/elkashyel/zsh/interactive.zsh").read_text()
        snippet = shell.split("# Optional Ignideck integration", 1)[1].split("# End optional Ignideck integration", 1)[0]
        snippet = "# Optional Ignideck integration" + snippet
        generated = self.p["data"] / "shell/ignideck.sh"
        generated.parent.mkdir(parents=True)
        generated.write_text("typeset -gi loads=$((loads+1))\nignideck() { :; }\n")
        marker = self.p["marker"]
        marker.parent.mkdir(parents=True)
        env = dict(os.environ, HOME=str(self.home))
        def check(extra):
            result = subprocess.run(["zsh", "-f", "-c", snippet + "\n" + extra], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        check("(( ! $+functions[ignideck] ))")
        marker.write_text(integration.MARKER)
        check(snippet + "\n(( loads == 1 && $+functions[ignideck] ))")


if __name__ == "__main__":
    unittest.main()
