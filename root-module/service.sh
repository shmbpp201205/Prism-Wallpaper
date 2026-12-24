#!/system/bin/sh
MODDIR=${0%/*}
attempt=0
while [ "$(getprop sys.boot_completed)" != "1" ] && [ "$attempt" -lt 45 ]; do
  sleep 2
  attempt=$((attempt+1))
done
{
  echo "Shiroko wallpaper system-mode diagnostics"
  date
  pm path com.shiroko.wallpaper
  dumpsys package com.shiroko.wallpaper | grep -A 3 -B 2 AMBIENT_WALLPAPER
} > "$MODDIR/permission-status.txt" 2>&1
