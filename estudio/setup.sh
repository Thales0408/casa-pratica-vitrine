#!/usr/bin/env bash
# Instala a narração gratuita (Piper TTS + voz pt_BR faber medium, dataset CC0). Idempotente.
set -euo pipefail
[ -x /tmp/estudio-tts/bin/piper ] || { python3 -m venv /tmp/estudio-tts && /tmp/estudio-tts/bin/pip install -q piper-tts; }
mkdir -p /tmp/estudio-voz
B=https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium
for f in pt_BR-faber-medium.onnx pt_BR-faber-medium.onnx.json; do
  [ -s /tmp/estudio-voz/$f ] || curl -sSfL -o /tmp/estudio-voz/$f $B/$f
done
echo "narração pronta"
