import os
import json
import base64
import stat
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.env = dict(os.environ, HOME=str(self.home))
        self.env.pop("XDG_CONFIG_HOME", None)
        self.env.pop("NVIM_APPNAME", None)
    def tearDown(self):
        self.tmp.cleanup()
    def run_cli(self, *args, success=True):
        result = subprocess.run(['python3', str(ROOT/'bin/elkashyel'), *args], env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout
    def test_targeted_zsh_update_preserves_other_activations_and_rolls_back(self):
        import hashlib
        self.run_cli('install', '--apply')
        self.run_cli('activate', '--component', 'zsh', '--apply')
        self.run_cli('activate', '--component', 'fastfetch', '--apply')
        rel = '.config/elkashyel/zsh/interactive.zsh'
        source = self.home / rel
        receipt = self.home / '.local/state/elkashyel/receipt.json'
        activation = self.home / '.local/state/elkashyel/activation.json'
        # Simulate a previous legitimate managed version.
        old = b'# previous managed shell source\n'
        source.write_bytes(old)
        owned = json.loads(receipt.read_text())
        owned[rel] = hashlib.sha256(old).hexdigest()
        receipt.write_text(json.dumps(owned))
        prior_receipt = receipt.read_bytes()
        prior_activation = activation.read_bytes()
        prior_hook = (self.home / '.zshrc').read_bytes()
        fastfetch = (self.home / '.config/fastfetch/config.jsonc').read_bytes()
        self.assertIn('1 change(s)', self.run_cli('update', '--component', 'zsh'))
        self.assertEqual(source.read_bytes(), old)
        self.run_cli('update', '--component', 'zsh', '--apply')
        self.assertEqual(source.read_bytes(), (ROOT / 'modules/terminal' / rel).read_bytes())
        self.assertEqual(activation.read_bytes(), prior_activation)
        self.assertEqual((self.home / '.zshrc').read_bytes(), prior_hook)
        self.assertEqual((self.home / '.config/fastfetch/config.jsonc').read_bytes(), fastfetch)
        self.assertIn('0 change(s)', self.run_cli('update', '--component', 'zsh', '--apply'))
        self.run_cli('rollback', '--apply')
        self.assertEqual(source.read_bytes(), old)
        self.assertEqual(receipt.read_bytes(), prior_receipt)
        self.assertEqual(activation.read_bytes(), prior_activation)

    def test_targeted_zsh_refuses_inactive_modified_source_or_hook(self):
        self.run_cli('install', '--apply')
        self.run_cli('update', '--component', 'zsh', '--apply', success=False)
        self.run_cli('activate', '--component', 'zsh', '--apply')
        hook = self.home / '.zshrc'
        original = hook.read_bytes()
        hook.write_bytes(original + b'\n# edited\n')
        self.run_cli('update', '--component', 'zsh', success=False)
        hook.write_bytes(original)
        (self.home / '.config/elkashyel/zsh/interactive.zsh').write_text('local modification')
        self.run_cli('update', '--component', 'zsh', '--apply', success=False)
        self.run_cli('update', '--component', 'foot', success=False)
        self.run_cli('update', '--component', 'zsh', '--profile', 'full', success=False)

    def test_plan_is_read_only(self):
        self.run_cli('install')
        self.assertEqual(list(self.home.iterdir()), [])
    def test_install_repeat_uninstall(self):
        self.run_cli('install','--apply')
        logo = self.home/'.config/elkashyel/fastfetch/logo.png'
        self.assertTrue(logo.is_file())
        self.assertIn(str(self.home), (logo.parent/'config.jsonc').read_text())
        self.assertIn('0 change(s)', self.run_cli('install','--apply'))
        self.assertIn('0 change(s)', self.run_cli('update','--apply'))
        self.run_cli('uninstall','--apply')
        self.assertFalse(logo.exists())
    def test_theme_preference_blocks_asset_removal_and_rollback(self):
        self.run_cli("install", "--apply")
        journal = self.home / ".local/state/elkashyel/theme-preference.json"
        journal.write_text(json.dumps({"previous":"Tokyo Night","target":"Elkashyel","status":"applied"}))
        theme = self.home / ".config/omarchy/themes/elkashyel/colors.toml"
        before = theme.read_bytes()
        self.assertIn("0 change(s)", self.run_cli("doctor"))
        for command in ("uninstall", "rollback"):
            for mode in ("--dry-run", "--apply"):
                self.run_cli(command, mode, success=False)
                self.assertEqual(theme.read_bytes(), before)
        self.assertEqual(len(self.transactions()), 1)
        journal.unlink()  # simulate successful separate preference restoration
        self.run_cli("rollback", "--apply")
        self.assertFalse(theme.exists())

    def test_installer_lock_refuses_fifo_without_blocking(self):
        lock = self.home / ".local/state/elkashyel/install.lock"
        lock.parent.mkdir(parents=True)
        os.mkfifo(lock)
        result = subprocess.run(["python3", str(ROOT / "bin/elkashyel"), "install", "--apply"],
                                env=self.env, capture_output=True, text=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("regular file", result.stderr)
        self.assertFalse((self.home / ".config").exists())

    def test_conflict(self):
        path=self.home/'.config/elkashyel/starship.toml'
        path.parent.mkdir(parents=True)
        path.write_text('user config')
        self.run_cli('install','--apply',success=False)
        self.assertEqual(path.read_text(),'user config')
        self.assertFalse((path.parent/'fastfetch/logo.png').exists())
    def test_modified_managed_file(self):
        self.run_cli('install','--apply')
        path=self.home/'.config/elkashyel/starship.toml'
        path.write_text('user edit')
        self.run_cli('uninstall','--apply',success=False)
        self.assertEqual(path.read_text(),'user edit')
    def test_symlink(self):
        (self.home/'.config').symlink_to('/tmp')
        self.run_cli('install','--apply',success=False)

    def transactions(self):
        return sorted((self.home/'.local/state/elkashyel/transactions').glob('*.json'))
    def test_rollback_install(self):
        self.run_cli('install','--apply')
        self.assertEqual(len(self.transactions()), 1)
        self.run_cli('install','--apply')
        self.assertEqual(len(self.transactions()), 1)
        self.run_cli('rollback','--dry-run')
        self.assertTrue((self.home/'.config/elkashyel/fastfetch/logo.png').exists())
        self.run_cli('rollback','--apply')
        self.assertFalse((self.home/'.config/elkashyel/fastfetch/logo.png').exists())
        self.assertFalse((self.home/'.local/state/elkashyel/receipt.json').exists())
        self.assertIn('rolled_back', self.run_cli('history'))
    def test_rollback_uninstall(self):
        self.run_cli('install','--apply')
        receipt = self.home/'.local/state/elkashyel/receipt.json'
        before = receipt.read_bytes()
        self.run_cli('uninstall','--apply')
        self.run_cli('rollback','--apply')
        self.assertEqual(receipt.read_bytes(), before)
        self.assertIn('0 change(s)', self.run_cli('doctor'))
    def test_rollback_conflict(self):
        self.run_cli('install','--apply')
        file = self.home/'.config/elkashyel/starship.toml'
        file.write_text('user edit')
        self.run_cli('rollback','--apply',success=False)
        self.assertEqual(file.read_text(), 'user edit')
        self.assertTrue((self.home/'.config/elkashyel/fastfetch/logo.png').exists())
    def test_pending_recovery(self):
        self.run_cli('install','--apply')
        journal = self.transactions()[0]
        tx = json.loads(journal.read_text())
        tx['status'] = 'pending'
        journal.write_text(json.dumps(tx))
        # Simulate an interruption after only some targets were written.
        (self.home/'.config/elkashyel/starship.toml').unlink()
        (self.home/'.local/state/elkashyel/receipt.json').unlink()
        self.run_cli('install','--apply',success=False)
        self.run_cli('rollback','--apply')
        for rel in tx['entries']:
            self.assertFalse((self.home/rel).exists(), rel)
        self.assertEqual(json.loads(journal.read_text())['status'], 'rolled_back')
    def test_backup(self):
        self.run_cli('install','--apply')
        self.run_cli('backup','--dry-run')
        backups = self.home/'.local/state/elkashyel/backups'
        self.assertFalse(backups.exists())
        self.run_cli('backup','--apply')
        path = next(backups.glob('*.json'))
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        saved = json.loads(path.read_text())['files']
        self.assertEqual(len(saved), 9)
        for rel, item in saved.items():
            self.assertEqual(base64.b64decode(item['data']), (self.home/rel).read_bytes())
    def test_resume_rollback(self):
        self.run_cli('install','--apply')
        journal = self.transactions()[0]
        tx = json.loads(journal.read_text())
        tx['status'] = 'rolling_back'
        journal.write_text(json.dumps(tx))
        (self.home/'.config/elkashyel/starship.toml').unlink()
        self.run_cli('rollback','--apply')
        self.assertEqual(json.loads(journal.read_text())['status'], 'rolled_back')

    def test_profiles_additive_and_default_compatible(self):
        self.assertIn('8 change(s)', self.run_cli('install','--apply'))
        self.assertIn('15 change(s)', self.run_cli('install','--profile','desktop','--apply'))
        self.assertIn('6 change(s)', self.run_cli('install','--profile','developer','--apply'))
        self.assertIn('2 change(s)', self.run_cli('install','--profile','ai','--apply'))
        self.assertIn('0 change(s)', self.run_cli('doctor','--profile','full'))
        receipt = json.loads((self.home/'.local/state/elkashyel/receipt.json').read_text())
        self.assertEqual(len(receipt),31)
        self.assertFalse((self.home/'.config/hypr/looknfeel.lua').exists())
        self.assertFalse((self.home/'.config/nvim/lua/plugins/zz-elkashyel.lua').exists())

    def backup_id(self):
        self.run_cli('backup','--apply')
        return sorted((self.home/'.local/state/elkashyel/backups').glob('*.json'))[-1].stem

    def test_restore_after_uninstall_and_rollback(self):
        self.run_cli('install','--apply')
        backup = self.backup_id()
        self.run_cli('uninstall','--apply')
        self.assertIn('8 change(s)',self.run_cli('restore','--backup-id',backup))
        self.assertFalse((self.home/'.config/elkashyel/starship.toml').exists())
        self.run_cli('restore','--backup-id',backup,'--apply')
        self.assertIn('0 change(s)',self.run_cli('doctor'))
        self.run_cli('rollback','--apply')
        self.assertFalse((self.home/'.config/elkashyel/starship.toml').exists())

    def test_restore_rejects_unmanaged_or_modified(self):
        self.run_cli('install','--apply')
        backup = self.backup_id()
        file = self.home/'.config/elkashyel/starship.toml'
        file.write_text('my edit')
        self.run_cli('restore','--backup-id',backup,'--apply',success=False)
        self.assertEqual(file.read_text(),'my edit')

    def test_restore_missing_managed_file(self):
        self.run_cli('install','--apply')
        backup = self.backup_id()
        file = self.home/'.config/elkashyel/starship.toml'
        expected = file.read_bytes()
        file.unlink()
        self.run_cli('restore','--backup-id',backup,'--apply')
        self.assertEqual(file.read_bytes(),expected)

    def test_restore_refuses_removing_newer_modules(self):
        self.run_cli('install','--apply')
        backup = self.backup_id()
        self.run_cli('install','--profile','full','--apply')
        self.run_cli('restore','--backup-id',backup,'--apply',success=False)
        self.assertIn('0 change(s)',self.run_cli('doctor','--profile','full'))

    def test_restore_rejects_path_traversal(self):
        self.run_cli('restore','--backup-id','../../receipt','--apply',success=False)

    def test_fastfetch_activation_and_deactivation(self):
        self.run_cli('install','--apply')
        path = self.home/'.config/fastfetch/config.jsonc'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'original config')
        path.chmod(0o640)
        self.run_cli('activate','--component','fastfetch','--dry-run')
        self.assertEqual(path.read_bytes(), b'original config')
        self.run_cli('activate','--component','fastfetch','--apply')
        self.assertEqual(path.read_bytes(), (self.home/'.config/elkashyel/fastfetch/config.jsonc').read_bytes())
        self.assertIn('Already active', self.run_cli('activate','--component','fastfetch','--apply'))
        self.run_cli('uninstall','--apply',success=False)
        self.run_cli('deactivate','--component','fastfetch','--apply')
        self.assertEqual(path.read_bytes(), b'original config')
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o640)
        self.run_cli('uninstall','--apply')
        self.assertEqual(path.read_bytes(), b'original config')

    def test_zsh_activation_migration_and_rollback(self):
        self.run_cli('install','--apply')
        path = self.home/'.zshrc'
        original = b'export TEST=1\nsource "$HOME/.config/midnight-azure/zsh/interactive.zsh"\n'
        path.write_bytes(original)
        self.run_cli('activate','--component','zsh','--apply')
        self.assertEqual(path.read_bytes(), original.replace(b'midnight-azure', b'elkashyel'))
        self.run_cli('rollback','--apply')
        self.assertEqual(path.read_bytes(), original)
        self.run_cli('activate','--component','zsh','--apply')
        self.run_cli('deactivate','--component','zsh','--apply')
        self.assertEqual(path.read_bytes(), original)

    def test_activation_conflict_and_unrecognized_hook(self):
        self.run_cli('install','--apply')
        path = self.home/'.zshrc'
        path.write_text('if true; then source ~/.config/midnight-azure/zsh/interactive.zsh; fi\n')
        self.run_cli('activate','--component','zsh','--apply',success=False)
        self.assertIn('if true',path.read_text())
        self.run_cli('activate','--component','fastfetch','--apply')
        config = self.home/'.config/fastfetch/config.jsonc'
        config.write_text('user edit')
        self.run_cli('deactivate','--component','fastfetch','--apply',success=False)
        self.assertEqual(config.read_text(),'user edit')

    def test_activation_requires_unmodified_sources(self):
        self.run_cli('install','--apply')
        (self.home/'.config/elkashyel/starship.toml').write_text('changed')
        self.run_cli('activate','--component','zsh','--apply',success=False)
        self.assertFalse((self.home/'.zshrc').exists())

    def test_deactivation_removes_only_created_target(self):
        self.run_cli('install','--apply')
        self.run_cli('activate','--component','zsh','--apply')
        self.assertTrue((self.home/'.zshrc').exists())
        self.run_cli('deactivate','--component','zsh','--apply')
        self.assertFalse((self.home/'.zshrc').exists())

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_foot_tmux_activation_and_restore(self):
        self.run_cli('install','--profile','full','--apply')
        for component, rel in [('foot','foot/foot.ini'), ('tmux','tmux/tmux.conf')]:
            target = self.home/'.config'/rel
            source = self.home/'.config/elkashyel/overlays'/rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b'original user settings')
            target.chmod(0o640)
            self.run_cli('activate','--component',component,'--dry-run')
            self.assertEqual(target.read_bytes(), b'original user settings')
            self.run_cli('activate','--component',component,'--apply')
            self.assertEqual(target.read_bytes(),source.read_bytes())
            self.assertIn('Already active',self.run_cli('activate','--component',component))
            self.run_cli('deactivate','--component',component,'--apply')
            self.assertEqual(target.read_bytes(), b'original user settings')
            self.assertEqual(stat.S_IMODE(target.stat().st_mode),0o640)

    @unittest.skipUnless(os.path.isfile("/usr/bin/zsh") and os.access("/usr/bin/zsh", os.X_OK), "Executable /usr/bin/zsh required")
    def test_terminal_activation_coexists_with_v4_state(self):
        self.run_cli('install','--profile','full','--apply')
        for component in ['zsh','fastfetch','foot','tmux']:
            self.run_cli('activate','--component',component,'--apply')
        state = json.loads((self.home/'.local/state/elkashyel/activation.json').read_text())
        self.assertEqual(set(state),{'zsh','fastfetch','foot','tmux'})
        self.run_cli('rollback','--apply')
        self.assertFalse((self.home/'.config/tmux/tmux.conf').exists())
        self.assertTrue((self.home/'.config/foot/foot.ini').exists())

    def test_tmux_alternative_config_refused(self):
        self.run_cli('install','--profile','developer','--apply')
        (self.home/'.tmux.conf').write_text('user config')
        self.run_cli('activate','--component','tmux','--apply',success=False)
        self.assertFalse((self.home/'.config/tmux/tmux.conf').exists())

    def test_terminal_activation_conflicts(self):
        self.run_cli('install','--profile','developer','--apply')
        self.run_cli('activate','--component','foot','--apply')
        path = self.home/'.config/foot/foot.ini'
        path.write_text('user edit')
        self.run_cli('deactivate','--component','foot','--apply',success=False)
        self.assertEqual(path.read_text(),'user edit')
        source = self.home/'.config/elkashyel/overlays/tmux/tmux.conf'
        source.write_text('edited source')
        self.run_cli('activate','--component','tmux','--apply',success=False)

    def editor_fixture(self, legacy=True):
        self.run_cli('install','--profile','full','--apply')
        base = self.home/'.config/nvim'
        (base/'lua/config').mkdir(parents=True)
        (base/'lua/plugins').mkdir(parents=True)
        (base/'after/lsp').mkdir(parents=True)
        extras = {'version':8,'install_version':8,'extras':[
            'lazyvim.plugins.extras.ai.claudecode','lazyvim.plugins.extras.editor.neo-tree',
            'lazyvim.plugins.extras.lang.angular','lazyvim.plugins.extras.lang.rust']}
        (base/'lazyvim.json').write_text(json.dumps(extras))
        (base/'lua/config/options.lua').write_text('require("config.remote_clipboard").setup()\nvim.g.autoformat = false\n' + ('require("midnight_azure.options")\n' if legacy else ''))
        (base/'lua/config/keymaps.lua').write_text('-- custom mappings\n' + ('require("midnight_azure.keymaps")\n' if legacy else ''))
        overlay = self.home/'.config/elkashyel/overlays/nvim'
        (base/'after/lsp/angularls.lua').write_bytes((overlay/'after/lsp/angularls.lua').read_bytes())
        if legacy:
            old = (overlay/'lua/plugins/zz-elkashyel.lua').read_text().replace('  Josué 14:12', '  M I D N I G H T   A Z U R E\n\n      E N G I N E E R I N G')
            (base/'lua/plugins/zz-midnight-azure.lua').write_text(old)
            old = (overlay/'lua/plugins/zz-elkashyel-claude.lua').read_text().replace('(opts.servers or {})["*"] or {}', 'opts.servers["*"]')
            (base/'lua/plugins/zz-midnight-azure-claude.lua').write_text(old)
        return base

    def test_nvim_migration_and_deactivation(self):
        base = self.editor_fixture()
        original = {p.relative_to(base):p.read_bytes() for p in base.rglob('*') if p.is_file()}
        self.run_cli('activate','--component','nvim','--dry-run')
        self.assertFalse((base/'lua/elkashyel/options.lua').exists())
        self.run_cli('activate','--component','nvim','--apply')
        self.assertIn('require("elkashyel.options")',(base/'lua/config/options.lua').read_text())
        self.assertIn('remote_clipboard',(base/'lua/config/options.lua').read_text())
        self.assertFalse((base/'lua/plugins/zz-midnight-azure.lua').exists())
        self.assertTrue((base/'lua/plugins/zz-elkashyel-claude.lua').exists())
        self.assertEqual((base/'lazyvim.json').read_bytes(),original[Path('lazyvim.json')])
        self.assertIn('Already active',self.run_cli('activate','--component','nvim'))
        self.run_cli('deactivate','--component','nvim','--apply')
        self.assertEqual({p.relative_to(base):p.read_bytes() for p in base.rglob('*') if p.is_file()},original)

    def test_nvim_rollback_clean_hooks(self):
        base = self.editor_fixture(legacy=False)
        self.run_cli('activate','--component','zsh','--apply')
        before = (base/'lua/config/options.lua').read_bytes()
        self.run_cli('activate','--component','nvim','--apply')
        self.run_cli('rollback','--apply')
        self.assertEqual((base/'lua/config/options.lua').read_bytes(),before)
        self.assertFalse((base/'lua/plugins/zz-elkashyel.lua').exists())
        self.assertIn('Already active',self.run_cli('activate','--component','zsh'))

    def test_nvim_refuses_modified_legacy(self):
        base = self.editor_fixture()
        legacy = base/'lua/plugins/zz-midnight-azure.lua'
        legacy.write_text('-- user edits')
        self.run_cli('activate','--component','nvim','--apply',success=False)
        self.assertEqual(legacy.read_text(),'-- user edits')
        self.assertFalse((base/'lua/elkashyel/options.lua').exists())

    def test_nvim_refuses_missing_extra_and_conflicts(self):
        base = self.editor_fixture(legacy=False)
        extras = base/'lazyvim.json'
        old = extras.read_bytes()
        extras.write_text('{"version":8,"install_version":8,"extras":[]}')
        self.run_cli('activate','--component','nvim','--apply',success=False)
        extras.write_bytes(old)
        (base/'after/lsp/angularls.lua').write_text('-- custom')
        self.run_cli('activate','--component','nvim','--apply',success=False)
        self.assertFalse((base/'lua/elkashyel/options.lua').exists())

    def test_nvim_refuses_deactivation_after_edit(self):
        base = self.editor_fixture()
        self.run_cli('activate','--component','nvim','--apply')
        path = base/'lua/config/keymaps.lua'
        path.write_text('-- new user mapping')
        self.run_cli('deactivate','--component','nvim','--apply',success=False)
        self.assertEqual(path.read_text(),'-- new user mapping')
        self.assertTrue((base/'lua/plugins/zz-elkashyel.lua').exists())

    def hypr_fixture(self):
        self.run_cli('install','--profile','desktop','--apply')
        path = self.home/'.config/hypr/looknfeel.lua'
        path.parent.mkdir(parents=True)
        source = self.home/'.config/elkashyel/overlays/hypr/looknfeel.lua'
        legacy = source.read_bytes().replace(b'-- BEGIN ELKASHYEL', b'-- BEGIN MIDNIGHT AZURE').replace(b'-- END ELKASHYEL', b'-- END MIDNIGHT AZURE')
        path.write_bytes(b'-- Native config and user settings\n\n' + legacy)
        path.chmod(0o640)
        return path, source

    def test_hypr_migration_and_deactivation(self):
        path, source = self.hypr_fixture()
        old = path.read_bytes()
        self.run_cli('activate','--component','hyprland','--dry-run')
        self.assertEqual(path.read_bytes(), old)
        self.run_cli('activate','--component','hyprland','--apply')
        self.assertEqual(path.read_bytes(), b'-- Native config and user settings\n\n' + source.read_bytes().replace(b'MIDNIGHT MOTION', b'ELKASHYEL MOTION'))
        self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o640)
        self.assertIn('Already active', self.run_cli('activate','--component','hyprland'))
        self.run_cli('deactivate','--component','hyprland','--apply')
        self.assertEqual(path.read_bytes(),old)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o640)

    def test_hypr_refuses_modified_legacy_and_source(self):
        path, source = self.hypr_fixture()
        old = path.read_bytes()
        path.write_bytes(old.replace(b'gaps_in = 6', b'gaps_in = 9'))
        self.run_cli('activate','--component','hyprland','--apply',success=False)
        self.assertIn(b'gaps_in = 9',path.read_bytes())
        path.write_bytes(old)
        source.write_bytes(b'-- modified source')
        self.run_cli('activate','--component','hyprland','--apply',success=False)
        self.assertEqual(path.read_bytes(),old)

    def test_hypr_rollback_and_active_edit(self):
        path, source = self.hypr_fixture()
        old = path.read_bytes()
        self.run_cli('activate','--component','fastfetch','--apply')
        self.run_cli('activate','--component','hyprland','--apply')
        self.run_cli('rollback','--apply')
        self.assertEqual(path.read_bytes(),old)
        self.assertIn('Already active',self.run_cli('activate','--component','fastfetch'))
        self.run_cli('activate','--component','hyprland','--apply')
        path.write_bytes(path.read_bytes()+b'-- user edit\n')
        self.run_cli('deactivate','--component','hyprland','--apply',success=False)
        self.assertTrue(path.read_bytes().endswith(b'-- user edit\n'))

    def test_hypr_refuses_missing_or_duplicate_blocks(self):
        path, source = self.hypr_fixture()
        old = path.read_bytes()
        path.write_bytes(old+old)
        self.run_cli('activate','--component','hyprland','--apply',success=False)
        path.unlink()
        self.run_cli('activate','--component','hyprland','--apply',success=False)
        self.assertFalse(path.exists())

    def shell_fixture(self):
        self.run_cli('install','--profile','desktop','--apply')
        base = self.home/'.config/omarchy'
        review = ROOT/'modules/desktop-overlays/.config/elkashyel/overlays/omarchy'
        for p in [*sorted((review/'plugins').rglob('*')), review/'extensions/omarchy-menu.jsonc']:
            if not p.is_file():
                continue
            path = base/str(p.relative_to(review)).replace('elkashyel.','dannysequeira-dev.')
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(p.read_bytes().replace(b'elkashyel.',b'dannysequeira-dev.').replace(b'Elkashyel workspace identity',b'Midnight Azure workspace identity').replace(b'elkashyel-engineering',b'midnight-engineering'))
            path.chmod(0o640)
        config = {
            'version': 1,
            'bar': {
                'background': 'glassy',
                'layout': {
                    'left': [
                        {'id': 'dannysequeira-dev.menu'},
                        {'id': 'dannysequeira-dev.workspaces'}
                    ],
                    'center': [
                        {'id': 'dannysequeira-dev.clock'}
                    ],
                    'right': [
                        {'id': 'omarchy.tray'},
                        {'id': 'omarchy.power'}
                    ]
                }
            },
            'idle': {'lock': 300, 'screensaver': 150},
            'disabledPlugins': ['omarchy.menu'],
            'cloneSourceRestores': ['dannysequeira-dev.menu']
        }
        config['custom'] = {'preserve':True}
        (base/'shell.json').write_text(json.dumps(config))
        (base/'shell.toml').write_text('[font]\nbase-size = 13\n')
        return base

    def test_shell_migration_and_deactivation(self):
        base = self.shell_fixture()
        original = {p.relative_to(base):p.read_bytes() for p in base.rglob('*') if p.is_file()}
        self.run_cli('activate','--component','shell','--dry-run')
        self.assertFalse((base/'plugins/elkashyel.clock').exists())
        self.run_cli('activate','--component','shell','--apply')
        cfg = json.loads((base/'shell.json').read_text())
        expected = json.loads(original[Path('shell.json')].decode().replace('dannysequeira-dev.','elkashyel.'))
        self.assertEqual(cfg,expected)
        self.assertEqual((base/'shell.toml').read_bytes(),original[Path('shell.toml')])
        self.assertFalse((base/'plugins/dannysequeira-dev.clock/manifest.json').exists())
        self.assertTrue((base/'plugins/elkashyel.clock/manifest.json').exists())
        self.assertEqual(stat.S_IMODE((base/'plugins/elkashyel.clock/manifest.json').stat().st_mode),0o640)
        self.assertIn('Already active',self.run_cli('activate','--component','shell'))
        self.run_cli('deactivate','--component','shell','--apply')
        self.assertEqual({p.relative_to(base):p.read_bytes() for p in base.rglob('*') if p.is_file()}, original)

    def test_shell_refuses_modified_legacy_and_unknown_files(self):
        base = self.shell_fixture()
        old = base/'plugins/dannysequeira-dev.clock/manifest.json'
        before = old.read_bytes()
        old.write_bytes(before+b' ')
        self.run_cli('activate','--component','shell','--apply',success=False)
        old.write_bytes(before)
        (old.parent/'custom.qml').write_text('custom')
        self.run_cli('activate','--component','shell','--apply',success=False)
        self.assertFalse((base/'plugins/elkashyel.clock').exists())
        self.assertEqual(old.read_bytes(),before)

    def test_shell_refuses_conflicting_registry_and_modified_source(self):
        base = self.shell_fixture()
        path = base/'shell.json'
        old = path.read_bytes()
        cfg = json.loads(old)
        cfg['bar']['layout']['left'].append({'id':'dannysequeira-dev.menu'})
        path.write_text(json.dumps(cfg))
        self.run_cli('activate','--component','shell','--apply',success=False)
        path.write_bytes(old)
        source = self.home/'.config/elkashyel/overlays/omarchy/plugins/elkashyel.clock/manifest.json'
        source.write_text('modified')
        self.run_cli('activate','--component','shell','--apply',success=False)
        self.assertEqual(path.read_bytes(),old)
        self.assertFalse((base/'plugins/elkashyel.clock').exists())

    def test_shell_rollback_and_active_edit(self):
        base = self.shell_fixture()
        path = base/'shell.json'
        old = path.read_bytes()
        self.run_cli('activate','--component','fastfetch','--apply')
        self.run_cli('activate','--component','shell','--apply')
        self.run_cli('rollback','--apply')
        self.assertEqual(path.read_bytes(),old)
        self.assertIn('Already active',self.run_cli('activate','--component','fastfetch'))
        self.run_cli('activate','--component','shell','--apply')
        path.write_bytes(path.read_bytes()+b' ')
        self.run_cli('deactivate','--component','shell','--apply',success=False)
        self.assertTrue((base/'plugins/elkashyel.clock/manifest.json').exists())


    def test_screensaver_activation_and_deactivation(self):
        self.run_cli('install', '--apply')
        profile = self.home/'.bash_profile'
        original = b'# user profile\n'
        profile.write_bytes(original)
        profile.chmod(0o640)
        base = self.home/'.config/elkashyel/screensaver'
        renderer = base/'org.omarchy.screensaver/shell.qml'
        self.run_cli('activate', '--component', 'screensaver', '--dry-run')
        self.assertFalse(renderer.exists())
        self.assertEqual(profile.read_bytes(), original)
        self.run_cli('activate', '--component', 'screensaver', '--apply')
        self.assertIn('FloatingWindow {', renderer.read_text())
        self.assertIn('fullscreen: true', renderer.read_text())
        self.assertNotIn('WlrLayershell.', renderer.read_text())
        self.assertIn('omarchy-launch-screensaver()', profile.read_text())
        self.assertEqual(stat.S_IMODE(profile.stat().st_mode), 0o640)
        subprocess.run(['bash', '-n', str(base/'launch')], check=True)
        self.assertIn('Already active', self.run_cli('activate', '--component', 'screensaver'))
        self.run_cli('deactivate', '--component', 'screensaver', '--apply')
        self.assertEqual(profile.read_bytes(), original)
        self.assertFalse(renderer.exists())
        self.assertFalse((base/'launch').exists())

    def test_screensaver_refuses_hook_and_missing_profile(self):
        self.run_cli('install', '--apply')
        self.run_cli('activate', '--component', 'screensaver', '--apply', success=False)
        profile = self.home/'.bash_profile'
        profile.write_text('# BEGIN ELKASHYEL IDLE PREVIEW\n')
        self.run_cli('activate', '--component', 'screensaver', '--apply', success=False)
        self.assertEqual(profile.read_text(), '# BEGIN ELKASHYEL IDLE PREVIEW\n')

    def test_screensaver_refuses_modified_source_and_destination(self):
        self.run_cli('install', '--apply')
        (self.home/'.bash_profile').write_text('# original\n')
        base = self.home/'.config/elkashyel/screensaver'
        source = base/'shell.qml'
        original = source.read_bytes()
        source.write_bytes(original + b' ')
        self.run_cli('activate', '--component', 'screensaver', '--apply', success=False)
        source.write_bytes(original)
        (base/'launch').write_text('user-owned')
        self.run_cli('activate', '--component', 'screensaver', '--apply', success=False)
        self.assertEqual((base/'launch').read_text(), 'user-owned')

    def test_screensaver_rollback_and_conflict(self):
        self.run_cli('install', '--apply')
        profile = self.home/'.bash_profile'
        profile.write_text('# original\n')
        self.run_cli('activate', '--component', 'screensaver', '--apply')
        self.run_cli('rollback', '--apply')
        self.assertEqual(profile.read_text(), '# original\n')
        self.run_cli('activate', '--component', 'screensaver', '--apply')
        profile.write_text(profile.read_text() + '# user edit\n')
        self.run_cli('deactivate', '--component', 'screensaver', '--apply', success=False)
        self.assertTrue((self.home/'.config/elkashyel/screensaver/launch').exists())

    def test_screensaver_refuses_symlink_profile(self):
        self.run_cli('install', '--apply')
        target = self.home/'other-profile'
        target.write_text('# other\n')
        (self.home/'.bash_profile').symlink_to(target)
        self.run_cli('activate', '--component', 'screensaver', '--apply', success=False)
        self.assertEqual(target.read_text(), '# other\n')

if __name__ == '__main__':
    unittest.main()
