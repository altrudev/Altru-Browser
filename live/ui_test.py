"""Click through the interface in the emulator; pictures go to /out/ui. usage: ui_test.py ISO [WIDTHxHEIGHT]"""
import json, os, socket, subprocess, sys, time
iso = sys.argv[1]; W, H = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1366x768").split("x")); os.makedirs("/out/ui", exist_ok=True)
p = subprocess.Popen(["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "2", "-m", "2048", "-vga", "none", "-device", f"VGA,xres={W},yres={H}", "-display", "none",
    "-qmp", "unix:/tmp/q,server,nowait", "-device", "qemu-xhci", "-device", "usb-tablet", "-drive", f"if=none,id=u,format=raw,readonly=on,file={iso}",
    "-device", "usb-storage,drive=u,bootindex=1", "-nic", "user,model=e1000", "-audiodev", "none,id=a", "-device", "intel-hda", "-device", "hda-duplex,audiodev=a"])
for _ in range(50):
    try: s = socket.socket(socket.AF_UNIX); s.connect("/tmp/q"); break
    except OSError: time.sleep(.2)
f = s.makefile("rw")
def q(n, **a):
    f.write(json.dumps({"execute": n, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); q("qmp_capabilities")
n = 0
def shot(name):
    global n; n += 1; q("screendump", filename=f"/out/ui/{W}-{n:02}-{name}.png", format="png"); print(name, flush=True)
def keys(*k, wait=.15): q("send-key", keys=[{"type": "qcode", "data": x} for x in k]); time.sleep(wait)
def click(x, y, wait=2):
    q("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": int(v * 32767)}} for a, v in (("x", x / W), ("y", y / H))]); time.sleep(.3)
    for d in (True, False): q("input-send-event", events=[{"type": "btn", "data": {"down": d, "button": "left"}}]); time.sleep(.1)
    time.sleep(wait)
time.sleep(4); keys("ret"); time.sleep(40); shot("home")
click(W / 2 - 200, H / 2 - 88, 20); shot("web"); keys("f11", wait=4); shot("web-full"); keys("f11", wait=3); shot("web-back")
keys("meta_l", wait=2); shot("windows-key")
click(W / 2, H / 2 - 88, 5); shot("write")
keys("meta_l", "s", wait=4); shot("split"); keys("meta_l", "s", wait=2)
keys("meta_l", "q", wait=3); shot("closed-one"); keys("meta_l", "q", wait=4); shot("closed-all")
click(W - 215, 21, 3); shot("settings"); click(W / 2 + 120, H / 2 + 5, 2); keys("esc", wait=2); click(W / 2 + 200, H / 2 - 88, 5); shot("very-big-files")
click(W - 40, 21); shot("power-card")
for _ in range(3): keys("shift", "tab")
keys("esc")
p.kill()
