# Optional Ignideck integration — Foundation v12 preview

Ignideck remains a separate project and is excluded from all default and full configuration/dependency profiles. Its release v0.1.0-alpha.1 resolves to commit `575b1e3c1ee5acd019d7a7cd8b4f1c4fdd8763e9` (annotated tag, unsigned); see [release](https://github.com/dannysequeira-dev/ignideck/releases/tag/v0.1.0-alpha.1). Exact commit and local checkout checks are not a signature or a complete supply-chain audit.

## Boundaries

Elkashyel coordinates the checkout, an integration receipt and an explicit Zsh opt-in marker. Ignideck owns Claude settings, agents, tools, backups, checkpoints and generated shell functions. Elkashyel's Neovim overlays launch the native Claude executable and do not manage Claude user settings. Codex remains independent.

The upstream shell component generates its function file even with an empty shell target list (`--shells=`, supported by the pinned CLI parser). This avoids writing .zshrc, which Elkashyel's activation journal tracks byte-for-byte. Elkashyel's staged interactive overlay sources that generated file only with an exact opt-in marker, and refuses existing command-name collisions. No startup download, model call or executable replacement is added. Bash is not automatically integrated by this adapter.

## Reference VM acceptance

Start with a recoverable VM snapshot and a clean branch. Run as a regular user, never sudo. Normal Omarchy home and XDG paths are required. Existing/legacy Ignideck data or alternate environment overrides require manual upstream migration; they are not silently adopted.

```bash
python3 -m unittest discover -s tests -v
python3 bin/elkashyel doctor --profile full
python3 bin/elkashyel-deps doctor --profile ignideck
python3 bin/elkashyel-ignideck doctor
python3 bin/elkashyel-ignideck checkout --dry-run
```

Review the pin, prerequisites and existing installation state. Default stable checkout: `~/.local/share/elkashyel/integrations/ignideck`. The optional `--checkout PATH` must consistently name a stable path under HOME; never move it while installed. The helper rejects differing remotes/commits/tags, dirty or ignored files and symlinks. A failed clone never publishes its staging checkout. The normal Git config and locally installed tools must be trusted.

```bash
python3 bin/elkashyel-ignideck checkout --apply
python3 bin/elkashyel-ignideck checkout --apply
python3 bin/elkashyel-ignideck doctor
python3 bin/elkashyel-ignideck native --dry-run
```

The Elkashyel doctor and checkout plan are local inventory; they do not invoke Claude, Node, Docker or provider wrappers. The separate native preview invokes the reviewed upstream CLI with `--dry-run --offline` and can query tool versions (Omarchy wrappers may fetch updates). Upstream apply can download optional native tools. Resolve its prerequisite/manual warnings before continuing.

```bash
sha256sum ~/.zshrc
python3 bin/elkashyel-ignideck native --apply
sha256sum ~/.zshrc
python3 bin/elkashyel update --component zsh --dry-run
```

Compare the two .zshrc hashes; they must agree. The native command excludes OmniRoute and user-skills, supplies no credentials, no force, no --install-missing and no shell rc targets. It preserves native Claude authentication and uses upstream supported merging and backup behavior, not a blanket guarantee that third-party plugin installers never mutate their own state. Existing model choices win. No agent inference is necessary for this acceptance. Inspect the installation report, including optional tools and model strategy, before activation.

If active Zsh passes the targeted update plan:

```bash
python3 bin/elkashyel update --component zsh --apply
python3 bin/elkashyel-ignideck enable-shell --dry-run
python3 bin/elkashyel-ignideck enable-shell --apply
exec zsh
```

In the new Zsh:

```bash
whence -w ignideck claude-native claude-auto claude
ignideck version
ignideck status
ignideck doctor --skip omniroute,user-skills --shells=
node --version
pnpm --version
dotnet --version
bindkey '^I'
bindkey '^R'
bindkey '^T'
bindkey '^[^['
python3 bin/elkashyel doctor --profile full
```

The scoped upstream doctor omits intentionally skipped routing and rc targets. It may still query native tool versions. Verify Claude remains the existing executable, Codex and the Neovim terminal remain usable, and the shell functions appear in a fresh tmux pane and Neovim terminal. Check native-only policy without changing it, and inspect reports locally (do not paste tokens, auth files or private state). Confirm that the desired agent profiles, Ponytail, Agent Skills, Graphify, Spec Kit and Task Observer were installed or explicitly reported as manual; configuration is not evidence of actual model switching. Repeat the native installation and marker activation, inspect the upstream plan and verify no duplicate source blocks. Reboot and rerun diagnostics.

## Recovery and ownership

If upstream install fails, review its own report and rollback status. The receipt records the selected checkout before upstream execution, but is not proof of success. For an interrupted run with upstream state marked running/failed, repeat with `native --apply --resume`; otherwise review the plan and retry. Never delete the receipt to bypass an ownership conflict.

Disable only Elkashyel's shell hook with:

```bash
python3 bin/elkashyel-ignideck disable-shell --dry-run
python3 bin/elkashyel-ignideck disable-shell --apply
exec zsh
```

If necessary, use the pinned checkout's own CLI for its reviewed rollback/uninstall (read [upstream commands](https://github.com/dannysequeira-dev/ignideck/blob/575b1e3c1ee5acd019d7a7cd8b4f1c4fdd8763e9/docs/commands.md)). Do not use purge flags. The checkout, existing credentials, checkpoints and shared tools are never automatically removed by Elkashyel. Elkashyel's regular rollback applies only to its own configuration transaction; it does not rollback Ignideck. The integration receipt and marker are independent of the regular installer journal.

OmniRoute configuration is deliberately outside this helper: only the user may opt in through Ignideck's own installation and provider flow after reviewing its Linux platform restrictions, keyring and isolation checks. Do not supply provider keys in Elkashyel or bypass native-only policy. The native hook is not a security boundary and does not claim to enforce future upstream policy changes.

## Evidence and limitations

### Reference VM evidence — December 2, 2026 (Costa Rica)

- 99/99 local automated tests passed in 16.361 seconds, including Zsh syntax and integration tests. [PR CI run 47020350190](https://github.com/dannysequeira-dev/Elkashyel/actions/runs/47020350190) passed for the implementation commit.
- Exact release checkout verified; the second checkout did not clone again. Native offline preview passed.
- Native installation completed on Arch/Linux x64 with Node 24.23.0 and existing Claude Code 2.1.334 (lock 2.1.332; no replacement). Ponytail 5.3.3, Agent Skills 0.6.18, Claude Code Setup 1.0.0, Graphify 0.9.119, Spec Kit 1.2.6 and the pinned Task Observer 3.12.0 source were installed or fetched as appropriate; scoped doctor verified them. Secret Service was available, and Claude Auto state was owner-only. Existing theme was kept.
- The .zshrc SHA-256 remained identical before and after native installation and targeted overlay activation. Zsh exposed ignideck, claude-native and claude-auto as functions while Claude and Codex remained commands.
- Node 24.23.0, pnpm 12.25.1, .NET 10.0.404 and the existing FZF-Tab, Atuin, FZF and double-Escape bindings remained intact. Elkashyel doctor reported zero changes and the working tree was clean.
- A second native installation recorded a completed run. The marker was absent during the disable test and functions disappeared; explicit re-enable restored them without another native install. Doctor again reported zero changes.
- The maintainer reported successful final reboot/persistence and tmux/Neovim terminal checks. Raw output for those final checks was not retained in the acceptance discussion.

### Remaining limitations

The full second-install plan and raw final reboot/secondary-terminal logs were not supplied; do not claim byte-for-byte idempotency. The hook disable/re-enable test is not a full Ignideck rollback. Actual native authentication and model delegation, end-to-end Claude Auto inference, complete upstream uninstall/recovery, clean-machine installation and routed isolation are unverified. OmniRoute was excluded and remained stopped. The Docker service and Compose 5.8.1 were present, and privileged Docker reported Engine 29.10.1; the unprivileged user initially lacked socket access, so native acceptance does not establish unprivileged Docker access. No automatic Docker group or privileged system modification is made by this adapter.

The upstream tag is unsigned and the pinned commit is not a full supply-chain audit. Acceptance is restricted to this reference VM, not a general Linux release claim.
