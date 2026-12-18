# Foundation v15 / v1.0.0 — release audit

Reviewed 2026-12-17 (Costa Rica). Baseline: [`fc84c31`](https://github.com/dannysequeira-dev/Elkashyel/commit/fc84c31e53e1bc9bdea7d82b95b0cac6f2cb8498), the merged v14 development candidate. The owner initially deferred release until live clean-install acceptance. On 2026-12-17 the owner reported completion of fresh installation, reboot and recovery and explicitly authorized the v15 squash merge and first public release. The owner subsequently approved the v1.0.0 tag and release publication on 2026-12-17, including the remaining review scope with the limitations below. The evidence scope remains narrow.

## Evidence and compatibility

| Scope | Evidence | Status |
| --- | --- | --- |
| Offline Linux configuration installers | Disposable homes, manifest integrity gate, regression suite; no actual package/desktop/AI operations by mocks | Automated release gate |
| Original Try Omarchy reference VM (QEMU) | v13 historical acceptance, v14 container/theme checks and apply reported successful by operator; second existing environment also reported successful, no new logs/version inventory captured | Existing-environment compatibility reported; not fresh install |
| Separate clean Try Omarchy guest | Omarchy 4.5.0-15, Hyprland 0.57.2-1, Quickshell 0.3.2.r7.g2b4501a-1; historical screenshot, activation and selected runtime downloads in [clean-install](clean-install.md) | Historical partial evidence plus owner-reported complete clean installation, repeat/reboot and recovery for v15; raw logs, exact live SHA and version inventory not independently captured |
| Physical workstation, newer upstream versions, other distributions | No direct evidence | Not certified; do not infer support |
| Screensaver / native lockscreen | Prototype and exact-version guest-specific evidence only | Experimental, opt-in; lockscreen excluded from unified setup |
| Docker and AI integrations | CLI verification and native-only integration reported on reference VM; no general daemon or authenticated workload proof | Separate operator-controlled gates |

The tested Omarchy build is a known reference, not a minimum supported version or a promise of forward compatibility. Keep unrelated user configuration, the native authentication mechanism and upstream update process intact.

## Audit findings and controls

| ID | Finding on v14 baseline | v15 treatment |
| --- | --- | --- |
| A-01 | The shared configuration installer used a normal file open for its lock; a special file could block it. | Require a nonsymlink regular file with nonblocking open. Also harden the optional privileged helper's lock. |
| A-02 | FZF plugin status could inherit Git repository/index overrides or optional index writes and did not reject hidden index flags. | Scrub inherited Git environment overrides, disable optional writes and fsmonitor, refuse assume-unchanged and skip-worktree flags. |
| A-03 | A separate native theme preference journal could outlive a rollback/uninstall of its managed assets. | Reject a transaction affecting theme resources until the preference is restored; serialize theme operations against configuration changes using the same installer lock. Previously selected, unowned themes still require manual review before deleting assets. |
| A-04 | No deterministic release manifest/notice integrity gate; CI checkout used a moving major tag. | Verify coverage and resource hashes in `scripts/release-audit.py`; CI runs it and uses the reviewed exact checkout commit. |
| A-05 | Source and asset provenance was underspecified. | Compare 11 vendored/adapted widget files to the exact Omarchy revision, match the two lock patch input hashes and retain the exact license. Record asset provenance from the owner and all 31 resource hashes; 18 project-specific overlay descriptions retain a review caveat. |
| A-06 | README profile defaults were ambiguous. | Document that direct installer defaults to foundation, unified coordinator to full. |

A manual review covered the installer/rollback boundaries, explicit Pacman privilege escalation, system-lockscreen allowlist, native shell and theme integration, Git checkout verification, configuration assets and secrets/privacy exposure in tracked files. A limited pattern search found no matching private keys, common token formats or hardcoded personal home paths in the inspected files; this is not proof that secrets, vulnerabilities, or license obligations are absent. PNG inspection found no text/EXIF identifier chunks. The external runtime/package dependency graph was not downloaded or scanned in this environment. Supply-chain review of Transitive Mise/fnm/npm/Arch dependencies, actual package signatures, and versions remains distinct from Git commit pins. Do not run a privileged script copied from an untrusted checkout.

## Offline quality gate

Run from the exact candidate checkout, as a regular user:

```bash
git status --short --branch
git rev-parse HEAD
git diff --check
python3 scripts/release-audit.py
python3 -m unittest discover -s tests -v
./install.sh --dry-run
```

Local candidate validation in the Linux scratch checkout: 170 tests collected, 169 passed, one intentionally skipped (Zsh-absent integration), zero failures; the inventory gate and unified setup dry-run also passed. Native theme calls and privileged package operations remain test doubles in the automated suite. Final remote CI is a separate gate.

The release inventory gate reports 31 managed resources and all five profiles. It verifies source/target correspondence, no symlinks or unlisted module files, complete provenance coverage, SHA-256 values, the preserved upstream notice and selected external pin agreement. It is intentionally network-independent, not a standalone vulnerability scanner, live install test, or legal certification. Changes to managed modules require updating the provenance inventory with a reviewed source and reason.

## Live acceptance procedure (retained for future releases)

Use a disposable, fresh working Omarchy VM, take a recoverable snapshot, and record the exact candidate SHA, package/kernel versions, runtime versions, plan outputs and observable results. Use a supported native repository update path; do not refresh only the package database. Resolve prerequisites explicitly before applying setup.

1. Run the offline gate above and `python3 bin/elkashyel-deps doctor --profile full`. Confirm Bash login, native shell state, clean LazyVim configuration, Zsh executable, Mise, and system dependencies.
2. Preview selected clean desktop/setup and containers:
   ```bash
   ./install.sh --dry-run --clean --activate core --activate hyprland --activate shell --activate nvim --development-tools --plugins --containers
   ```
   Review every conflict and package plan. Opt into Atuin, direnv, Ignideck or screensaver only after their prerequisites and individual plans pass. Do not authenticate or enable Docker privileges just to test the installer. Repeat with `--apply` after approval.
3. Verify `omarchy theme current`, `hyprctl configerrors`, Foot as the selected terminal, new Zsh session, tmux Ctrl-A and plugin restoration, launcher, clock/dashboard, workspaces, notifications and media controls, LazyVim/Mason and keymaps. If needed, select the default terminal using native Omarchy settings.
4. Verify actual selected fnm/Node/pnpm/.NET versions, Docker/Compose/Buildx/LazyDocker versions; review daemon/context/socket access separately and test a disposable container and volume only if approved. Verify optional integration and native lock/idle behavior without altering authentication.
5. Repeat the exact reviewed setup and independent doctors; verify managed state has no drift. Reboot and retest key behavior.
6. In a disposable snapshot, restore the theme with `python3 bin/elkashyel-workstation restore-theme --dry-run` then `--apply` if the preference is owned. For unowned theme selections, switch away with Omarchy first. Verify deactivation, rollback, backup/restore, uninstall, and a repeat setup; confirm original configuration bytes and permissions and preserve every conflict. Do not remove external packages or user data as part of rollback.
7. Capture real desktop evidence from the tested runtime (not generated mockups): full desktop with bar and workspace, terminal/tmux, dashboard/launcher, and editor. Remove private notifications, filenames, hostnames, messages and secrets before sharing. Record environment and SHA for every screenshot.
8. Recheck the compatibility matrix, remaining overlay authorship, upstream notices, and runtime dependency/security review. Review optional features separately; mark unsupported features as such, rather than claiming universal compatibility.

## Publication decision

- [x] v14 merged with documented development-only exception; final PR CI and main CI passed.
- [x] Owner confirmed the PNG assets are original AI-generated project assets without supplied third-party artwork.
- [x] Exact Omarchy widget/lock patch inputs and upstream notice matched; all managed resource hashes inventoried.
- [x] v15 merged at `ad77f35`; final PR CI and post-merge main CI passed. The release-preparation commit must pass CI before the tag is created.
- [x] Owner reported successful clean installation, repeat, reboot and recovery. Raw live logs and exact live version inventory were not captured in this review.
- [x] Owner approved the final screenshot/privacy review for publication; raw screenshots were not independently inspected or added to the repository in this review.
- [x] Owner approved the remaining overlay authorship and external dependency/security scope for publication, with independent verification limitations retained in the provenance manifest.
- [x] Owner explicitly authorized v1.0.0 as the first stable public release, with the documented scope and release notes.

The owner authorized v1.0.0 publication. Create the tag only from the exact green release commit. The absence of raw live logs and independent review of all external package contents limits verification; do not claim universal compatibility, security certification or unattended production deployment.
