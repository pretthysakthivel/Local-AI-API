#!/usr/bin/env bash
set -euo pipefail
if [[ "$(id -u)" == 0 ]]; then
  echo "Run as your normal Linux user; the script uses sudo for installation." >&2
  exit 1
fi
project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ! -x "$project_dir/venv/bin/uvicorn" ]]; then
  echo "Create venv and install requirements first." >&2
  exit 1
fi
if [[ "$project_dir" == *[!a-zA-Z0-9_./-]* ]]; then
  echo "Use a project path containing only letters, numbers, /, _, . and -." >&2
  exit 1
fi
unit="$(mktemp)"
trap 'rm -f "$unit"' EXIT
sed -e "s|^User=.*|User=$(id -un)|" \
    -e "s|^WorkingDirectory=.*|WorkingDirectory=$project_dir|" \
    -e "s|^ExecStart=.*|ExecStart=$project_dir/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000|" \
    "$project_dir/local-ai-api.service" > "$unit"
sudo install -m 644 "$unit" /etc/systemd/system/local-ai-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api
systemctl status local-ai-api --no-pager
