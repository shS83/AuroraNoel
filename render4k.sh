#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec systemd-inhibit --what=sleep --mode=block --why="Aurora Noel 4K60" python render4k.py "$@"
