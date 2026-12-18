# Clean installation validation — Foundation v14 candidate

## Clean VM baseline (2026-12-02, Costa Rica)

Separate Try Omarchy guest; Arch Linux, Omarchy 4.5.0-15, kernel 7.2.15-arch1-1, Hyprland 0.57.2-1, Quickshell 0.3.2.r7.g2b4501a-1, tmux 3.8-1, Foot 1.28.0-2, Fastfetch 2.71.0-1. Native Bash login; no .zshrc. Git/Python/Mise and native Claude/Codex wrappers present; Node/uv shims are not functional version evidence. Zsh, fnm, Atuin, direnv and Docker were not found. 55 GiB available. No legacy Elkashyel files, native plugin directory empty. LazyVim config version/install_version 8 with neo-tree extra only.

## First increment: native desktop and editor

Explicit `--clean` selects native activation for Hyprland, shell and Neovim while preserving the existing migration path. The new native Hyprland path accepts only the inspected comment-only template and a native import; it appends the reviewed overlay. Shell requires native schema 1, empty third-party plugin state and exactly one of each native clock, workspace and launcher widget. It installs the three verified staged clones, preserves other layout and idle/dock settings, changes bar background to glassy, and records clone restoration only for the multi-kind launcher. The menu extension merge preserves native comments and nonconflicting keys, refusing duplicates. The LazyVim path adds missing reviewed extras while preserving existing fields, and records changes in the same transaction. All three support existing transactional recovery; external LazyVim changes to the journaled configuration may require manual reconciliation.

Registry behavior was checked against the public upstream PluginRegistry implementation (https://github.com/omacom/omarchy/blob/quattro/shell/services/PluginRegistry.qml). That branch is not proof of compatibility with the installed package version; live verification on this guest is required. No root changes, native authentication, automatic theme selection or live shell restart are made.

```bash
python3 -m unittest discover -s tests -v
./install.sh --dry-run
./install.sh --apply
./install.sh --dry-run --clean --activate hyprland --activate shell --activate nvim
```

Review all plans and preserve a VM snapshot. Apply the selected desktop components only after reviewing native extension conflicts and package/runtime compatibility. No installation is claimed complete yet. First verify the stock Quickshell registry, native extension, package database consistency and baseline runtime; do not replace or update packages blindly. Do not start Neovim plugin synchronization until the configuration plan is reviewed.

## Remaining v14 gates

- Native Zsh startup and Foot/tmux integration: implemented explicit clean Zsh and Foot activation; validate live on the installed guest.
- Review package candidates against the local Pacman database. No partial upgrades, no automatic privileged installs, no Docker socket permission changes. Use supported Omarchy provisioning and snapshot recovery.
- Provision explicit pinned development tools, productivity hooks, shell/tmux plugins, native Ignideck and runtime defaults without replacing upstream-managed providers.
- Select the native theme, test Hyprland config errors, Quickshell launcher/apps/dashboard/workspaces, native lock and idle behavior, editor runtime and terminal behavior. Record exact versions and logs.
- Repeat installation, reboot and verify, test deactivation/rollback on a disposable snapshot; verify the original reference VM remains compatible.

Default merge gate: v13 merged, final-commit CI passes, and clean guest acceptance reviewed. The owner may explicitly defer the live clean-guest gate for a pre-alpha development-only merge; this does not waive clean acceptance for release. See the dated decision below.

## Second increment: native terminal bootstrap

The clean guest's Bash environment bootstrap is a standalone shell environment script. Explicit clean Zsh activation creates a journaled `.zshrc` only when absent, sources the packaged Omarchy environment bootstrap (not Bash's interactive rc), initializes existing Mise, completion and the staged overlay before Starship. Explicit clean Foot activation selects `/usr/bin/zsh` through Foot's main `shell` option; tmux already specifies Zsh. Bash login, `.bashrc`, `.bash_profile`, PAM and system shell remain unchanged. Install and verify Zsh and native dependencies first. Other terminal emulators and login defaults are not changed. An existing unmanaged `.zshrc` is refused. Native environment/runtime behavior still needs live guest validation.

First-increment VM evidence: 134 tests collected, 131 passed, 3 skipped, no failures (28.622s); Zsh was absent. Configuration staging completed, all three clean desktop/editor plans passed. The menu extension contained only comments. `pacman -Qu` reported no updates against the local database, not a fresh mirror check. The reviewed package print plan listed only the requested Zsh, Atuin, direnv and Docker packages plus libpathrs, runc and containerd. Do not refresh the database without a complete supported system upgrade; if existing package downloads fail, stop and review the supported Omarchy update path. The coordinator still does not install system packages or enable privileged Docker access.

## Clean guest incident: missing Zsh

The live guest reported `bash: command not found: zsh` after the clean terminal activation; Foot configuration syntax checked without errors, but its configured executable was absent. A syntactically valid configuration is not a working launch command. The coordinator now verifies that `/usr/bin/zsh` exists and is executable before staging or activation when clean Zsh/Foot or any tmux activation is selected. The individual activation helper enforces the same requirement even for already-active components. The legacy Foot path does not force Zsh. Deactivation does not require Zsh, so the original terminal configuration can be restored without reinstalling the desktop. Regression tests cover missing/nonexecutable dependency checks and real CLI rejection on a Zsh-free guest. Positive integration tests require actual Zsh. This does not install the package, validate its runtime startup, or repair an already activated Foot configuration automatically.

If Foot fails to open, use an alternate terminal or TTY and restore it with `python3 bin/elkashyel deactivate --component foot --apply` from the repository. Restore tmux separately if necessary. Resolve package installation errors before retrying the clean core activation. Do not run a partial upgrade or change the login shell.

## Clean guest acceptance checkpoint (2026-12-02, Costa Rica)

- Zsh 5.9.2 installed; current candidate `a654b10` passed 140 of 141 collected tests in 30.887s, with the Zsh-absent integration test intentionally skipped. The mocked missing-executable regression also passed.
- After clean activation and a native shell restart, the screenshot showed the gold Hyprland border, glassy bar and custom launcher/workspace indicators. The operator verified Foot 1.28.0 with Zsh 5.9.2 and the managed prompt, and `hyprctl configerrors` was empty. The native theme query returned `Elkashyel`. Super+Return originally opened Alacritty; the operator subsequently confirmed setting Foot as the default using native Omarchy selection. No login-shell change was required. Widget/dashboard interaction, editor plugin health and reboot are not yet validated.
- The real `--apply --clean --activate core --development-tools --plugins` run downloaded fnm 1.39.0, Node 24.23.0, pnpm 12.25.1 and .NET SDK 10.0.404. Both FZF plugin checkouts verified their pinned revisions. Final staging reported zero changes and all four selected core activations reported already active. This is successful provisioning and core configuration reuse, not evidence of active tool versions or complete desktop acceptance.
- Mise reported that fnm, pnpm and .NET were installed but not activated; verify them in explicit pinned sessions before choosing persistent user runtime defaults. Atuin, direnv, Docker and LazyDocker were still absent at the checkpoint. Keep existing gh, uv and Mise providers. Native theme and terminal selection were performed as separate operator steps and have no installer preference receipt yet; automatic preference selection/recovery remains open.


## Third increment: native theme preference and container provisioning

The unified coordinator now selects Elkashyel after successful clean Hyprland/shell activation unless `--keep-theme` is supplied. It uses the native Omarchy CLI, verifies staged resource ownership, journals the previous preference, verifies the native current theme, and permits separate reviewed restoration. Stage-only and legacy activation retain the prior semantics.

Explicit `--containers` previews Docker, Compose, Buildx and LazyDocker against the existing local Pacman database and invokes interactive privileged installation only for missing packages. Known pending updates, malformed plans and plans touching already-installed packages are rejected; package database refresh and automatic system upgrade remain prohibited. CLI probes do not confirm daemon readiness. Existing container permissions and services are preserved.

These additions require live clean-guest acceptance: inspect the package plan and repository coherence, exercise interactive apply and repeat, confirm Docker CLI versions and separately test an operator-approved daemon/container workflow, observe the native theme and session after reboot, restore on a disposable snapshot, and reapply. Mocked tests and fixture-based shell interaction cannot establish these live results.

Offline validation of this increment: 159 tests collected, 158 passed, one skipped intentionally (the Zsh-absent guest test), zero failures, on a Linux checkout with Zsh and disposable home fixtures. The container operations used mocked Pacman/sudo calls and theme selection/restoration used a native-command test double. This is not live Omarchy acceptance.

## Development-only merge decision (2026-12-17, Costa Rica)

The original Omarchy reference VM remained available, but a new clean guest could not be installed due to connectivity constraints. The operator reported that the requested checks and both `python3 bin/elkashyel-workstation containers --apply` and `python3 bin/elkashyel-workstation theme --apply` succeeded on that existing reference VM using implementation candidate `300c714`. Raw command logs, exact versions, whether container packages were freshly installed or reused, native theme restoration and reboot were not independently captured. This report establishes operator-reported reference-VM success only; it is not a clean installation or full recovery certificate.

The owner explicitly approved a squash merge into main as a pre-alpha development candidate **only if final-commit CI passes**, deferring the live clean-install gate. The existing README roadmap remains unchecked for clean-machine setup. No release/tag or production/stable readiness is approved. Before a stable release, complete the clean guest gates above (including package/runtime readiness, the full native desktop/editor and optional integration scope, repeat install, reboot, separate Docker daemon/use and theme restoration tests, and recoverable deactivation/uninstall). Record the exact tested SHA, versions, logs and compatibility scope. Do not silently treat this exception as fresh-machine acceptance.


## v15 owner acceptance (2026-12-17, Costa Rica)

After the v15 audit and CI, the owner explicitly reported successful clean Omarchy installation, repeat setup, reboot and recovery and authorized the v15 squash merge and first public release. This supersedes the earlier v14 deferral for the owner's tested environments. No raw live command logs, exact live candidate SHA, complete installed-version inventory or independent runtime verification were supplied in this review; the report must not be generalized to arbitrary Omarchy builds, hardware or external services. See [release readiness](release-readiness.md) for the scope and remaining publication decisions.
