#!/usr/bin/env python3
import sys
import json
import subprocess
from pathlib import Path

APU_CARD = "card1"

def get_gpu():
    try:
        # NVIDIA
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        util, used, total = [x.strip() for x in out.split(",")]
        util = f"{int(util):03d}"
        used_i = int(used)
        total_i = int(total)
        used_gb = round(int(used_i) / 1024, 1)
        total_gb = round(int(total_i) / 1024, 1)
        pct = (used_i / total_i * 100) if total_i else 0
        color = "#FF00FF" if pct > 90 else "#FFFFFF"
        return f"{util}% {used_gb}G", color
        #return f"GPU {util}% | {used_gb}/{total_gb}G"
    except Exception:
        return None

def get_apu():
    base = Path(f"/sys/class/drm/{APU_CARD}/device")
    try:
        util = int((base / "gpu_busy_percent").read_text().strip())
        used = int((base / "mem_info_vram_used").read_text().strip())
        total = int((base / "mem_info_vram_total").read_text().strip())
        util_str = f"{util:03d}"
        used_mb = used // (1024 * 1024)
        total_mb = total // (1024 * 1024)
        pct = (used / total * 100) if total else 0
        color = "#FF00FF" if pct > 90 else "#FFFFFF"
        return f"{util_str}% {used_mb}M", color
        #return f"APU {util_str}% | {used_mb}/{total_mb}M"
    except Exception:
        return None, None

def print_line(msg):
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()

if __name__ == "__main__":
    # First line is the version header
    print_line(sys.stdin.readline().strip())
    # Second line is the opening [
    print_line(sys.stdin.readline().strip())

    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue

        # Handle the comma that i3status sometimes prefixes
        prefix = ""
        if line.startswith(","):
            line, prefix = line[1:], ","

        try:
            j = json.loads(line)
        except json.JSONDecodeError:
            print_line(prefix + line)
            continue

        for getter in (get_gpu, get_apu):
            text, color = getter()
            if text:
                j.append({
                    "full_text": text,
                    "name": "gpu",
                    "color": color or "#FFFFFF"
                })
        #gpu = get_gpu()
        #if gpu:
        #    j.append({
        #        "full_text": gpu,
        #        "name": "gpu",
        #        "color": "#FFFFFF"   # change if you want a different color
        #    })

        print_line(prefix + json.dumps(j))
