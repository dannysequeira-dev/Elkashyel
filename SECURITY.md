# Security Policy

## Supported versions

Elkashyel v1.0.0 is the first stable release. Security fixes are considered for the current release and `main` on a best-effort basis. Do not rely on the project for production or unattended deployment.

## Reporting a vulnerability

Prefer GitHub's private vulnerability reporting feature in the [Security tab](https://github.com/dannysequeira-dev/Elkashyel/security) if enabled. Otherwise contact the repository owner privately using a contact method on their [GitHub profile](https://github.com/dannysequeira-dev), if available. Do not open a public issue containing exploit details, credentials or personal data. If no private route is available, request one without revealing vulnerability details.

Include the affected commit, component, Omarchy version, reproduction in an isolated environment, impact and any proposed mitigation. Redact secrets, backup contents and identifying data. Avoid testing against other people's machines or accounts.

There is no guaranteed response SLA. Please coordinate disclosure with the maintainer and allow reasonable time for remediation.

## Security boundaries

The installer is intended to run as an unprivileged user. Existing Omarchy authentication, session lock, boot and update mechanisms should remain intact. Backups and rollback reduce risk but are not a substitute for system backups. Do not upload `~/.local/state/elkashyel/`, which may contain original configuration contents.


The v15 [release audit](docs/release-readiness.md) documents reviewed controls, owner acceptance and compatibility boundaries. The offline inventory gate does not scan all dependencies or certify vulnerability freedom. Container package installation is explicit and interactive; daemon permissions and the experimental privileged lockscreen helper are outside default setup. Restore the managed native theme preference before mutating its source assets.
