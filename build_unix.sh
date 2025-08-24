#!/usr/bin/env bash
set -euo pipefail
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

python3 -m PyInstaller --noconfirm --onefile --windowed --name QRCodeGenerator qr_gui.py
echo "Built dist/QRCodeGenerator"
