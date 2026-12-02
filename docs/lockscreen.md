# Native lockscreen — experimental system integration

The system helper is independent of the unprivileged installer. It accepts only the exact observed `try-omarchy-runtime 4.5.0-15` package and two fixed paths under its native lock plugin. The original SHA-256 values were captured from the development VM backups; both hashes were independently matched to the exact upstream revision [ac2690cd7be4f47e4a255f5e2e78d904d436b068](https://github.com/omacom/omarchy/tree/ac2690cd7be4f47e4a255f5e2e78d904d436b068/shell/plugins/lock). The helper requires exact package version, file ownership and mtree corroboration by default. The observed guest package has no mtree or cached archive and reports no package validation. The explicit `--allow-missing-mtree` exception checks the root-owned package description for that exact revision and still requires the full upstream SHA-256 pins. It never bypasses a present but invalid mtree. Neither path authenticates the installed package signature or the rest of the guest. Unknown files, symlinks, untrusted system paths and package upgrades are refused.

## Components

- `appearance`: changes only the observed visual properties, adds a clock/date/logo presentation and uses the installed Elkashyel logo path relative to the session user's HOME. It does not copy or replace native authentication logic.
- `display`: gates only display blanking using the session user's marker file. Keyboard blanking, fingerprint behavior and lock timers remain native. The existing exact preview patch is already equivalent to the desired state. No marker is created by the root helper.

The original QML is reconstructed by reversing only the known patch and checking its full original hash. The appearance preview is accepted only at its observed exact hash, and newly generated output must round-trip exactly. No user-writable backups are read as root. This project distributes patch instructions, not complete upstream QML files.

## Usage

Review the code before elevating it. Save work, unlock every affected graphical session, and do not run package updates concurrently. The confirmation flag is an operator assertion, not an automatic check of all session states. The helper never restarts Quickshell or requests authentication.

From the repository (the explicit exception below is for the observed guest; omit it on packages with valid mtree):

```bash
python3 -m unittest discover -s tests -v
sudo /usr/bin/python3 -I bin/elkashyel-system doctor --allow-missing-mtree --component appearance
sudo /usr/bin/python3 -I bin/elkashyel-system doctor --allow-missing-mtree --component display
sudo /usr/bin/python3 -I bin/elkashyel-system install --allow-missing-mtree --component appearance --dry-run
sudo /usr/bin/python3 -I bin/elkashyel-system install --allow-missing-mtree --component display --dry-run
```

If both plans pass, apply each explicitly, while unlocked:

```bash
sudo /usr/bin/python3 -I bin/elkashyel-system install --allow-missing-mtree --component appearance --apply --confirm-unlocked
sudo /usr/bin/python3 -I bin/elkashyel-system install --allow-missing-mtree --component display --apply --confirm-unlocked
```

Native power saving is the default when the marker is absent. As the normal user, opt in on a machine where continuous screen use is appropriate:

```bash
touch ~/.config/elkashyel/keep-lock-display-on
```

Remove the marker to restore native display power saving. Keeping a display on consumes power and may cause burn-in. The marker does not disable session locking.

Restart the shell only from an unlocked session, using the native Omarchy command, or reboot after saving work. Test the native lock, incorrect and correct password handling, and display policy before treating the installation as validated.

## Recovery

Each component is an independent, single-file transaction. A root-owned journal under /var/lib/elkashyel/system-v10 stores exact before/after bytes before mutation and is fsynced. The helper preserves file mode and group, uses atomic replacement, and refuses unexpected content. An interrupted transaction must be rolled back before a new one.

```bash
sudo /usr/bin/python3 -I bin/elkashyel-system history --component appearance
sudo /usr/bin/python3 -I bin/elkashyel-system rollback --allow-missing-mtree --component appearance --dry-run
sudo /usr/bin/python3 -I bin/elkashyel-system rollback --allow-missing-mtree --component appearance --apply --confirm-unlocked
sudo /usr/bin/python3 -I bin/elkashyel-system uninstall --allow-missing-mtree --component appearance --dry-run
```

Rollback restores the actual previous bytes (including the known prototype if migrated); uninstall restores the verified native content. An already identical display patch needs no write or new transaction. Uninstall can still restore its original content. There is no standalone backup subcommand: each actual mutation creates its recovery record automatically. Update currently has the same exact-version behavior as install. Never restore an old journal over an upgraded package. Use the same commands with `--component display` for the other file.

## Acceptance gates

Rootless tests cover patch round trips, known-preview migration and refusal of unknown modifications. They also exercise the metadata decision logic using synthetic fixtures, but not actual privileged writes, local package database access, interruption recovery or Qt rendering. The new helper must be validated on the VM before merge: confirm the package evidence path, both dry runs, migration, repeat install, secure lock and unlock, display policy on/off, reboot, uninstall and rollback. Cross-version support, physical displays, multi-session behavior and clean installation remain release gates.
