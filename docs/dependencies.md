# Dependency management — Foundation v11 preview

The unprivileged dependency helper is independent of the configuration installer and the privileged lockscreen helper. It inventories the existing workstation and plans explicit installations. No packages, daemon settings, group membership, shell defaults, authentication, credentials or system files are changed by a plan.

## Dependency profiles

These are dependency profiles, not the existing five configuration staging profiles. They may be selected repeatedly; groups are additive and deduplicated.

| Profile | Scope |
| --- | --- |
| foundation / desktop | Git and CLI utilities; terminal, editor and existing Omarchy runtime |
| developer | Base tools, compiler prerequisites, fnm, Node.js, Python, Java, Go, Rust, .NET and pnpm |
| containers | Docker Engine, Compose, Buildx and LazyDocker package inventory |
| ai | Developer prerequisites, Claude Code and OpenAI Codex CLI |
| productivity | Terminal, Git, infrastructure and engineering utilities; see [productivity](productivity.md) |
| full | Base, desktop, developer, containers, both coding agents and productivity |
| ignideck | Optional integration inventory; separate pinned checkout helper; excluded from full by design |

## Inventory and planning

Run as a regular user:

```bash
python3 bin/elkashyel-deps doctor --profile full
python3 bin/elkashyel-deps plan --profile full --profile ignideck --json
```

The package inventory queries the local Pacman database without synchronization or network access. A PATH result is not a version or functional health check; shims can exist without an active tool. Alternative providers and upstream-managed binaries need review. A missing package does not necessarily imply a missing executable. Omarchy, Hyprland and Quickshell remain upstream-managed. The helper lists missing package candidates only, not upgrade commands. Existing PATH providers are reported separately as alternatives to review, not automatically replaced. Do not blindly perform a system upgrade on a pinned Try Omarchy guest. It never executes Pacman installation, sudo, an AUR helper or a remote shell installer.

## Exact user tool versions

Mise manages most user tools; fnm is the preferred development Node version manager. Omarchy's separate Mise Node installation stays intact. Supply an explicit release for each desired tool. Examples below demonstrate the syntax, not an approved workstation lockfile or a claim that these example releases are suitable.

```bash
python3 bin/elkashyel-deps install --profile developer --pin node=24.0.0 --dry-run
```

After reviewing the selected release, add `--apply` instead of `--dry-run` to execute the planned `mise install` or `fnm install` command. Existing user Mise configuration and installation sources must be trusted by the operator. Mise handles installation and reuse; the helper does not force reinstalls or update global defaults. Activation is separate (`mise use` or `mise exec` with a reviewed version). Network access may be required for an actual installation.

Pins can also be supplied through `--pins-file <path>`, a JSON object mapping tool names to exact release strings. Duplicate or out-of-profile keys, moving aliases, arbitrary backend identifiers and unsafe version strings are refused. Accepted keys are fnm, node, python, java, go, rust, dotnet, pnpm and codex. Actual version availability, Java vendor syntax, runtime build requirements and third-party installer support must be verified by Mise; a syntactically valid release string is not proof of availability.

The reference VM uses Mise 2026.10.25 and Omarchy-managed rolling gh, Node, Claude Code and Codex. The agent wrappers can lazily download or update their tools even on a version query. Preserve the upstream configuration and do not invoke wrappers as part of a read-only inventory.

The sanitized observed versions are recorded in [toolchains.json](../manifests/toolchains.json), which is an inventory, not a lockfile. [development-pins.json](../manifests/development-pins.json) proposes Node 24.23.0 (LTS), .NET SDK 10.0.404 (LTS), and pnpm 12.25.1 for installation testing. Node 24 is a separate compatibility choice, not a replacement for Omarchy's runtime. The system Python, Java, Go and Rust remain untouched; independent pins for them may be added per project. These three candidate releases were checked against [Node's release index](https://nodejs.org/download/release/v24.23.0/), [Microsoft's .NET 10 downloads](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) and [pnpm release notes](https://github.com/pnpm/pnpm/releases/tag/v12.25.1), and have now been installed through the helper on the VM. fnm 1.39.0 and Node 24.23.0 were also verified by executing them in an isolated shell. pnpm 12.25.1 and .NET SDK 10.0.404 installation and explicit execution succeeded; .NET reported runtime 10.0.15. Omarchy Node 26.14.0 remained active outside the isolated development session.

```bash
python3 bin/elkashyel-deps install --profile developer --pins-file manifests/development-pins.json --dry-run
```

After reviewing the plan, install the exact candidates explicitly. Prefer testing each tool independently before the combined install. The native pnpm backend does not require a separate npm install. Verify backend availability with the installed Mise registry; the helper does not override local locked-mode policy or minimum release age. These pins are not a complete cryptographic lockfile: transitive dependencies, package artifact checksums, registry state and underlying Arch packages require separate release work. User installs are not transactional with the configuration or privileged journals; if Mise or fnm partially fails, inspect its state and repeat the reviewed command. Do not automatically remove shared runtime versions on rollback.

## fnm and Node development sessions

Bootstrap fnm independently using the pinned upstream release [v1.39.0](https://github.com/Schniz/fnm/releases/tag/v1.39.0):

```bash
python3 bin/elkashyel-deps install --profile developer --pin fnm=1.39.0 --dry-run
python3 bin/elkashyel-deps install --profile developer --pin fnm=1.39.0 --apply
mise exec aqua:Schniz/fnm@1.39.0 -- fnm --version
mise exec aqua:Schniz/fnm@1.39.0 -- python3 bin/elkashyel-deps install --profile developer --pin node=24.23.0 --apply
mise exec aqua:Schniz/fnm@1.39.0 -- fnm exec --using=24.23.0 node --version
```

Run these from the repository root. The planner refuses to execute Node installation if fnm is not already visible on PATH, even if the plan also pins fnm. This is deliberately a two-step bootstrap. The helper does not edit shell startup files or select a global Node version; fnm itself may create a default alias on the first installation.

For an isolated interactive development shell, start from the repository root with:

```bash
mise exec aqua:Schniz/fnm@1.39.0 -- zsh -f
eval "$(fnm env --shell zsh --use-on-cd --resolve-engines=false)"
fnm use 24.23.0
node --version
```

Use exact `.node-version` or `.nvmrc` in projects. Exit this shell to return to the original Omarchy session. Do not add competing automatic hooks to global startup files until their interaction with Mise's PATH hooks is tested; persistent shell integration is a separate acceptance gate. The isolated shell intentionally skips normal Zsh user configuration.

## Interactive command correction

The managed Zsh configuration binds double Escape in the Emacs keymap to a buffer-only sudo toggle. An empty buffer recalls the previous history entry; execution still requires Enter. This intentionally takes precedence over other double-Escape widgets.

The correction command `fuck` is optional: use an existing The Fuck installation, or fall back to an existing pay-respects installation with its command-not-found hook disabled. The shell does not install either tool automatically. The Fuck 3.32 has compatibility issues with Python 3.14; an operator may test it in an isolated uv environment using `uv tool install --python 3.11 --with setuptools==80.9.0 thefuck==3.32`. This compatibility recipe has not been validated on the reference VM. Review corrections before accepting them: the original tool can re-run a previous command to gather its output. Do not enable automatic confirmation.

See [The Fuck](https://github.com/nvbn/thefuck) and [pay-respects](https://github.com/iffse/pay-respects). Test the repository's interactive.zsh in a disposable interactive Zsh session before deploying through the managed installer. Do not edit the installed managed file directly.

## AI tools

- [Claude Code native installation](https://code.claude.com/docs/en/setup): operator-reviewed manual installation using the official vendor instructions if absent; preserve the existing provider, with no automatic execution of remote installer scripts or authentication.
- [OpenAI Codex CLI](https://github.com/openai/codex): preserve the existing Omarchy provider. An explicit optional pin uses `aqua:openai/codex`, the native release backend listed in the Mise registry; it requires a compatible Mise version and needs end-to-end testing. No agent pin is included in the development manifest. Authentication, sandbox and approval settings remain under the user's control.
- [Ignideck](https://github.com/dannysequeira-dev/ignideck): separately selected inventory and optional native-first integration (reference VM accepted); see [Ignideck integration](ignideck.md). Not automatically installed.

No API keys, login tokens, model routing settings or agent permission policies are read, generated or modified by this helper. Codex and Claude Code are independent tools; no subscription or API access is provisioned.

## Docker

The dependency helper remains inventory-only for system packages. Foundation v14's unified setup adds explicit container provisioning (see [unified setup](setup.md)):

```bash
./install.sh --dry-run --containers
./install.sh --apply --containers
```

This also stages the default configuration profile on apply. If only container packages are needed independently, use `python3 bin/elkashyel-workstation containers --dry-run`, then the equivalent `--apply` in an interactive terminal. Only missing official packages are requested; existing packages are not reinstalled. Known pending updates or a transaction touching installed packages cause refusal. No database refresh, full system upgrade, daemon enablement, socket permissions or group membership is handled automatically. The CLI verification does not establish daemon or container execution health.

Package inventory includes Docker Engine, Compose, Buildx and LazyDocker, but does not verify their actual availability in the guest's package repositories or daemon readiness. Compose and Buildx may be CLI plugins rather than standalone commands. Rootless mode remains optional. Inspect local repository metadata with `pacman -Si docker docker-compose docker-buildx lazydocker` before choosing a compatible provisioning path. Do not force a full system upgrade on the pinned guest. Arch does not support partial upgrades: inspect `pacman -Qu` and `pacman -Sp --needed --print-format '%n %v' docker docker-compose docker-buildx lazydocker` without refreshing databases. This is only a diagnostic, not proof of compatibility. If upgrades are pending or repository coherence is unknown, stop and use the supported guest update path after a recoverable VM snapshot, or a separate container host. See [Arch system maintenance](https://wiki.archlinux.org/title/System_maintenance#Partial_upgrades_are_unsupported). The docker group is root-equivalent; never grant membership automatically. Enabling the service or granting access to the Docker socket has security implications; this remains an explicit operator decision. The helper never adds users to the docker group.

## References and acceptance gates

- [Mise core runtimes](https://mise.jdx.dev/core-tools.html)
- [Mise registry](https://mise.jdx.dev/registry)
- [Codex official repository](https://github.com/openai/codex)
- [Claude Code installation](https://code.claude.com/docs/en/setup)

Offline tests exercise profile selection, fixed backend plans, pin validation, no-op planning, explicit apply dispatch and root refusal using mocks. They do not verify package availability, actual downloads, runtime installation, Docker services or AI authentication. Before merge, run the suite and inspect full inventory on the prototype VM. Before a release, validate actual pinned installs, repeat execution, activation, clean guest provisioning, supply-chain constraints and recovery for external package managers.
