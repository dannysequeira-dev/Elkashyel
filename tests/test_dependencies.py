"""Offline tests for dependency profiles, inventory and install plans."""
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("elkashyel_deps", str(ROOT / "bin/elkashyel-deps"))
spec = importlib.util.spec_from_loader(loader.name, loader)
deps = importlib.util.module_from_spec(spec)
loader.exec_module(deps)


class DependencyTests(unittest.TestCase):
    def test_full_includes_both_agents_not_ignideck(self):
        groups = deps.select(["full"])
        self.assertIn("ai", groups)
        self.assertNotIn("ignideck", groups)
        self.assertEqual(deps.COMMANDS["ai"], ("claude", "codex"))
        self.assertIn("ignideck", deps.select(["full", "ignideck"]))

    def test_profiles_additive_without_duplicates(self):
        groups = deps.select(["foundation", "developer", "ai", "containers"])
        self.assertEqual(len(groups), len(set(groups)))
        self.assertIn("developer", groups)

    def test_exact_pins_and_fixed_backend(self):
        groups = deps.select(["ai"])
        pins = deps.parse_pins(["node=24.0.0", "codex=1.2.3", "java=temurin-21.0.9+10"], groups)
        result = deps.plan(groups, pins, {"packages": {}, "commands": {}})
        self.assertEqual(result["mise_install"], ["mise", "install",
                         "core:java@temurin-21.0.9+10", "aqua:openai/codex@1.2.3"])
        self.assertEqual(result["fnm_install"], ["fnm", "install", "24.0.0"])

    def test_pins_reject_floating_and_unsafe_versions(self):
        groups = deps.select(["full"])
        for value in ("node=latest", "node=24", "node=24.0", "node=24.0.0;id",
                      "node=https://example.org", "node=24.0.0/../../x",
                      "npm:unknown=1.2.3", "node=--force"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                deps.parse_pins([value], groups)

    def test_duplicate_and_out_of_profile_pins(self):
        with self.assertRaises(ValueError):
            deps.parse_pins(["node=24.0.0", "node=24.0.1"], deps.select(["developer"]))
        with self.assertRaises(ValueError):
            deps.parse_pins(["codex=1.2.3"], deps.select(["foundation"]))

    def test_plan_never_automates_system_packages_or_login(self):
        groups = deps.select(["full"])
        result = deps.plan(groups, {}, {"packages": {"docker": "missing", "git": "installed"},
                                       "commands": {"codex": "not-on-path"}})
        self.assertEqual(result["mise_install"], [])
        self.assertEqual(result["missing_package_candidates"], ["docker"])
        self.assertNotIn("pacman -Syu", result["manual"][0])
        self.assertNotIn("git", result["manual"][0])
        self.assertTrue(any("login" in line.lower() for line in result["manual"]))

    def test_existing_alternative_providers_not_recommended_for_replacement(self):
        result = deps.plan(deps.select(["full"]), {}, {
            "packages": {"github-cli": "missing", "mise": "missing", "docker": "missing",
                         "docker-compose": "missing", "git": "installed"},
            "commands": {"gh": "on-path", "mise": "on-path", "docker": "not-on-path",
                         "docker-compose": "not-on-path"},
        })
        self.assertEqual(result["alternative_providers"], ["github-cli", "mise"])
        self.assertEqual(result["missing_package_candidates"], ["docker", "docker-compose"])
        self.assertTrue(all("pacman -Syu" not in line for line in result["manual"]))

    def test_pins_file_rejects_duplicate_and_non_string(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pins.json"
            path.write_text('{"node":"24.0.0","node":"24.0.1"}')
            with self.assertRaises(ValueError):
                deps.read_pins(path)
            path.write_text(json.dumps({"node": 24}))
            with self.assertRaises(ValueError):
                deps.read_pins(path)
            path.write_text(json.dumps({"node": "24.0.0"}))
            self.assertEqual(deps.read_pins(path), ["node=24.0.0"])

    def test_inventory_without_pacman_does_not_claim_packages_missing(self):
        with patch.object(deps.Path, "is_file", return_value=False), \
             patch.object(deps.shutil, "which", return_value=None), \
             patch.object(deps.subprocess, "run") as run:
            result = deps.inventory(deps.select(["foundation"]))
            self.assertEqual(set(result["packages"].values()), {"unknown"})
            self.assertEqual(set(result["commands"].values()), {"not-on-path"})
            run.assert_not_called()

    def test_dry_run_never_invokes_installer(self):
        with patch.object(deps.os, "geteuid", return_value=1000), \
             patch.object(deps, "inventory", return_value={"packages": {}, "commands": {}}), \
             patch.object(deps.subprocess, "run") as run, \
             patch("sys.argv", ["elkashyel-deps", "install", "--profile", "ai",
                                "--pin", "codex=1.2.3", "--dry-run"]):
            deps.main()
            run.assert_not_called()

    def test_apply_only_runs_explicit_user_install(self):
        with patch.object(deps.os, "geteuid", return_value=1000), \
             patch.object(deps, "inventory", return_value={"packages": {}, "commands": {}}), \
             patch.object(deps.shutil, "which", return_value="/usr/bin/fnm"), \
             patch.object(deps.subprocess, "run") as run, \
             patch("sys.argv", ["elkashyel-deps", "install", "--profile", "developer",
                                "--pin", "node=24.0.0", "--apply"]):
            deps.main()
            run.assert_called_once_with(["fnm", "install", "24.0.0"],
                                        cwd=Path.home(), check=True)

    def test_fnm_bootstrap_and_node_are_separate(self):
        groups = deps.select(["developer"])
        pins = deps.parse_pins(["fnm=1.39.0", "node=24.23.0"], groups)
        result = deps.plan(groups, pins, {"packages": {}, "commands": {}})
        self.assertEqual(result["mise_install"], ["mise", "install", "aqua:Schniz/fnm@1.39.0"])
        self.assertEqual(result["fnm_install"], ["fnm", "install", "24.23.0"])
        with patch.object(deps.os, "geteuid", return_value=1000), \
             patch.object(deps, "inventory", return_value={"packages": {}, "commands": {}}), \
             patch.object(deps.shutil, "which", return_value=None), \
             patch.object(deps.subprocess, "run") as run, \
             patch("sys.argv", ["elkashyel-deps", "install", "--profile", "developer",
                                "--pin", "node=24.23.0", "--apply"]):
            with self.assertRaisesRegex(ValueError, "fnm is not on PATH"):
                deps.main()
            run.assert_not_called()

    def test_node_pin_rejects_ranges_and_vendor_suffixes(self):
        for version in ("24", "24.0.0-rc.1", "v-24.0.0", "24.0.0+build"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                deps.parse_pins(["node=" + version], deps.select(["developer"]))

    def test_container_inventory_covers_plugins_and_preserves_privilege_boundary(self):
        groups = deps.select(["containers"])
        self.assertIn("docker-buildx", deps.PACKAGES["containers"])
        self.assertIn("lazydocker", deps.COMMANDS["containers"])
        self.assertNotIn("docker-buildx", deps.COMMANDS["containers"])
        result = deps.plan(groups, {}, {"packages": {"docker-buildx": "missing"},
                                       "commands": {}})
        self.assertEqual(result["missing_package_candidates"], ["docker-buildx"])
        self.assertEqual(result["mise_install"], [])
        self.assertEqual(result["fnm_install"], [])
        self.assertTrue(any("Rootless" in line for line in result["manual"]))

    def test_productivity_profile_and_package_aliases(self):
        groups = deps.select(["full", "productivity"])
        self.assertEqual(groups.count("productivity"), 1)
        self.assertEqual(set(deps.PACKAGES["productivity"]) - {"git-delta", "tealdeer", "go-yq"},
                         set(deps.COMMANDS["productivity"]) - {"delta", "tldr", "yq", "thefuck"})
        result = deps.plan(groups, {}, {
            "packages": {"git-delta": "missing", "tealdeer": "missing",
                         "go-yq": "missing", "dive": "missing"},
            "commands": {"delta": "on-path", "tldr": "on-path", "yq": "on-path"},
        })
        self.assertEqual(result["alternative_providers"], ["git-delta", "tealdeer", "go-yq"])
        self.assertEqual(result["missing_package_candidates"], ["dive"])
        self.assertEqual(result["mise_install"], [])
        self.assertTrue(any("go-yq" in line for line in result["manual"]))

    def test_root_is_refused_even_for_plan(self):
        with patch.object(deps.os, "geteuid", return_value=0), \
             patch("sys.argv", ["elkashyel-deps", "doctor"]), \
             patch.object(deps, "inventory") as inventory:
            with self.assertRaises(SystemExit):
                deps.main()
            inventory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
