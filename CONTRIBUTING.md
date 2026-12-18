# Contributing to Elkashyel

Thank you for helping build a reproducible engineering environment on Omarchy. Read the [Code of Conduct](CODE_OF_CONDUCT.md) before participating.

## Getting started

Elkashyel v1.0.0 is the first stable release. Use a disposable Omarchy VM or an isolated test home, not your only working desktop. Python 3 and Git are required for installer development. Do not run the installer or its tests as root.

1. Discuss significant changes in an issue before implementing them.
2. Fork the repository, branch from `main`, and keep changes focused.
3. Run the automated tests and review the diff:

   ```bash
   python3 scripts/release-audit.py
   python3 -m unittest discover -s tests -v
   python3 bin/elkashyel install --profile full --dry-run
   git diff --check
   ```

4. Open a pull request explaining motivation, affected modules, compatibility, validation and recovery behavior.

## Engineering requirements

- Keep staging distinct from activation. Mutations require explicit opt-in.
- Preserve original bytes, permissions and user settings. Reject conflicts instead of overwriting unknown files.
- Add tests for installation, idempotence, rollback, recovery and conflict paths as applicable.
- Do not weaken authentication, session locking, privilege boundaries or upstream update mechanisms.
- Do not add unreviewed system-level changes or VM-specific repairs to the default install.
- Record upstream versions, source links, copyright and licenses for imported code or assets. Update the provenance manifest with reviewed resource changes; the offline integrity gate rejects unlisted files and hash drift. Do not contribute material you lack permission to redistribute.
- Never commit credentials, private configuration captures, transaction records, notification history, machine identifiers or personal paths.
- Use English for code, documentation and pull requests. Prefer descriptive commit messages such as `feat:`, `fix:`, `docs:` or `test:`.

## Validation

Unit tests use isolated temporary home directories. Passing them does not establish desktop compatibility. For changes affecting Hyprland, Quickshell or editor behavior, document manual checks, the Omarchy and dependency versions, and the rollback procedure. Do not claim tests that were not run.

## Licensing

By contributing original work, you agree to license it under the project's [MIT license](LICENSE). Third-party material remains subject to its applicable licenses and notices; disclose provenance in the pull request. See [upstream notices](docs/UPSTREAM-NOTICE.txt).
