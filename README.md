# Elkashyel

A modular, reproducible engineering environment built on Omarchy.

> Josué 14:12

Elkashyel is an independent customization and development-environment project, not a Linux distribution or an Omarchy fork. It builds on a working Omarchy installation and preserves the upstream session, authentication, and update mechanisms.

**Status: foundation / pre-alpha.** A working prototype exists on Try Omarchy in QEMU; the portable installer is not yet implemented or validated on a clean installation.

## Scope

- Desktop: Midnight Azure & Gold palette, wallpapers, workspaces, launcher, clock/dashboard, and compositor effects.
- Engineering: Foot, Zsh, Starship, tmux, Neovim, language tooling, and optional Claude Code integration.
- System presentation: graphical Fastfetch, lock-screen appearance, graphical screensaver, and About view.
- Optional integrations: Ignideck and Plymouth (supported physical installations only).

## Design principles

- Install on top of Omarchy, never replace its authentication or boot stack.
- Explicit module ownership, compatibility checks, dry-run plans, backups, and reversible changes.
- No credentials, histories, machine identifiers, personal paths, or VM-specific repair packages in the repository.
- Preserve user modifications and upstream security updates. Fail closed on unrecognized privileged patch targets.
- Validate installation, repeat installation, update, rollback, and uninstall before release.

## Development

See [architecture](docs/architecture.md) and [prototype capture](docs/prototype-capture.md). Capture is local-only; review the output before sharing anything. No production installer or release is available yet.

## Licensing

License selection and upstream asset/code provenance review are pending. Do not redistribute upstream-derived plugin code without verifying its license and preserving required notices.
