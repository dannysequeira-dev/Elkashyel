# Changelog

## v1.0.0 — 2026-12-17

First stable release — Foundation v15. Owner-confirmed fresh-install, repeat, reboot and recovery acceptance; compatibility remains limited to the documented environments.

### Added
- Unified clean Omarchy installation and explicit activation for the native desktop, terminal and editor.
- Reversible Elkashyel theme selection, pinned developer runtimes, and interactive Docker/Compose/Buildx/LazyDocker provisioning.
- Optional productivity, native Ignideck and graphical screensaver integrations; privileged lockscreen helper remains separately opt-in and exact-version scoped.
- Offline release inventory/provenance audit for all managed resources.
- Compatibility, security boundary and fresh-environment acceptance checklist.
- Exact upstream widget and lockscreen patch provenance, plus owner-declared project asset origins.

### Hardened
- Regular-file, nonblocking installer locks.
- Shell plugin checkout verification rejects hidden index changes and inherited Git overrides.
- Configuration transactions cannot mutate managed theme resources while a native theme preference journal exists.
- Theme select/restore shares the configuration mutation lock.
- CI validates inventory and uses a pinned checkout action.

## Foundation v14 — development merge (2026-12-17)

- Clean native Omarchy desktop, terminal and editor activation paths.
- Zsh prerequisite detection, explicit container provisioning, and restorable native Elkashyel theme selection.
- Existing-reference-VM compatibility reported by operator; full clean-machine acceptance explicitly deferred. This was a development merge, not a stable release.
