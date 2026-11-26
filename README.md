# CPU Meter

Lightweight Windows system tray CPU utilization meter.

## Features
- Dial/arc icon with color coding (green <70%, yellow <90%, red ≥90%)
- Tooltip: overall %, temperature (if available via sensors), frequency, optional per-core
- Right-click menu: refresh rate toggle (1s/2s), per-core tooltip toggle, quit
- Low resource (~1-2s refresh)
- Single-file Python + pystray + Pillow + psutil

## Super Easy Install
1. Download `CPU-Meter-Installer.zip` (or clone and use the files here)
2. Extract
3. Run `install.bat` (as normal user)
   - Auto-detects or silently installs Python 3.12 if missing (adds to PATH)
   - Installs dependencies
   - Creates Startup shortcut (pythonw, no console)

Will start on next login. Run immediately with the command shown at the end of install.

## Manual
```
pip install psutil pystray pillow
pythonw cpu_meter.py
```

Matches style of windows-ram-meter.
