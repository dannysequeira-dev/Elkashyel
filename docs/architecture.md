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

## Validation gates

- Static syntax, manifest and path checks; secret and provenance review.
- Clean Omarchy install, second install with no drift, update and rollback.
- Verify native lock/unlock and idle behavior on each supported upstream version.
- Verify terminal image support inside and outside tmux; allow text fallback.
- Verify screensaver launch, exit, native idle integration and lock priority.
- Verify About entry point and multi-monitor behavior.
- Test optional boot integration separately with recovery access.

Current prototype: graphical screensaver and About tested independently; native entry-point integration remains incomplete. Plymouth absent on Try Omarchy. Quickshell local rebuild was an environment repair, not a product dependency.

No release or production installer is claimed until the gates are complete.
