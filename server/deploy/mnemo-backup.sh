#!/bin/sh
# Ежедневная копия данных пользователей (прогресс, доступ). Лежит в /usr/local/sbin, запускает
# /etc/cron.d/mnemo-backup. Хранит 30 последних архивов. Восстановить:
#   systemctl stop mnemo-api && tar -xzf АРХИВ -C /mnt/different-project && systemctl start mnemo-api
set -eu
umask 077
SRC=/mnt/different-project
OUT=/var/backups/mnemo-data
mkdir -p "$OUT"
FILE="$OUT/mnemo-data-$(date +%Y-%m-%d_%H%M).tar.gz"
tar -czf "$FILE.part" -C "$SRC" mnemo-data
tar -tzf "$FILE.part" >/dev/null
mv "$FILE.part" "$FILE"
ls -1t "$OUT"/mnemo-data-*.tar.gz | tail -n +31 | xargs -r rm -f --
