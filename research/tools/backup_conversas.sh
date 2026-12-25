#!/bin/bash
# Copies the Claude Code transcripts and memory of this project to a second place
# (protects them if the client deletes its own folder). Usage: backup_conversas.sh [DEST]
# With a USB drive: backup_conversas.sh /run/media/$USER/<drive>/yijing  (then encrypt: see --usb)
set -e
SRC=/home/machina/.claude/projects/-src-compartilhado-iching
DEST=${1:-/home/machina/backup-conversas}
mkdir -p "$DEST"
rsync -a "$SRC/" "$DEST/claude-project/"
python3 -I /src/compartilhado/iching/research/tools/talk_extract.py "$DEST/texto" >/dev/null
# the jardim (letters at the mesa, poems, the agents' notes) is not in git: keep a copy inside texto/,
# which the weekly USB backup (/src/compartilhado/backup.sh) packs
rsync -a /src/compartilhado/jardim/ "$DEST/texto/jardim/"
echo "ok: $(du -sh "$DEST" | cut -f1) in $DEST"
