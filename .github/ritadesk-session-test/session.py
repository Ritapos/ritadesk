"""An attended GUI session between two disposable devices in this workflow run."""
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from PIL import Image
import numpy as np

state = Path(os.environ["RUNNER_TEMP"]) / "session-state"
state.mkdir(exist_ok=True)
role = os.environ["ROLE"]
other = "controller" if role == "target" else "target"
guest = ["docker", "exec", "-u", "rd", "-e", "HOME=/home/rd", "-e", "DISPLAY=:0",
         "-e", "USER=rd", "-e", "XDG_RUNTIME_DIR=/tmp/rd-runtime", "rd-qa"]

def inside(*args):
    return subprocess.check_output(guest + list(args), stderr=subprocess.DEVNULL, timeout=15)

def wait_for(fn, seconds=100):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            value = fn()
            if value:
                return value
        except (subprocess.SubprocessError, FileNotFoundError, ValueError):
            pass
        time.sleep(2)
    raise RuntimeError(f"{fn.__name__}: timed out on {role}")

def own_device():
    match = re.search(rb"(?m)^\s*(\d{6,16})\s*$", inside("ritadesk", "--get-id"))
    if match:
        return match[1].decode()

def metadata():
    device = {"device": wait_for(own_device)}
    if role == "target":
        device.update(json.loads(wait_for(lambda: inside("cat", "/tmp/ritadesk-test/challenge"))))
    (state / "own.json").write_text(json.dumps(device))
    return device

def visible_window(title):
    result = inside("xdotool", "search", "--onlyvisible", "--name", title).splitlines()
    if len(result) == 1:
        return result[0].decode()

def accept_expected_device(expected):
    title = r"^" + " *".join(expected) + " - RitaDesk$"
    window = wait_for(lambda: visible_window(title), 130)
    assert inside("xdotool", "getwindowname", window).decode().strip().replace(" ", "") == expected+"-RitaDesk"
    # Check the standard blue Accept button inside this exact device's approval window.
    shot = np.array(Image.open(io.BytesIO(inside("import", "-window", window, "png:-"))).convert("RGB"))
    height, width, _ = shot.shape
    mask = (shot[:,:,0] < 45) & (shot[:,:,1] > 65) & (shot[:,:,1] < 165) & (shot[:,:,2] > 205)
    ys, xs = np.where(mask[int(height*.75):, :width//2])
    if len(xs) < 500:
        raise RuntimeError("Expected approval button is missing")
    x, y = int(np.median(xs)), int(np.median(ys) + int(height*.75))
    inside("xdotool", "mousemove", "--window", window, str(x), str(y), "click", "1")
    canvas = wait_for(lambda: visible_window("^RitaDesk QA desktop$"))
    inside("xdotool", "windowactivate", canvas)

def find_remote_swatch(color):
    data = np.array(Image.open(io.BytesIO(inside("import", "-window", "root", "png:-"))).convert("RGB"), dtype=np.int16)
    rgb = np.array(list(bytes.fromhex(color)))
    mask = np.max(np.abs(data-rgb), axis=2) <= 8
    # Identify a rectangle interior, independent of DPI, position or scale of the viewer.
    sampled = mask[::8,::8]
    for y in range(3, sampled.shape[0]-3):
        for x in range(6, sampled.shape[1]-6):
            if sampled[y-3:y+3,x-6:x+6].all():
                return x*8, y*8, Image.fromarray(data.astype(np.uint8))
    return None

def run_test():
    peer = json.loads((state/"peer.json").read_text())
    mine = json.loads((state/"own.json").read_text())
    assert re.fullmatch(r"\d{6,16}", peer["device"]) and peer["device"] != mine["device"]
    if role == "target":
        accept_expected_device(peer["device"])
        got = wait_for(lambda: inside("cat", "/tmp/ritadesk-test/receipt"), 130)
        assert got.decode() == mine["nonce"]
        print("Verified explicit approval and mouse input on the target")
    else:
        subprocess.Popen(guest+["ritadesk", "--connect", peer["device"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        x,y,_ = wait_for(lambda: find_remote_swatch(peer["first"]), 155)
        inside("xdotool", "mousemove", str(x), str(y), "click", "1")
        xx,yy,image = wait_for(lambda: find_remote_swatch(peer["second"]), 45)
        assert abs(x-xx)<80 and abs(y-yy)<80
        # Export only the remote test canvas; omit window titles and device IDs.
        image.crop((max(0,x-20), max(0,y-16), min(image.width,x+240), min(image.height,y+68))).save(state/"verified.png")
        print("Verified the remote desktop before and after input across the relay")

if sys.argv[1] == "metadata":
    metadata()
else:
    run_test()
