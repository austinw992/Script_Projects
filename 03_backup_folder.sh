#!/bin/bash
#
# 03_backup_folder.sh
# FUNDAMENTALS COVERED: positional arguments ($1, $#), input validation, file/dir tests, tar, exit codes
#
# Usage: ./03_backup_folder.sh <source_folder> [destination_folder]

# ---------- ARGUMENT HANDLING ----------
if [ "$#" -lt 1 ]; then
    echo "Usage: $0 <source_folder> [destination_folder]"
    exit 1
fi

SOURCE="$1"
DEST="${2:-$HOME/backups}"      # default value syntax: use $2 if provided, else fallback

# ---------- VALIDATION ----------
if [ ! -d "$SOURCE" ]; then
    echo "Error: '$SOURCE' is not a valid directory."
    exit 1
fi

mkdir -p "$DEST"

# ---------- BACKUP ----------
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
FILENAME="backup_$(basename "$SOURCE")_$TIMESTAMP.tar.gz"
FULLPATH="$DEST/$FILENAME"

echo "Backing up '$SOURCE' to '$FULLPATH'..."

if tar -czf "$FULLPATH" -C "$(dirname "$SOURCE")" "$(basename "$SOURCE")"; then
    SIZE=$(du -h "$FULLPATH" | cut -f1)
    echo "✅ Backup complete: $FULLPATH ($SIZE)"
    exit 0
else
    echo "❌ Backup failed."
    exit 1
fi
