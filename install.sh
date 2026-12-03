#!/usr/bin/env bash
# Unprivileged Elkashyel setup entry point. Plan by default.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec python3 "$root/bin/elkashyel-setup" "$@"
