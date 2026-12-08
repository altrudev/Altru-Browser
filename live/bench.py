"""Measure the image like a modest old laptop: 2 cores, limited memory, a 25 MB/s USB stick.
usage (inside the tools container): bench.py ISO MEMORY_MB"""
import http.server, json, socket, subprocess, sys, threading, time
iso, mem = sys.argv[1:3]
# Runs inside the emulated laptop and reports over its serial port.
SCRIPT = r"""
exec > /dev/ttyS0 2>&1
echo "== $1"; cut -d' ' -f1 /proc/uptime
[ "$1" = idle ] && { systemd-analyze; systemd-analyze blame | head -12; ps -eo etimes=,comm= | grep -E 'altru|waybar|foot'; df -h / | cat; }
free -m
a=$(awk '/^cpu /{print $5+$6, $2+$3+$4+$5+$6+$7+$8}' /proc/stat); sleep 10; b=$(awk '/^cpu /{print $5+$6, $2+$3+$4+$5+$6+$7+$8}' /proc/stat)
echo "$a $b" | awk '{printf "CPU busy over 10 s: %.1f%%\n", 100*(1-($3-$1)/($4-$2))}'
for p in /proc/[0-9]*; do s=$(awk '/^Pss:/{print $2}' $p/smaps_rollup 2>/dev/null); [ -n "$s" ] && echo "$((s/1024)) MB $(cat $p/comm)"; done | sort -rn | head -16
zramctl | cat; echo "== end $1"
"""
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(SCRIPT.encode())
    def log_message(self, *a): pass
threading.Thread(target=http.server.HTTPServer(("", 8000), H).serve_forever, daemon=True).start()
open("/tmp/s", "w").close()
p = subprocess.Popen(["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "2", "-m", mem, "-vga", "std", "-display", "none",
    "-qmp", "unix:/tmp/q,server,nowait", "-serial", "file:/tmp/s", "-device", "qemu-xhci", "-device", "usb-tablet",
    "-drive", f"if=none,id=u,format=raw,readonly=on,throttling.bps-read=25000000,file={iso}",
    "-device", "usb-storage,drive=u,bootindex=1", "-nic", "user,model=e1000"])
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
def keys(*k): q("send-key", keys=[{"type": "qcode", "data": x} for x in k]); time.sleep(.15)
M = {" ": ["spc"], "-": ["minus"], ".": ["dot"], "/": ["slash"], ":": ["shift", "semicolon"], "|": ["shift", "backslash"]}
def typ(t):
    for c in t: keys(*M.get(c, [c]))
    keys("ret")
def run(tag, wait=60):
    typ(f"curl -s 10.0.2.2:8000/|sudo bash -s {tag}")
    for _ in range(wait):
        time.sleep(1)
        if f"== end {tag}" in open("/tmp/s", errors="replace").read(): return
    print("no answer for", tag); q("screendump", filename=f"/out/bench/fail-{mem}-{tag}.png", format="png")
time.sleep(5); keys("ret"); time.sleep(100)
keys("meta_l", "ret"); time.sleep(6); run("idle")
typ("setsid -f firefox-esr https://en.wikipedia.org/wiki/canada"); time.sleep(45)
q("screendump", filename=f"/out/bench/web-{mem}.png", format="png")
keys("meta_l", "ret"); time.sleep(6); run("web")
print(open("/tmp/s", errors="replace").read()); p.kill()
