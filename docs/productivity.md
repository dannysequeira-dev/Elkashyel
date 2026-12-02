# Productivity suite

Foundation v11 extends the dependency inventory with an additive `productivity` profile included in `full`. All system package changes remain operator-controlled; the helper never runs Pacman, upgrades the system, or installs packages from the AUR.

## Catalog

| Scope | Arch package candidates / integrations |
| --- | --- |
| Terminal | fzf, bat, eza, zoxide, atuin |
| Git | lazygit, git-delta, pinned fzf-git.sh |
| Completion | pinned fzf-tab |
| Containers and system | dive, btop, duf, dust |
| Development | direnv, just, tealdeer (tldr), go-yq (Mike Farah yq), xh, watchexec, hyperfine, shellcheck, shfmt, uv |
| Command correction | existing The Fuck, optional pay-respects fallback, fk alias |
| Workspace recovery | existing TPM, tmux-resurrect and tmux-continuum declarations in the managed tmux overlay |

The Go and Python implementations of yq conflict in Arch. Review any existing yq provider instead of replacing it. Do not reinstall tools already supplied by Omarchy or Mise. Package names are candidates, subject to the VM's local repository metadata.

## Review system packages

```bash
python3 bin/elkashyel-deps doctor --profile productivity
pacman -Qu
pacman -Sp --needed --print-format '%n %v' fzf bat eza zoxide atuin lazygit git-delta dive btop duf dust direnv just tealdeer go-yq xh watchexec hyperfine shellcheck shfmt uv
```

Review missing packages and existing providers before installation. The VM deliberately holds its kernel and has a locally adapted Quickshell runtime. Do not refresh package databases or attempt a partial upgrade. If any unrelated package would be upgraded, a package conflict appears, or repository coherence is uncertain, stop and use the supported update path after a recoverable snapshot. Do not blindly install the entire candidate list.

## Pinned shell plugins

```bash
python3 bin/elkashyel-plugins install
python3 bin/elkashyel-plugins install --apply
python3 bin/elkashyel-plugins doctor
```

The two checkouts are stored beneath `~/.local/share/elkashyel/plugins`, independent of the configuration journal. Existing mismatched or modified checkouts are refused; the helper does not update or delete them. Downloading and checking out the fixed upstream commits requires trusted Git configuration and network access. Review the exact sources before applying:

- [fzf-git.sh](https://github.com/junegunn/fzf-git.sh/tree/57ef995e245923ae05721e876c42100a1896ad6c)
- [fzf-tab](https://github.com/Aloxaf/fzf-tab/tree/24105b15714bfec37989ed5c5b6e60f572253019)

These are exact revision pins, not a security audit or a guarantee of source integrity beyond Git's object verification. The helper does not execute the plugins. Shell startup sources the existing trusted user-local checkouts; it never downloads them.

## Interactive trial

From the repository root, start a separate Zsh session using its normal configuration. For a clean ordering test, use `zsh -f`, then `autoload -Uz compinit; compinit -D`. Source the repository's overlay:

```zsh
source modules/terminal/.config/elkashyel/zsh/interactive.zsh
bindkey '^R'
bindkey '^T'
bindkey '^[^['
bindkey '^I'
type z zi fk lg gdiff gshow
```

Use Ctrl-T for file search, Alt-C for directory search, Ctrl-G followed by Ctrl-B for the upstream Git branch picker, Tab for completion, and double Escape to edit the sudo prefix. Verify bindings rather than assuming they survived upstream initialization. The overlay initializes completion if needed, lets fzf-tab capture the native Omarchy completion router when available, and reasserts the enabled plugin's Tab binding after native prompt hooks. Validate ordinary completion, the FZF ** trigger, and Omarchy command completion in a fresh terminal; the integration does not remove native hooks.

The correction alias fk delegates to the existing correction command. gdiff and gshow request Delta through a per-invocation Git configuration; neither changes .gitconfig. zoxide initializes only if its command exists and a z function is not already defined.

Atuin and direnv shell hooks are deliberately opt-in during this phase:

```zsh
export ELKASHYEL_ENABLE_ATUIN=1
export ELKASHYEL_ENABLE_DIRENV=1
source modules/terminal/.config/elkashyel/zsh/interactive.zsh
```

Prefer a fresh disposable interactive shell for each test to avoid double-loading hooks. Atuin requests disabled auto-sync, update checks, and immediate execution; verify effective settings against the installed version. Do not log in, import history, enable AI session tracking or configure sync as part of acceptance. Local shell history is sensitive: built-in secret filters are not exhaustive. Never put secrets directly on command lines. direnv may execute already-authorized .envrc files; never authorize unfamiliar repository code. Test it with a harmless temporary .envrc and explicit direnv allow.

## Permanent shell deployment

For an existing active managed Zsh, review and apply a narrow transactional update:

```bash
python3 bin/elkashyel update --component zsh
python3 bin/elkashyel update --component zsh --apply
```

The command verifies the active .zshrc snapshot and the two installed terminal sources against the receipt. It changes only the managed terminal sources and receipt, not .zshrc, the other active components, or live sessions. The latest transaction can be reversed using the normal rollback command, provided no later transaction or conflicting edit intervenes. Open a new terminal after deployment.

Configure explicit user-level Mise defaults for the verified runtimes (this writes the user's Mise configuration, outside the Elkashyel journal):

```bash
mise use -g aqua:Schniz/fnm@1.39.0 aqua:pnpm/pnpm@12.25.1 core:dotnet@10.0.404
```

The Zsh overlay initializes a working fnm after native Omarchy startup, with automatic directory selection enabled and package.json engine resolution disabled. Set ELKASHYEL_ENABLE_FNM=0 before sourcing to opt out. No runtime is installed by the overlay. Verify the selected default and project-specific Node versions in a fresh terminal; do not assume precedence across all projects.

To explicitly persist the verified local Atuin and direnv hooks, create empty user-owned marker files:

```bash
touch ~/.config/elkashyel/enable-atuin ~/.config/elkashyel/enable-direnv
```

Remove the corresponding marker to disable it on subsequent startups, or set ELKASHYEL_ENABLE_ATUIN=0 / ELKASHYEL_ENABLE_DIRENV=0 before sourcing. These optional markers are outside the managed receipt. The hooks do not migrate or delete history, credentials or authorized .envrc files.

## Workspace recovery

The tmux overlay already declares resurrect and continuum, sets a 15-minute save interval, disables pane-content capture and requests restoration of layout. Verify TPM and both plugin directories locally; do not reinstall or replace an existing checkout automatically. The reference VM installed [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect/tree/cff343cf9e81983d3da0c8562b01616f12e8d548) and [tmux-continuum](https://github.com/tmux-plugins/tmux-continuum/tree/0698e8f4b17d6454c71bf5212895ec055c578da0) at these exact commits under ~/.tmux/plugins. An isolated reference VM test saved and recovered two windows and three panes after restarting its private tmux server. The test exposed a missing hostname executable; install the reviewed Arch inetutils package if needed (now included in the desktop inventory). No network services need to be enabled. Continuum's periodic save and client focus recovery still require validation. Saving and restoring does not preserve live processes, agent execution state, terminal contents, secrets or unsaved editor buffers. Test in an isolated tmux server, not the current working session.

## Acceptance

Run the entire offline suite, shell syntax check, read-only inventory, actual tool execution, FZF keybindings, local Atuin settings, direnv authorization, and tmux recovery smoke checks. Confirm clean boot and installer rollback before merging. This phase does not automatically modify Git global settings, log into Atuin, authorize .envrc files, grant Docker privileges, or migrate credentials. External package/plugin provisioning is not rolled back by the configuration journal.
