#!/bin/bash
# Render kit Shorts one after another, each once its voice is ready (voice_queue.log). Usage: bash tools/render_queue.sh slug...
cd "$(dirname "$0")/.."
for s in "$@"; do
  for n in $(seq 1 240); do grep -q "^$s voice exit 0" build/voice_queue.log 2>/dev/null && break; [ -f "build/$s/asr.json" ] && grep -q "$s" build/voice_queue.log && break; sleep 15; done
  echo "=== $s $(date +%H:%M)" >> build/render_queue.log
  SKIP_VOICE=1 python3 tools/kit_make.py "$s" > "build/kit_$s.log" 2>&1; echo "$s exit $? $(grep -h 'OK:' build/kit_$s.log | tail -1 | cut -c1-90)" >> build/render_queue.log
done
echo "RENDER DONE" >> build/render_queue.log
