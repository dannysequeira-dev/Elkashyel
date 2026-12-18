# Architecture

Elkashyel is a modular overlay on a working Omarchy installation.

## Module boundaries

| Module | Ownership |
| --- | --- |
| desktop | Theme assets, Hyprland appearance and motion overrides |
| shell-ui | Launcher, workspaces, dashboard and native shell integration |
| terminal | Foot, Zsh, Starship, tmux |
| editor | Neovim overlays, language tooling, optional Claude Code |
| presentation | Fastfetch, graphical screensaver and About |
| lockscreen | Version-checked appearance-only patch; never PAM or session control |
| plymouth | Optional, only on explicitly supported boot configurations |
| ignideck | Optional independent integration |

## Lifecycle contract

Plan before applying. Detect upstream versions and dependencies. Use explicit per-file ownership and checksums. Back up original files and record absent targets. Never follow untrusted destination symlinks. Refuse conflicts unless an explicit, reviewed resolution is supplied. Use atomic writes where possible. Rollback must restore only managed changes and refuse to overwrite subsequent user edits. No automatic privileged modifications by default.

Keep user settings separate from distributed defaults. Resolve paths at install time. Preserve upstream licenses and notices. Never ship machine-specific recovery packages.

## Optional Ignideck integration

A separate helper provisions the pinned Ignideck checkout and delegates its native installation, excluding OmniRoute. Ignideck generates shell functions with no rc targets; Elkashyel loads them only through an explicit marker in its managed Zsh overlay. This preserves the .zshrc activation snapshot. Independent ownership and recovery are documented in [Ignideck integration](ignideck.md). Existing installations are not automatically adopted.

## Unified setup coordinator

Foundation v13 adds a root shell entry point and a Python coordinator around existing helpers. It defaults to a local plan, requires explicit apply and component activation, and never bypasses the underlying installer ownership or active-component guards. The coordinator skips current staging, defers activation checks until needed sources have been staged, and stops subsequent steps on failure. Independent configuration transactions and external tool journals remain independent; no cross-installer rollback is implied. See [unified setup](setup.md).

## Validation gates

- Static syntax, manifest and path checks; secret and provenance review.
- Clean Omarchy install, second install with no drift, update and rollback.
- Verify native lock/unlock and idle behavior on each supported upstream version.
- Verify terminal image support inside and outside tmux; allow text fallback.
- Verify screensaver launch, exit, native idle integration and lock priority.
- Verify About entry point and multi-monitor behavior.
- Test optional boot integration separately with recovery access.

Current prototype: graphical screensaver and About tested independently; native entry-point integration remains incomplete. Plymouth absent on Try Omarchy. Quickshell local rebuild was an environment repair, not a product dependency.

v1.0.0 is the first stable public release for the documented, owner-tested scope. Optional privileged, boot and cross-version compatibility gates remain separate; no unattended production installer is claimed.
