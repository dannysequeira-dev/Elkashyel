<div align="center">

<img src="modules/assets/.config/elkashyel/fastfetch/logo.png" alt="Elkashyel mountain and cross emblem" width="180" />

# Elkashyel

**A modular, reproducible engineering environment built on Omarchy.**

[![Release: v1.0.0](https://img.shields.io/badge/release-v1.0.0-387BFF?style=flat-square)](https://github.com/dannysequeira-dev/Elkashyel/releases)
[![Platform: Omarchy](https://img.shields.io/badge/platform-Omarchy-387BFF?style=flat-square)](https://omarchy.org/)
![Python](https://img.shields.io/badge/installer-Python-89B4FA?style=flat-square)
![Test suite](https://img.shields.io/badge/test%20suite-170%20tests-387BFF?style=flat-square)
![Profiles](https://img.shields.io/badge/profiles-5-D4A94D?style=flat-square)
[![License: MIT](https://img.shields.io/badge/license-MIT-D4A94D?style=flat-square)](LICENSE)
[![Installer CI](https://github.com/dannysequeira-dev/Elkashyel/actions/workflows/ci.yml/badge.svg)](https://github.com/dannysequeira-dev/Elkashyel/actions/workflows/ci.yml)

*Josué 14:12*

</div>

![Midnight Azure & Gold wallpaper](modules/assets/.config/omarchy/themes/elkashyel/backgrounds/01-promised-mountain.png)

## Vision

Elkashyel brings a coherent desktop, terminal, editor and AI-assisted development workflow to an existing Omarchy installation. The goal is to reconstruct a personal engineering workstation reliably, without replacing the underlying distribution, session, authentication or update mechanisms.

It is an independent customization project, not a Linux distribution or an official Omarchy fork.

> **v1.0.0 — first stable release, Foundation v15.** Elkashyel is an engineering workspace overlay for existing Omarchy installations. The owner has reported successful clean installation, repeat setup, reboot and recovery and approved the first public release. Independent automated checks cover configuration and provenance integrity; raw live logs and exact version inventory were not independently captured. Compatibility is limited to the tested environments. Optional experimental integrations remain separately scoped; do not run activation blindly on a daily-driver system.

## What's inside

| Area | Current foundation |
| --- | --- |
| Desktop | Midnight Azure & Gold theme, wallpaper, Hyprland effects and animations |
| Shell | Quickshell launcher, clock/dashboard with media controls and notifications, workspace icons |
| Terminal | Foot, Zsh, Starship, tmux and graphical Fastfetch |
| Editor | Neovim / LazyVim overlays, keymaps, language tooling configuration and Claude Code integration |
| Presentation | Graphical screensaver with opt-in experimental native idle integration; About via native Fastfetch launcher |
| Ignideck | Optional pinned native-first integration; reference VM accepted, separate checkout and opt-in Zsh functions |
| Dependencies | Experimental separate inventory, exact-version Mise and fnm installation plans, Claude Code, Codex and the productivity profile |
| Installer | Manifest-driven profiles, explicit activation, SHA-256 ownership checks, persistent transaction history, backups and rollback |

## Installation profiles

Profiles stage files; they do not install system dependencies or automatically activate the desktop. Selections are additive.

| Profile | Resources | Scope |
| --- | ---: | --- |
| `foundation` (direct CLI default) | 8 | Assets, presentation and terminal |
| `desktop` | 21 | Assets, presentation and desktop overlays |
| `developer` | 8 | Terminal and editor overlays |
| `ai` | 2 | Claude Code overlays |
| `full` (unified setup default) | 31 | All staged resources |

## Unified setup

```bash
git clone https://github.com/dannysequeira-dev/Elkashyel.git
cd Elkashyel
./install.sh
```

The default is a read-only plan for the full configuration profile. To stage and explicitly activate the core terminal components, use `./install.sh --apply --activate core` after reviewing the plan. Optional pinned development tools, plugins, Atuin, direnv, Docker/Compose/Buildx/LazyDocker and native Ignideck are separately selected in the same command. On a supported clean Omarchy desktop, preview the native setup with:

```bash
./install.sh --dry-run --clean --activate core --activate hyprland --activate shell --activate nvim --development-tools --plugins --containers
```

After reviewing the plan and prerequisites, repeat with `--apply`. Clean Hyprland or shell activation selects Elkashyel using the native Omarchy theme command; `--keep-theme` opts out. `--containers` installs missing official Arch packages only after a coherent local transaction plan and interactive confirmation. See [unified setup](docs/setup.md) for exact scope, recovery and acceptance boundaries. Docker daemon/socket privileges, other system packages, global runtime defaults and authentication remain operator-controlled.

## Developer setup and validation

Requires Python 3 on an existing Linux/Omarchy environment. Run as a regular user, never with sudo.

```bash
git clone https://github.com/dannysequeira-dev/Elkashyel.git
cd Elkashyel
python3 scripts/release-audit.py
python3 -m unittest discover -s tests -v
python3 bin/elkashyel install --profile full --dry-run
```

The test suite contains 170 automated tests (including Zsh syntax and completion precedence checks when Zsh is available). The dry-run inspects the planned changes without writing configuration files.

After reviewing the plan and conflicts, staging can be performed explicitly:

```bash
python3 bin/elkashyel install --profile full --apply
python3 bin/elkashyel doctor --profile full
python3 bin/elkashyel backup --apply
```

Activation is separate. Current components are `fastfetch`, `zsh`, `foot`, `tmux`, `nvim`, `hyprland`, `shell` and `screensaver`. Some require the exact legacy prototype files or an existing LazyVim configuration. Neovim activation currently includes the AI overlays. The default path preserves legacy migration behavior. Explicit `--clean` activation supports the reviewed native Zsh, Foot, Hyprland, shell and LazyVim shapes; other upstream versions require their own compatibility review.

```bash
python3 bin/elkashyel activate --component fastfetch --dry-run
python3 bin/elkashyel history
```

Always inspect each plan before opting in with `--apply`. Foot and tmux activation replace entire target files. Backups cover managed resources, not the entire machine. Deactivate active components before applying updates, restoring backups or uninstalling. Native theme selection has a separate preference journal; restore it before changing/removing managed theme files. The installer refuses such changes while a preference journal exists. Switch away manually before removing assets if the native theme was already selected outside Elkashyel. Omarchy may reload its theme when selected. Other live reloads remain operator-controlled.

## Dependency inventory

The separate unprivileged helper does not change configuration profiles or install packages by default.

```bash
python3 bin/elkashyel-deps doctor --profile full
python3 bin/elkashyel-deps plan --profile full --profile ignideck --json
```

See [dependency management](docs/dependencies.md) for exact release pins and explicit user-space installation. Container package provisioning requires explicit selection and interactive confirmation; other system packages, Docker permissions and AI authentication remain operator-reviewed.

## Optional Ignideck integration

```bash
python3 bin/elkashyel-ignideck doctor
python3 bin/elkashyel-ignideck checkout --dry-run
```

Review [Ignideck integration](docs/ignideck.md) for the separate checkout, native installation, explicit shell activation and VM acceptance. No default or full profile installs it.

## Recovery

```bash
python3 bin/elkashyel deactivate --component fastfetch --dry-run
python3 bin/elkashyel rollback --dry-run
python3 bin/elkashyel history
```

Use `--apply` only after reviewing the corresponding plan. Rollback targets the latest eligible transaction or an unfinished transaction. Independent backups can be restored using `restore --backup-id <id> --dry-run`. Conflicting edits are refused rather than silently overwritten. Persistent state is stored under `~/.local/state/elkashyel/`; never commit that directory.

## Design principles

- Keep upstream Omarchy authentication, boot and system services intact.
- Separate staging from activation; make writes explicit and reversible.
- Preserve ownership, detect local modifications and fail closed on conflicts.
- Never publish credentials, machine state, notification history or private backups.
- Validate clean installation, repeat installation, updates, recovery and uninstall before a stable release.

## Roadmap

- [x] Manifest-based staging and installation profiles
- [x] Persistent backups, transaction history and rollback
- [x] Terminal, editor and desktop prototype migration
- [x] Launcher, clock/dashboard and workspaces prototype migration
- [x] Native About via customized Fastfetch (prototype VM)
- [x] Experimental idle screensaver integration — prototype VM acceptance
- [x] Experimental exact-version system lockscreen helper — prototype VM acceptance
- [x] Dependency inventory and selected exact-pin user provisioning — reference VM acceptance
- [x] Optional [Ignideck](https://github.com/dannysequeira-dev/ignideck) integration — native-only reference VM acceptance
- [x] Unified setup coordinator — v13 existing reference VM acceptance
- [x] Native clean-machine acceptance, repeat/reboot and recovery — owner reported successful testing
- [x] Compatibility/evidence matrix and release documentation
- [x] Final acceptance and screenshot privacy review — owner approval; screenshots not independently inspected in this review
- [x] License and community guidelines for original Elkashyel work
- [x] Exact widget/lockscreen upstream comparison, asset declarations and resource inventory
- [x] Remaining overlay authorship and external dependency/security scope — owner approval with documented limitations
- [x] First public release approved — v1.0.0 publication tracked in [GitHub Releases](https://github.com/dannysequeira-dev/Elkashyel/releases)

## Documentation and attribution

- [Changelog](CHANGELOG.md)
- [v15 release readiness and acceptance gates](docs/release-readiness.md)
- [Resource provenance manifest](manifests/provenance.json)
- [Architecture](docs/architecture.md)
- [Unified setup](docs/setup.md)
- [Clean installation validation](docs/clean-install.md)
- [Graphical screensaver and lock display experiment](docs/screensaver.md)
- [Native lockscreen system helper (experimental, privileged)](docs/lockscreen.md)
- [Dependency management and AI tools](docs/dependencies.md)
- [Productivity suite and pinned shell plugins](docs/productivity.md)
- [Optional Ignideck integration](docs/ignideck.md)
- [Prototype capture](docs/prototype-capture.md)
- [Upstream notice](docs/UPSTREAM-NOTICE.txt)
- [Third-party notices](THIRD_PARTY_NOTICES.md)

## Community

- [Contributing](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security Policy](SECURITY.md)
- [Support](SUPPORT.md)

## License

Elkashyel builds on [Omarchy](https://github.com/omacom/omarchy), Hyprland, Quickshell, LazyVim and other upstream projects. The included upstream notice matches Omarchy's MIT license at the audited revision. The provenance manifest identifies compared widget files, patch inputs and owner-declared project assets; the owner approved publication of the remaining overlays and dependency scope with documented limitations; future imported material requires its own review. Original Elkashyel work is licensed under the [MIT License](LICENSE). Third-party code and assets remain subject to their respective licenses and terms; see [third-party notices](THIRD_PARTY_NOTICES.md).

<div align="center">

Built with care, discipline and purpose.

</div>
