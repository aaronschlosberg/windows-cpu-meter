#!/usr/bin/env python3
"""
CPU Meter - System Tray Utility
Shows overall CPU utilization % in the system tray with a dial-like icon.
Tooltip: overall %, optional per-core, temperature if available.
Right-click: refresh rate toggle, quit.

Requires: pip install psutil pystray pillow
"""

import psutil
import pystray
from PIL import Image, ImageDraw
import threading
import time

# Defaults
REFRESH_INTERVAL = 2.0
THRESHOLDS = (70, 90)  # green <70, yellow <90, red otherwise
SHOW_PER_CORE = False  # optional; can be toggled via menu if desired

def create_image(usage):
    image = Image.new('RGB', (64, 64), color=(30, 30, 30))
    draw = ImageDraw.Draw(image)
    
    draw.ellipse((4, 4, 60, 60), outline=(100, 100, 100), width=2)
    
    color = (0, 255, 0) if usage < THRESHOLDS[0] else (255, 165, 0) if usage < THRESHOLDS[1] else (255, 0, 0)
    angle = int(360 * max(0, min(100, usage)) / 100)
    draw.arc((8, 8, 56, 56), start=-90, end=-90 + angle, fill=color, width=6)
    
    text = f"{int(usage)}%"
    # rough centering for 64px icon
    draw.text((18 if usage < 10 else 14 if usage < 100 else 10, 24), text, fill=(255, 255, 255))
    
    return image

def get_cpu_info():
    # Non-blocking percent (requires prior call or first returns 0)
    overall = psutil.cpu_percent(interval=None)
    per_core = psutil.cpu_percent(interval=None, percpu=True) if SHOW_PER_CORE else None
    
    temp = None
    try:
        temps = psutil.sensors_temperatures()
        # Common keys: 'coretemp', 'k10temp', 'cpu_thermal', etc. Take first available package/core.
        for name, entries in temps.items():
            if entries:
                # Prefer package or first current
                for entry in entries:
                    if entry.current is not None:
                        temp = entry.current
                        break
                if temp is not None:
                    break
    except (AttributeError, Exception):
        pass  # sensors_temperatures not supported on this platform/Windows often
    
    freq = None
    try:
        f = psutil.cpu_freq()
        if f and f.current:
            freq = f.current
    except Exception:
        pass
    
    return {
        'overall': overall,
        'per_core': per_core,
        'temp': temp,
        'freq': freq
    }

def update_icon(icon):
    global REFRESH_INTERVAL
    # Prime the percent counters
    psutil.cpu_percent(interval=None)
    if SHOW_PER_CORE:
        psutil.cpu_percent(interval=None, percpu=True)
    
    while True:
        info = get_cpu_info()
        usage = info['overall']
        icon.icon = create_image(usage)
        
        parts = [f"CPU: {usage:.1f}%"]
        if info['temp'] is not None:
            parts.append(f"{info['temp']:.0f}°C")
        if info['freq'] is not None:
            parts.append(f"{info['freq']:.0f} MHz")
        if info['per_core']:
            core_str = " | ".join(f"{c:.0f}" for c in info['per_core'][:8])  # limit to first 8
            if len(info['per_core']) > 8:
                core_str += "..."
            parts.append(f"Cores: {core_str}")
        
        icon.title = " | ".join(parts)
        time.sleep(REFRESH_INTERVAL)

def on_quit(icon, item):
    icon.stop()

def on_toggle_refresh(icon, item):
    global REFRESH_INTERVAL
    REFRESH_INTERVAL = 1.0 if REFRESH_INTERVAL > 1.0 else 2.0
    item.text = f"Refresh: {REFRESH_INTERVAL:.1f}s"

def on_toggle_per_core(icon, item):
    global SHOW_PER_CORE
    SHOW_PER_CORE = not SHOW_PER_CORE
    item.text = f"Per-core: {'On' if SHOW_PER_CORE else 'Off'}"

def make_menu():
    return pystray.Menu(
        pystray.MenuItem(f"Refresh: {REFRESH_INTERVAL:.1f}s", on_toggle_refresh),
        pystray.MenuItem(f"Per-core: {'On' if SHOW_PER_CORE else 'Off'}", on_toggle_per_core),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", on_quit)
    )

def setup(icon):
    icon.visible = True
    icon.menu = make_menu()
    threading.Thread(target=update_icon, args=(icon,), daemon=True).start()

if __name__ == "__main__":
    icon = pystray.Icon("CPU Meter", create_image(0), "CPU Meter", make_menu())
    icon.run(setup)
