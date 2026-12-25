#!/bin/bash
# Cloud only, about one minute: the free AI voice (Kokoro, Apache 2.0) with word timing switched on, and the caption font.
# Not for a Mac: nothing gets installed there without asking.
[ "$(uname)" = Darwin ] && { echo "Cloud only. On the Mac use a recording, or run FAST 3D in the Claude project."; exit 1; }
set -e; D=${TTS_DIR:-/tmp/tts}; mkdir -p $D; H="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p ~/.fonts && cp -n "$H/4_captions/Inter-Black.otf" ~/.fonts/ 2>/dev/null; fc-cache -f ~/.fonts >/dev/null 2>&1 &
[ -s $D/kokoro-v1.0-timed.onnx ] && python3 -c "import kokoro_onnx,numpy,PIL" 2>/dev/null && { wait; echo ready; exit 0; }
U=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
pip install -q --break-system-packages "kokoro-onnx==0.6.1" onnx numpy pillow 2>&1 | grep -i error & 
[ -s $D/kokoro-v1.0.onnx ] || curl -sSL -o $D/kokoro-v1.0.onnx $U/kokoro-v1.0.onnx &
[ -s $D/voices-v1.0.bin ] || curl -sSL -o $D/voices-v1.0.bin $U/voices-v1.0.bin &
wait
python3 - "$D" <<'P'
import onnx
from onnx import helper,TensorProto
import sys;D=sys.argv[1];m=onnx.load(D+'/kokoro-v1.0.onnx');t='/encoder/Cast_output_0'      # how long each sound lasts, already inside the model
m.graph.node.append(helper.make_node('Identity',[t],['duration'],name='duration_out'));m.graph.output.append(helper.make_tensor_value_info('duration',TensorProto.INT64,None));onnx.save(m,D+'/kokoro-v1.0-timed.onnx')
P
echo ready
