# Unified setup — Foundation v13 candidate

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
| `--development-tools` | Separate exact fnm 1.39.0 bootstrap followed by Node 24.23.0, pnpm 12.25.1 and .NET SDK 10.0.404 provisioning |
| `--plugins` | Existing pinned FZF Git and fzf-tab checkout helper |
| `--atuin`, `--direnv` | Explicit user-owned shell markers; requires requested Zsh activation and existing binary |
| `--ignideck` | Existing pinned native-only Ignideck checkout, install and shell marker; requires requested Zsh activation |
| `--dry-run`, `--apply` | Mutually exclusive; no option means plan only |

Selections are deterministic and deduplicated. Activations must be compatible with the staged profile. Neovim requires both developer and AI overlays (full profile) and the existing supported LazyVim configuration/extras. Hyprland and shell are still exact legacy prototype migrations, not generic clean-install activation; screensaver requires the supported login profile and is opt-in. Example for the existing reference VM with these components already active:

```bash
./install.sh --dry-run --activate core --activate nvim --activate hyprland --activate shell --activate screensaver
```

Do not activate those migrations blindly on a new installation. Theme selection, LazyVim extra installation, TPM/resurrect/continuum provisioning, package upgrades, Docker permissions, boot/lockscreen modifications, global runtime selection and real AI login/routing are separate operator-reviewed steps. See [dependencies](dependencies.md), [productivity](productivity.md), [Ignideck](ignideck.md) and [lockscreen](lockscreen.md). The optional Atuin and direnv markers preserve existing user files and never import history, sync accounts or authorize .envrc files. Existing environment overrides take precedence.

## Execution and recovery contract

1. Preflight the local staging plan, dependency inventory, requested optional helpers and existing activation state. The plan creates no coordinator lock or markers.
2. On apply, acquire a separate user-local setup lock. If selected files are current, skip staging, even on an already activated reference VM. If staging changes are needed while any component is active, stop rather than automatically deactivate or bypass the underlying installer guard.
3. Stage through the configuration installer only when changes are planned. When sources were not already staged, activation checks are necessarily deferred until staging commits. Check every selected activation before provisioning optional tools or performing any activation. A staging transaction may remain if a later preflight fails.
4. Provision explicitly selected exact-version user tools, plugins and native Ignideck using their existing helpers. The coordinator does not select global Mise defaults or silently install Claude Code. Native Ignideck excludes routing and user-skills; reject previously routed or unfinished upstream state and preserve the existing .zshrc snapshot.
5. Recheck activation plans and apply components in stable order. Enable explicitly requested markers only after configuration activation. Verify the selected source plan is empty and activations report already active. No model inference, authentication, privilege escalation or live session reload is performed by the coordinator.

Each helper retains its own transaction, ownership, backup or upstream journal semantics. The setup lock serializes coordinator calls only; do not run other helpers concurrently. External installers may write their own state, journals or partial downloads on failure. A repeated setup skips current configuration staging; optional external helpers may still check/download artifacts or record new runs. No byte-for-byte external idempotency or global atomic rollback is promised.

If a step fails, subsequent steps stop and the coordinator prints the successful apply steps reported so far. Inspect the failing helper and its state before retrying the same reviewed command. Do not automatically roll back successful stages or delete receipts. For configuration failures, use `python3 bin/elkashyel history` and the existing reviewed `rollback --dry-run` / `rollback --apply` workflow. For incomplete Ignideck runs, use its own reviewed resume or rollback procedure. The coordinator does not delete user-owned hooks or runtime installations.

## Acceptance gates

- Run the complete offline test suite on the branch and on the reference VM. The suite exercises real local staging/core activation in disposable homes and uses test doubles for network-dependent tooling.
- Confirm default and explicit dry runs create no state or configuration writes. Verify a repeated apply with already-active components creates no new configuration transaction and changes no existing shell snapshot.
- Exercise one-command selection of optional helpers with a recoverable reference VM; check versions, shell hooks, original keybindings, native tool paths, clean doctor and persistence after reboot. Do not authenticate or route requests just to test installation.
- Confirm conflict refusal and failure recovery using isolated fixtures; never corrupt the active VM to manufacture a failure.
- Foundation v14 must validate the real clean Omarchy path, including non-legacy desktop activation, manual prerequisites and runtime activation. Foundation v13 alone is not a claim of one-command reconstruction of an arbitrary clean machine or release readiness.
