#!/bin/bash
# One-time setup for a fresh cloud session: Python packages + voice and speech-check models (~850 MB).
set -e
cd "$(dirname "$0")"
pip install -q kokoro-onnx soundfile scipy sherpa-onnx pillow numpy 2>&1 | grep -v -i warn || true
mkdir -p models
[ -f models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ] || curl -sL -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
if [ ! -d models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 ]; then
  curl -sL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar xj -C models
fi
fc-list | grep -qi "Inter" || echo "WARNING: Inter font missing (captions fall back to another font)"
echo "setup ok"
