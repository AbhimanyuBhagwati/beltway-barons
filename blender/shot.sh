#!/bin/zsh
# shot.sh SCRIPT VIEW WIDTH SAMPLES OUT : one render, log kept in renders/logs
cd "${0:A:h}/.."; mkdir -p renders/logs; L=renders/logs/${5:t:r}.log
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/$1 -- "$5" $3 $4 $2 > "$L" 2>&1; grep -E "Error|Traceback|line [0-9]|SAVED" "$L" | head
