"""Observe only this test's own application process. Keep profiling out of timing runs."""
import json
from pathlib import Path
import subprocess
import time
import psutil


def profile(binary, windows, user):
    start = time.monotonic()
    proc = subprocess.Popen([str(binary)], cwd=binary.parent)
    phases = {"process": round(time.monotonic()-start,3)}
    try:
        process = psutil.Process(proc.pid)
        while time.monotonic()-start < 30:
            assert proc.poll() is None
            if windows(proc.pid):
                phases.setdefault("window",round(time.monotonic()-start,3))
            try:
                maps = process.memory_maps(grouped=False)
            except (psutil.AccessDenied, OSError):
                time.sleep(.05)
                continue
            for image in maps:
                name = Path(image.path).name.lower()
                if name.startswith(("torch_cpu.", "gsplat_cuda.", "_tkinter.")):
                    phases.setdefault(name.split(".")[0],round(time.monotonic()-start,3))
            if {"window","torch_cpu","gsplat_cuda","_tkinter"} <= phases.keys():
                break
            time.sleep(.04)
        print("MODULE_MAPPED", binary.parent.name, json.dumps(phases),flush=True)
        assert {"window","torch_cpu","gsplat_cuda","_tkinter"} <= phases.keys(), phases
        time.sleep(3)
        cpu = process.cpu_percent(interval=3)
        print("IDLE",binary.parent.name,"percent of one core",cpu,
              "RSS bytes",process.memory_info().rss,flush=True)
    finally:
        for hw,_,_ in windows(proc.pid):
            user.PostMessageW(hw,16,0,0)
        try:
            proc.wait(15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        assert proc.returncode == 0
