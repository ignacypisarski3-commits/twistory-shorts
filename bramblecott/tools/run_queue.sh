#!/bin/bash
# Build several Shorts one after another; stop if fal.ai refuses (out of credit). Usage: bash tools/run_queue.sh slug1 slug2 ...
cd "$(dirname "$0")/.."
for s in "$@"; do
  echo "=== $s $(date +%H:%M:%S)" >> build/run_queue.log
  python3 tools/make.py "$s" > "build/make_$s.log" 2>&1; rc=$?
  echo "$s exit $rc" >> build/run_queue.log
  if [ $rc -ne 0 ] && grep -qiE "REFUSED|HTTP Error 40[23]|exhausted|balance|locked" "build/make_$s.log"; then
    echo "STOP: fal.ai refused (credit?) at $s" >> build/run_queue.log; exit 2
  fi
done
echo "QUEUE DONE" >> build/run_queue.log
