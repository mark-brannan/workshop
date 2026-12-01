"""Record the K2 Plus toolhead's path from Klipper, and plot it.

The stock wipe macros (NOZZLE_CLEAR, BOX_NOZZLE_CLEAN) are compiled into
Creality's Klipper modules, so their moves can't be read; this records them.

    uv run python projects/k2-plus-mods/record_toolhead.py record out.csv [seconds]
    uv run python projects/k2-plus-mods/record_toolhead.py plot out.csv out.png [xmin xmax ymin ymax]

Recording streams Klipper's toolhead move queue over ssh (every move, exact)
until the time runs out or Ctrl-C. It only reads; it sends no gcode.
"""

import csv
import subprocess
import sys

PRINTER = "root@192.168.0.190"
# Runs on the printer: subscribe to Klipper's toolhead move queue, print one line per move.
REMOTE = r"""
import socket, json, sys
s = socket.socket(socket.AF_UNIX); s.connect("/tmp/klippy_uds")
s.sendall(json.dumps({"id": 1, "method": "motion_report/dump_trapq",
    "params": {"name": "toolhead", "response_template": {"q": 1}}}).encode() + b"\x03")
buf = b""
while True:
    d = s.recv(65536)
    if not d: break
    buf += d
    *msgs, buf = buf.split(b"\x03")
    for m in msgs:
        for row in json.loads(m).get("params", {}).get("data", []):
            t, dur, v0, a, p, u = row
            print(t, dur, v0, a, *p, *u, flush=True)
"""
COLS = ["t", "dur", "v0", "a", "x", "y", "z", "dx", "dy", "dz"]


def record(path, seconds=3600.0):
    """Every planned move, exact: start point, direction, speed, accel."""
    with open(path, "w", newline="") as f:
        f.write(",".join(COLS) + "\n")
        cmd = ["timeout", str(int(seconds)), "ssh", "-o", "BatchMode=yes", PRINTER, "python3", "-"]
        try:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            proc.stdin.write(REMOTE)
            proc.stdin.close()
            for line in proc.stdout:
                f.write(",".join(line.split()) + "\n")
                f.flush()
        except KeyboardInterrupt:
            proc.terminate()


def samples(path, step=0.005):
    """Positions along each move every `step` seconds, from v0 and accel."""
    rows = [dict(zip(COLS, map(float, r))) for r in list(csv.reader(open(path)))[1:]]
    if not rows:
        return [], [], [], []
    t0 = rows[0]["t"]
    T, X, Y, Z = [], [], [], []
    for r in rows:
        n = max(1, int(r["dur"] / step))
        for i in range(n + 1):
            tt = r["dur"] * i / n
            d = r["v0"] * tt + 0.5 * r["a"] * tt * tt
            T.append(r["t"] + tt - t0)
            X.append(r["x"] + r["dx"] * d)
            Y.append(r["y"] + r["dy"] * d)
            Z.append(r["z"] + r["dz"] * d)
    return T, X, Y, Z


def plot(path, png, box=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t, x, y, z = samples(path)
    plt.style.use("dark_background")
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 6), facecolor="#111")
    sc = a.scatter(x, y, c=t, s=6, cmap="plasma")
    a.plot(x, y, lw=0.5, color="#888")
    a.set_aspect("equal")
    a.set_xlabel("X mm")
    a.set_ylabel("Y mm (rear is up)")
    if box:
        a.set_xlim(box[0], box[1])
        a.set_ylim(box[2], box[3])
    fig.colorbar(sc, ax=a, label="seconds")
    a.set_title("Toolhead path, top view")
    b.plot(t, z, color="#4fc3f7", label="Z")
    b.set_xlabel("seconds")
    b.set_ylabel("Z mm")
    b2 = b.twinx()
    b2.plot(t, x, color="#ffb74d", lw=0.8, label="X")
    b2.plot(t, y, color="#81c784", lw=0.8, label="Y")
    b2.set_ylabel("X, Y mm")
    b.set_title("Z (blue), X (orange), Y (green) over time")
    fig.tight_layout()
    fig.savefig(png, dpi=110, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "record":
        record(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 3600.0)
    elif cmd == "plot":
        box = [float(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else None
        plot(sys.argv[2], sys.argv[3], box)
