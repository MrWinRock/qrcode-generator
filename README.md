# QR Code Generator GUI

## Run
```bash
pip install -r requirements.txt
python qr_gui.py
```

## Build standalone

### Windows
```bat
build_windows.bat
```
Output: `dist/QRCodeGenerator.exe`

### macOS / Linux
```bash
chmod +x build_unix.sh
./build_unix.sh
```
Output: `dist/QRCodeGenerator` (on macOS it is a console-less app due to --windowed).

Notes:
- On macOS you may need: `xcode-select --install` and allow app from unidentified developer.
- If packaging fails due to Tk or PIL hooks, ensure `pyinstaller` is recent.
