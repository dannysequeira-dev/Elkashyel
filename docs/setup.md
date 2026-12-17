# Unified setup — Foundation v14 candidate

Elkashyel is an overlay for an existing, working Omarchy installation, not a distribution installer. The root `install.sh` is a small entry point to `bin/elkashyel-setup`, an unprivileged coordinator of the already-reviewed helpers. Its default is a local plan, not an installation.

## Quick start

Clone and review the source, take a recoverable VM snapshot, and resolve the dependency inventory for your machine before applying. Do not run this script as root or pipe remote shell scripts into a shell.

```bash
git clone https://github.com/dannysequeira-dev/Elkashyel.git
cd Elkashyel
./install.sh
./install.sh --apply --activate core
```

The default configuration profile is `full`. `./install.sh --apply` stages the selected profile only. `--activate core` explicitly activates Fastfetch, Zsh, Foot and tmux; Foot and tmux replace their target files with backups in the configuration journal. No automatic desktop reload or shell restart is performed. A new session is required to load changes.

To request the optional development and AI integrations in the same invocation, preview and then apply the identical selection:

```bash
./install.sh --dry-run --activate core --development-tools --plugins --atuin --direnv --ignideck
./install.sh --apply --activate core --development-tools --plugins --atuin --direnv --ignideck
```

These commands assume the necessary existing packages, native Claude Code, Node, Mise, Atuin and direnv are already accessible. They do not install system packages or authenticate. The plan does not execute agent version probes or fetch repositories. Native Ignideck's own offline preview is deferred until after its checkout during explicit apply; its probes can invoke existing wrappers.

## Selection

| Option | Scope |
| --- | --- |
| `--profile foundation/desktop/developer/ai/full` | Stage the chosen configuration profile; default full |
| `--activate core` | Fastfetch, Zsh, Foot, tmux |
| `--activate COMPONENT` | Repeatable selection of fastfetch, zsh, foot, tmux, nvim, hyprland, shell or screensaver |
| `--clean` | Select native activation for Zsh, Foot, Hyprland, shell and Neovim rather than legacy migration |
| `--development-tools` | Separate exact fnm 1.39.0 bootstrap followed by Node 24.23.0, pnpm 12.25.1 and .NET SDK 10.0.404 provisioning |
| `--containers` | Install missing official Arch Docker, Compose, Buildx and LazyDocker packages after local preflight and interactive confirmation |
| `--keep-theme` | Retain the current Omarchy theme instead of selecting Elkashyel during clean Hyprland/shell activation |
| `--plugins` | Existing pinned FZF Git and fzf-tab checkout helper |
| `--atuin`, `--direnv` | Explicit user-owned shell markers; requires requested Zsh activation and existing binary |
| `--ignideck` | Existing pinned native-only Ignideck checkout, install and shell marker; requires requested Zsh activation |
| `--dry-run`, `--apply` | Mutually exclusive; no option means plan only |

Selections are deterministic and deduplicated. Activations must be compatible with the staged profile. Neovim requires both developer and AI overlays (full profile) and the existing supported LazyVim configuration/extras. The default Hyprland and shell path remains the exact legacy prototype migration. In v14, `--clean` explicitly selects reviewed native Zsh, Foot, Hyprland, shell and LazyVim activation; see [clean installation validation](clean-install.md). Screensaver requires the supported login profile and is opt-in. Example for the existing reference VM with these components already active:

```bash
./install.sh --dry-run --activate core --activate nvim --activate hyprland --activate shell --activate screensaver
```

Do not activate those migrations blindly on a new installation. LazyVim plugin synchronization, TPM/resurrect/continuum provisioning, system upgrades, Docker daemon/socket permissions, boot/lockscreen modifications, terminal selection, global runtime selection and real AI login/routing are separate operator-reviewed steps. See [dependencies](dependencies.md), [productivity](productivity.md), [Ignideck](ignideck.md) and [lockscreen](lockscreen.md). The optional Atuin and direnv markers preserve existing user files and never import history, sync accounts or authorize .envrc files. Existing environment overrides take precedence.

## Clean desktop and containers

On a supported, existing clean Omarchy installation, resolve system prerequisites (including Zsh and Mise), then preview the complete selected desktop/developer scope:

```bash
./install.sh --dry-run --clean --activate core --activate hyprland --activate shell --activate nvim --development-tools --plugins --containers
```

When the plan is accepted, repeat with `--apply` from an interactive terminal. Add `--atuin --direnv --ignideck` only after their prerequisites are functional. Screensaver activation is a separate opt-in.

- `--containers` previews local Pacman state without sudo, database refresh or downloads. On apply it refuses known pending system updates or a plan that touches installed packages, requests normal interactive Pacman confirmation for missing packages, and verifies Docker/Compose/Buildx/LazyDocker CLI versions. The user must confirm repository snapshot coherence; a successful local print plan does not prove current mirror compatibility. Do not refresh the database or attempt a partial upgrade if installation fails. The coordinator never enables a daemon, changes socket access or adds users to the docker group.
- Clean Hyprland or shell activation selects the staged Elkashyel theme by default after configuration verification, via `omarchy theme set Elkashyel`. A theme already active is neither reselected nor adopted. The helper verifies staged theme bytes against the manifest and ownership receipt, and saves the previous native theme before the change. Omarchy may notify/reload the live desktop as part of its native operation. Use `--keep-theme` to opt out; legacy migration and stage-only setup do not select a theme.
- Theme selection shares the configuration installer's mutation lock and has a separate preference journal at `~/.local/state/elkashyel/theme-preference.json`. Restore the original theme before deactivation, rollback or uninstall that removes managed theme assets:

```bash
python3 bin/elkashyel-workstation restore-theme --dry-run
python3 bin/elkashyel-workstation restore-theme --apply
```

The configuration installer refuses any transaction modifying the managed theme resources while this preference journal exists. If the theme was selected outside Elkashyel and has no journal, choose another native theme manually before removing the assets. A subsequently selected unrelated theme is not overwritten. Interrupted native selection retains its journal; inspect the current theme and retry the reviewed operation. Package installation and native theme selection are not part of the configuration installer's atomic journal; packages are not automatically removed by rollback. Live Omarchy/Pacman acceptance remains required.

## Execution and recovery contract

1. Preflight the local staging plan, dependency inventory, requested optional helpers and existing activation state. The plan creates no coordinator lock or markers.
2. On apply, acquire a separate user-local setup lock. If selected files are current, skip staging, even on an already activated reference VM. If staging changes are needed while any component is active, stop rather than automatically deactivate or bypass the underlying installer guard.
3. Stage through the configuration installer only when changes are planned. When sources were not already staged, activation checks are necessarily deferred until staging commits. Check every selected activation before provisioning optional tools or performing any activation. A staging transaction may remain if a later preflight fails.
4. Provision explicitly selected container packages (interactive confirmation), exact-version user tools, plugins and native Ignideck using their helpers. The coordinator does not select global Mise defaults or silently install Claude Code. Native Ignideck excludes routing and user-skills; reject previously routed or unfinished upstream state and preserve the existing .zshrc snapshot.
5. Recheck activation plans and apply components in stable order. Enable explicitly requested markers only after configuration activation. Verify the selected source plan is empty and activations report already active. Finally, select the native theme for a clean desktop unless opted out. No model inference or authentication is performed; only selected missing container packages can invoke interactive sudo/Pacman, and native theme application may notify the live session.

Each helper retains its own transaction, ownership, backup or upstream journal semantics. The setup lock serializes coordinator calls only; do not run other helpers concurrently. External installers may write their own state, journals or partial downloads on failure. A repeated setup skips current configuration staging; optional external helpers may still check/download artifacts or record new runs. No byte-for-byte external idempotency or global atomic rollback is promised.

If a step fails, subsequent steps stop and the coordinator prints the successful apply steps reported so far. Inspect the failing helper and its state before retrying the same reviewed command. Do not automatically roll back successful stages or delete receipts. For configuration failures, use `python3 bin/elkashyel history` and the existing reviewed `rollback --dry-run` / `rollback --apply` workflow. For incomplete Ignideck runs, use its own reviewed resume or rollback procedure. The coordinator does not delete user-owned hooks or runtime installations.

## Acceptance gates

- Run the complete offline test suite on the branch and on the reference VM. The suite exercises real local staging/core activation in disposable homes and uses test doubles for network-dependent tooling.
- Confirm default and explicit dry runs create no state or configuration writes. Verify a repeated apply with already-active components creates no new configuration transaction and changes no existing shell snapshot.
- Exercise one-command selection of optional helpers with a recoverable reference VM; check versions, shell hooks, original keybindings, native tool paths, clean doctor and persistence after reboot. Do not authenticate or route requests just to test installation.
- Confirm conflict refusal and failure recovery using isolated fixtures; never corrupt the active VM to manufacture a failure.
- Foundation v14 must validate the real clean Omarchy path, including non-legacy desktop activation, manual prerequisites and runtime activation. Foundation v13 alone is not a claim of one-command reconstruction of an arbitrary clean machine or release readiness.

## Reference VM evidence — December 2, 2026 (Costa Rica)

- 122/122 local tests passed in 28.828 seconds; [implementation CI run 47026655891](https://github.com/dannysequeira-dev/Elkashyel/actions/runs/47026655891) passed for `299d7a3b29ac6a9fe81a4526fee4d9fa9e908df8`.
- Default and full-scope dry runs completed. The full plan detected zero staging changes, all eight active components, pinned FZF checkouts, existing Atuin/direnv markers and the verified native Ignideck checkout. Pacman inventory identified alternative providers for gh, Mise and uv rather than requesting their replacement.
- The full-scope apply completed in the existing reference VM: staging skipped; pinned fnm and development tools reused (Node already installed); both FZF checkouts verified; native Ignideck plan reported all selected steps current and apply recorded a completed run `20261203T032236-a068a3`; all eight component activations reported already active. Final verification reported zero changes.
- Before/after configuration transaction histories were identical (`diff -u` produced no output). The `.zshrc` SHA-256 matched before and after; the four existing FZF/Atuin/double-Escape keybindings remained intact. Working tree was clean and the independent full doctor reported zero changes. Node 24.23.0, pnpm 12.25.1 and .NET 10.0.404 remained active. Ignideck status was completed, OmniRoute stopped, and no Claude Auto inference runs recorded.
- Scoped native validation detected Docker 29.10.1 and Compose 5.8.1; Claude Code 2.1.335 was accepted above its minimum despite the upstream lock drift. This does not independently establish every Docker socket permission or how access was configured. No privilege changes were performed by the coordinator.

Acceptance is limited to repeat orchestration on the existing reference VM and the automated disposable-home fixtures. The full-scope command did not provision a clean desktop from scratch. A separate second full apply and post-v13 reboot were not recorded; the supplied before/after state supports the existing-VM repeat/reuse contract, not a complete external byte-for-byte idempotency claim. Real clean-machine provisioning and activation, reboot acceptance, external recovery, real AI inference/authentication and routed isolation remain outside this evidence. No general release or complete clean-install claim is made.
