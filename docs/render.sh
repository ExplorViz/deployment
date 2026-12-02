#!/usr/bin/env bash
# Renders the Mermaid diagram in data-flow.md to data-flow.svg and data-flow.pdf.
#
# The layout of the diagram depends on the Mermaid version, so the version of
# the Mermaid CLI is pinned here. Commit the rendered files together with
# changes to the diagram, so that everyone sees the same result.
#
# Requirements: Node.js (npx) and a Chrome or Chromium browser.
# If no browser is found, either install the one the Mermaid CLI expects:
#   npx puppeteer browsers install chrome-headless-shell
# or point to an installed browser:
#   PUPPETEER_EXECUTABLE_PATH="/path/to/chrome" ./render.sh
set -euo pipefail

MERMAID_CLI_VERSION="12.2.0"

cd "$(dirname "$0")"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

# Extract the Mermaid block from the Markdown file.
awk '/^```mermaid/{f=1;next} /^```/{f=0} f' data-flow.md > "$tmp_dir/data-flow.mmd"

for format in svg pdf; do
  npx --yes "@mermaid-js/mermaid-cli@${MERMAID_CLI_VERSION}" \
    --input "$tmp_dir/data-flow.mmd" \
    --output "data-flow.${format}"
done
