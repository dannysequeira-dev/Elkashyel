"""Container and native theme contracts; no real sudo, Pacman or desktop calls."""
import fcntl
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("elkashyel_workstation", str(ROOT / "bin/elkashyel-workstation"))
spec = importlib.util.spec_from_loader(loader.name, loader)
workstation = importlib.util.module_from_spec(spec)
loader.exec_module(workstation)


class ContainerTests(unittest.TestCase):
    def setUp(self):
        self.all_packages = "".join(name + " 1.0-1\n" for name in workstation.PACKAGES)
        self.plan = "".join(name + " 1.0-1\n" for name in workstation.PACKAGES) + "runc 1.0-1\n"

    def test_complete_installation_is_reused(self):
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation, "command", return_value=self.all_packages) as cmd, \
             patch.object(workstation.subprocess, "run") as run:
            workstation.containers(True)
        run.assert_not_called()
        self.assertEqual([call.args[0] for call in cmd.call_args_list[-4:]],
                         [["/usr/bin/docker", "--version"], ["/usr/bin/docker", "compose", "version"],
                          ["/usr/bin/docker", "buildx", "version"], ["/usr/bin/lazydocker", "--version"]])

    def test_dry_run_never_invokes_sudo(self):
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation, "command", side_effect=["base 1-1\n", "", self.plan]) as cmd, \
             patch.object(workstation.subprocess, "run") as run:
            workstation.containers(False)
        run.assert_not_called()
        self.assertEqual(cmd.call_args_list[2].args[0],
                         [workstation.PACMAN, "-Sp", "--needed", "--print-format", "%n %v", "--", *workstation.PACKAGES])

    def test_apply_installs_only_missing_packages_interactively(self):
        existing = "docker 1.0-1\n"
        missing = workstation.PACKAGES[1:]
        plan = "".join(name + " 1.0-1\n" for name in missing)
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation.sys.stdin, "isatty", return_value=True), \
             patch.object(workstation, "command", side_effect=[existing, "", plan, self.all_packages, "ok", "ok", "ok", "ok"]), \
             patch.object(workstation.subprocess, "run") as run:
            workstation.containers(True)
        run.assert_called_once_with([workstation.SUDO, workstation.PACMAN, "-S", "--needed", "--", *missing], check=True)

    def test_pending_updates_refuse_installation(self):
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation, "command", side_effect=["base 1-1\n", "base 1-1 -> 2-1\n"]), \
             patch.object(workstation.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "Pending system updates"):
                workstation.containers(True)
        run.assert_not_called()

    def test_plan_rejects_existing_package_change(self):
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation, "command", side_effect=["runc 0.9-1\n", "", self.plan]), \
             patch.object(workstation.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "existing package"):
                workstation.containers(True)
        run.assert_not_called()

    def test_incomplete_plan_and_noninteractive_refused(self):
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation, "command", side_effect=["base 1-1\n", "", "docker 1.0-1\n"]):
            with self.assertRaisesRegex(ValueError, "Missing requested packages"):
                workstation.container_plan()
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation.sys.stdin, "isatty", return_value=False), \
             patch.object(workstation, "command", side_effect=["base 1-1\n", "", self.plan]), \
             patch.object(workstation.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "interactive"):
                workstation.containers(True)
        run.assert_not_called()

    def test_bad_pacman_listing_refused(self):
        for text in ("unexpected", "docker 1-1\ndocker 2-1\n", "a b c\n"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                workstation.package_versions(text)

    def test_failed_install_does_not_report_verified(self):
        with patch.object(workstation, "executable", return_value=True), \
             patch.object(workstation.sys.stdin, "isatty", return_value=True), \
             patch.object(workstation, "command", side_effect=["base 1-1\n", "", self.plan]) as cmd, \
             patch.object(workstation.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "pacman")):
            with self.assertRaises(subprocess.CalledProcessError):
                workstation.containers(True)
        self.assertEqual(cmd.call_count, 3)


class ThemeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.current = "Tokyo Night"
        self.changes = []
        self.addCleanup(patch.stopall)
        patch.object(workstation, "native_theme", side_effect=lambda: self.current).start()
        patch.object(workstation, "verify_staged_theme").start()
        patch.object(workstation, "set_native_theme", side_effect=self.set_theme).start()

    def set_theme(self, name):
        self.changes.append(name)
        journal = workstation.read_journal(self.home)
        self.assertIsNotNone(journal)  # recovery record exists before side effects
        self.current = name

    def test_plan_is_read_only(self):
        workstation.theme(self.home, False)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(self.changes, [])

    def test_apply_repeat_and_restore(self):
        workstation.theme(self.home, True)
        state = workstation.read_journal(self.home)
        self.assertEqual(state, {"previous": "Tokyo Night", "target": "Elkashyel", "status": "applied"})
        workstation.theme(self.home, True)
        self.assertEqual(workstation.read_journal(self.home), state)
        self.assertEqual(self.changes, ["Elkashyel"])
        workstation.theme(self.home, False, restore=True)
        self.assertEqual(self.current, "Elkashyel")
        workstation.theme(self.home, True, restore=True)
        self.assertEqual(self.current, "Tokyo Night")
        self.assertIsNone(workstation.read_journal(self.home))

    def test_already_selected_is_not_adopted(self):
        self.current = "elkashyel"
        workstation.theme(self.home, True)
        self.assertEqual(self.changes, [])
        self.assertIsNone(workstation.read_journal(self.home))

    def test_user_theme_drift_refused(self):
        workstation.theme(self.home, True)
        self.current = "Gruvbox"
        for restore in (False, True):
            with self.subTest(restore=restore), self.assertRaisesRegex(ValueError, "changed outside"):
                workstation.theme(self.home, True, restore=restore)
        self.assertEqual(self.current, "Gruvbox")

    def test_interrupted_selection_recovered(self):
        with patch.object(workstation, "set_native_theme", side_effect=subprocess.CalledProcessError(1, "omarchy")):
            with self.assertRaises(subprocess.CalledProcessError):
                workstation.theme(self.home, True)
        self.assertEqual(workstation.read_journal(self.home)["status"], "pending")
        workstation.theme(self.home, True)
        self.assertEqual(workstation.read_journal(self.home)["status"], "applied")
        self.assertEqual(self.current, "Elkashyel")

    def test_interrupted_native_success_reuses_receipt(self):
        workstation.write_journal(self.home, {"previous":"Tokyo Night", "target":"Elkashyel", "status":"pending"})
        self.current = "Elkashyel"
        workstation.theme(self.home, True)
        self.assertEqual(workstation.read_journal(self.home)["status"], "applied")
        self.assertEqual(self.changes, [])

    def test_modified_existing_theme_refused_before_native_change(self):
        with patch.object(workstation, "verify_staged_theme", side_effect=ValueError("modified")):
            with self.assertRaisesRegex(ValueError, "modified"):
                workstation.theme(self.home, True)
        self.assertEqual(self.changes, [])
        self.assertIsNone(workstation.read_journal(self.home))

    def test_theme_refuses_concurrent_configuration_mutation(self):
        lock = self.home / ".local/state/elkashyel/install.lock"
        lock.parent.mkdir(parents=True)
        with lock.open("wb") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(ValueError, "configuration installer"):
                workstation.theme(self.home, True)
        self.assertEqual(self.changes, [])
        self.assertIsNone(workstation.read_journal(self.home))

    def test_symlink_journal_refused(self):
        path = workstation.journal_path(self.home)
        path.parent.mkdir(parents=True)
        path.symlink_to(self.home / "elsewhere")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            workstation.theme(self.home, True)
        self.assertEqual(self.changes, [])


if __name__ == "__main__":
    unittest.main()
