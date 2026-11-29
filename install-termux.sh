#!/data/data/com.termux/files/usr/bin/bash
# Pasang kebutuhan mesin gaya di Termux. Jalankan sekali: bash install-termux.sh
set -e
cd "$(dirname "$0")"
echo "[1/4] Paket inti (python, ffmpeg, git, numpy, pillow)..."
pkg update -y
pkg install -y python ffmpeg git curl python-numpy python-pillow
echo "[2/4] Opsional untuk gaya Depth (onnxruntime)..."
if ! python3 -c "import onnxruntime" 2>/dev/null; then
  pkg install -y tur-repo 2>/dev/null && pkg install -y python-onnxruntime 2>/dev/null \
    || echo "  onnxruntime tidak tersedia di Termux (normal). Gaya Clean, Kinetic, Editorial tetap jalan; render Depth di komputer."
fi
echo "[3/4] Model matte Depth..."
if [ ! -f aset/rvm_mobilenetv3_fp32.onnx ]; then
  curl -L -o aset/rvm_mobilenetv3_fp32.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx || echo "  gagal unduh model (hanya perlu untuk Depth)"
fi
mkdir -p bahan hasil tmp
echo "[4/4] Uji mandiri..."
python3 uji-mandiri.py
