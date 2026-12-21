#!/bin/bash
# One-time setup for a fresh cloud session: Python packages + voice and speech-check models (~850 MB; ~5 GB with WITH_ORPHEUS=1).
set -e
cd "$(dirname "$0")"
pip install -q kokoro-onnx soundfile scipy sherpa-onnx pillow numpy 2>&1 | grep -v -i warn || true
mkdir -p models
[ -f models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ] || curl -sL -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
if [ ! -d models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 ]; then
  curl -sL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar xj -C models
fi
# Optional Orpheus voice (only with WITH_ORPHEUS=1): llama.cpp's llama-server + Orpheus 3B Q8_0 (~4 GB) + SNAC decoder
if [ "${WITH_ORPHEUS:-0}" = 1 ]; then
pip install -q snac 2>&1 | grep -v -i warn || true
if [ ! -x /home/user/ext/llama.cpp/build/bin/llama-server ]; then
  mkdir -p /home/user/ext && git clone -q --depth 1 https://github.com/ggml-org/llama.cpp /home/user/ext/llama.cpp
  (cd /home/user/ext/llama.cpp && cmake -B build -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release > /dev/null && cmake --build build -j4 --target llama-server > /dev/null)
fi
if [ ! -f /home/user/models_orpheus/Orpheus-3b-FT-Q8_0.gguf ]; then
  mkdir -p /home/user/models_orpheus
  HF_HUB_DISABLE_XET=1 curl -sL -o /home/user/models_orpheus/Orpheus-3b-FT-Q8_0.gguf https://huggingface.co/lex-au/Orpheus-3b-FT-Q8_0.gguf/resolve/main/Orpheus-3b-FT-Q8_0.gguf
fi
fi
fc-list | grep -qi "Inter" || echo "WARNING: Inter font missing (captions fall back to another font)"
echo "setup ok"
