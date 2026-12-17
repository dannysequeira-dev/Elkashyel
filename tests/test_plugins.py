"""Offline checks for explicit plugin provisioning and Zsh syntax."""
import importlib.machinery
import importlib.util
import os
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

    def test_git_environment_is_sanitized(self):
        result = subprocess.CompletedProcess(["git"], 0, stdout="ok")
        with patch.dict(os.environ, {"GIT_DIR":"/unexpected", "GIT_INDEX_FILE":"/unexpected"}), \
             patch.object(plugins.subprocess, "run", return_value=result) as run:
            self.assertEqual(plugins.git("status"), "ok")
        self.assertNotIn("GIT_DIR", run.call_args.kwargs["env"])
        self.assertNotIn("GIT_INDEX_FILE", run.call_args.kwargs["env"])
        self.assertEqual(run.call_args.kwargs["env"]["GIT_OPTIONAL_LOCKS"], "0")
        self.assertIn("core.fsmonitor=false", run.call_args.args[0])

    def test_hidden_index_changes_refused(self):
        for listing in ("S fzf-git.sh", "h fzf-git.sh"):
            with self.subTest(listing=listing), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                target = root / "fzf-git"
                (target / ".git").mkdir(parents=True)
                (target / "fzf-git.sh").write_text("# test stub")
                url, revision, _ = plugins.PLUGINS["fzf-git"]
                with patch.object(plugins, "git", side_effect=[url, revision, "", listing]):
                    with self.assertRaisesRegex(ValueError, "hidden index"):
                        plugins.status(root, "fzf-git")

    def test_verified_install_is_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(plugins, "status", return_value="verified"), patch.object(plugins, "git") as git:
                plugins.install(Path(tmp), "fzf-git")
                git.assert_not_called()

    @unittest.skipUnless(shutil.which("zsh"), "Zsh not installed")
    def test_completion_precedence_preserves_native_widget(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            plugin = home / ".local/share/elkashyel/plugins/fzf-tab/fzf-tab.plugin.zsh"
            plugin.parent.mkdir(parents=True)
            plugin.write_text(
                'typeset -g _ftb_orig_widget="${${$(builtin bindkey "^I")##* }}"\n'
                'zle -N fzf-tab-complete _stub_complete\n'
                '_stub_complete() { :; }\n'
            )
            source = (ROOT / "modules/terminal/.config/elkashyel/zsh/interactive.zsh").read_text()
            start = source.index("    # Omarchy may defer compinit")
            end = source.index("\nfi\n\nif (( $+commands[zoxide]", start)
            # Exercise only the completion block; no actual third-party
            # startup hooks, credentials, runtimes or network access.
            snippet = source[start:end]
            script = """
set -e
bindkey -e
_omarchy-route-complete-or-expand() { :; }
zle -N _omarchy-route-complete-or-expand
_omarchy-bind-tab-completion() { bindkey '^I' _omarchy-route-complete-or-expand; }
autoload -Uz add-zsh-hook
add-zsh-hook precmd _omarchy-bind-tab-completion
""" + snippet + """
[[ $_ftb_orig_widget == _omarchy-route-complete-or-expand ]]
(( $+functions[compdef] ))
for hook in $precmd_functions; do "$hook"; done
[[ $(bindkey -M emacs '^I') == *' fzf-tab-complete' ]]
unset _ftb_orig_widget
for hook in $precmd_functions; do "$hook"; done
[[ $(bindkey -M emacs '^I') == *' _omarchy-route-complete-or-expand' ]]
"""
            result = subprocess.run(["zsh", "-f", "-c", script],
                                    env=dict(os.environ, HOME=tmp),
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("zsh"), "Zsh not installed")
    def test_zsh_overlay_parses(self):
        subprocess.run(["zsh", "-n", str(ROOT / "modules/terminal/.config/elkashyel/zsh/interactive.zsh")], check=True)


if __name__ == "__main__":
    unittest.main()
