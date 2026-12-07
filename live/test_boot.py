"""Boots the image as a USB stick, clicks around, saves screenshots to /out/shots."""
import json, os, shutil, socket, subprocess, sys, time
mode, iso = sys.argv[1:3]
os.makedirs("/out/shots", exist_ok=True)
cmd = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "2", "-m", "4096" if mode == "memory" else "3072", "-vga", "std",
       "-display", "none", "-qmp", "unix:/tmp/q,server,nowait", "-device", "qemu-xhci",
       "-drive", f"if=none,id=u,format=raw,readonly=on,file={iso}", "-device", "usb-storage,id=stick,drive=u,bootindex=1",
       "-device", "usb-tablet", "-nic", "user,model=e1000", "-audiodev", "none,id=a",
       "-device", "intel-hda", "-device", "hda-duplex,audiodev=a"]
if mode == "uefi":
    shutil.copy("/usr/share/OVMF/OVMF_VARS_4M.ms.fd", "/tmp/vars.fd")
    cmd += ["-machine", "q35,smm=on", "-global", "driver=cfi.pflash01,property=secure,value=on",
            "-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.ms.fd",
            "-drive", "if=pflash,format=raw,file=/tmp/vars.fd"]
p = subprocess.Popen(cmd)
for _ in range(50):
    try:
        s = socket.socket(socket.AF_UNIX); s.connect("/tmp/q"); break
    except OSError: time.sleep(.2)
f = s.makefile("rw")
def q(name, **a):
    f.write(json.dumps({"execute": name, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); q("qmp_capabilities")
def shot(n): print(n, q("screendump", filename=f"/out/shots/{mode}-{n}.png", format="png"), flush=True)
def keys(*k): q("send-key", keys=[{"type": "qcode", "data": x} for x in k]); time.sleep(.3)
def click(x, y):  # fractions of the screen
    ev = lambda **e: q("input-send-event", events=[e])
    q("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": int(v * 32767)}} for a, v in (("x", x), ("y", y))])
    time.sleep(.3)
    for d in (True, False): ev(type="btn", data={"down": d, "button": "left"}); time.sleep(.1)
t = 0
while t < 40:
    time.sleep(3); t += 3
    if t == 6: shot("menu")
    if t == 6 and mode in ("safe", "memory", "report"):
        for _ in range({"safe": 1, "memory": 2, "report": 3}[mode]): keys("down")
        shot("choice"); keys("ret")
time.sleep(45 if mode == "memory" else 25); shot("1-welcome")
if mode == "uefi":  # is Secure Boot really on?
    keys("meta_l", "ret"); time.sleep(3)
    for c in "sudo dmesg": keys({" ": "spc"}.get(c, c))
    keys("shift", "backslash")
    for c in "grep -i secure": keys({" ": "spc", "-": "minus"}.get(c, c))
    keys("ret"); time.sleep(3); shot("2-secure")
if mode == "memory":  # pull the stick out, then open the browser
    print(q("device_del", id="stick")); time.sleep(3); click(.09, .02); time.sleep(20); shot("2-unplugged")
if mode == "bios":
    click(.02, .02); time.sleep(3); shot("2-apps"); keys("esc")
    click(.09, .02); time.sleep(25); shot("3-web")
    keys("meta_l", "spc"); time.sleep(2); shot("4-main")
    keys("ctrl", "alt", "backspace"); time.sleep(4); shot("5-closed")
    keys("p"); 
    try: p.wait(40); print("power off: ok")
    except subprocess.TimeoutExpired: shot("6-poweroff"); print("power off: FAILED")
p.kill()
