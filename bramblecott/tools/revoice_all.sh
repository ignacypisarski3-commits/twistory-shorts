#!/bin/bash
# Re-voice Shorts with Orpheus, then re-render each (image Shorts: build+qa; kit Shorts: kit_make SKIP_VOICE=1).
# Usage: bash tools/revoice_all.sh voice|render slug...
cd "$(dirname "$0")/.."
mode=$1; shift
export TTS_ENGINE=orpheus
for s in "$@"; do
  i=$(python3 -c "import sys; sys.path.insert(0,'tools'); from scripts import index_of; print(index_of('$s'))")
  if [ "$mode" = voice ]; then
    { python3 tools/tts.py "$s" && python3 tools/asr.py "$i" && python3 tools/align.py "$i"; } > "build/orvoice_$s.log" 2>&1
    echo "$s voice exit $? $(date +%H:%M) $(grep -h 'recognised' build/orvoice_$s.log | cut -c1-60)" >> build/orvoice_queue.log
  else
    for n in $(seq 1 600); do grep -q "^$s voice exit" build/orvoice_queue.log 2>/dev/null && break; sleep 20; done
    grep -q "^$s voice exit 0" build/orvoice_queue.log || { echo "$s SKIPPED (voice failed)" >> build/orrender_queue.log; continue; }
    if grep -q '"engine": *"kit"' "videos/$s.json"; then
      SKIP_VOICE=1 python3 tools/kit_make.py "$s" > "build/orrender_$s.log" 2>&1
    else
      { python3 tools/build.py "$i" && python3 tools/qa.py "$i"; } > "build/orrender_$s.log" 2>&1
    fi
    echo "$s render exit $? $(date +%H:%M) $(grep -h 'OK' build/orrender_$s.log | tail -1 | cut -c1-80)" >> build/orrender_queue.log
  fi
done
echo "$mode DONE $(date +%H:%M)" >> build/or${mode}_queue.log
