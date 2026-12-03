#!/usr/bin/env bash
# Remove K-OS branding and restore stock Omarchy defaults.

set -euo pipefail

REPO_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

if [[ -x /usr/local/bin/k-os-brand ]]; then
  /usr/local/bin/k-os-brand uninstall
else
  "$REPO_DIR/bin/k-os-brand" uninstall
fi
