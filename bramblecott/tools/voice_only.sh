#!/bin/bash
# Voice + speech check + caption sync for several kit Shorts (so the renders can skip it). Usage: bash tools/voice_only.sh slug...
cd "$(dirname "$0")/.."
for s in "$@"; do
  i=$(python3 -c "import sys; sys.path.insert(0,'tools'); from scripts import index_of; print(index_of('$s'))")
  { python3 tools/tts.py "$s" && python3 tools/asr.py "$i" && python3 tools/align.py "$i"; } > "build/voice_$s.log" 2>&1
  echo "$s voice exit $? $(grep -h 'recognised' build/voice_$s.log | cut -c1-60)" >> build/voice_queue.log
done
echo "VOICE DONE" >> build/voice_queue.log
