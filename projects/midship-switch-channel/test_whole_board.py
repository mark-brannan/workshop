"""The whole board: symphony's pin map and net lists, sense taps, power copper, and the committed files match the model."""

import csv
import math
from pathlib import Path

from shapely.geometry import Point, box
from shop.testing import load_model

m = load_model(__file__, "whole_board")
B = m.build()
OUT = Path(__file__).parent / "out" / "whole-board"


def on(net):
    return {f"{q[0]}.{q[1]}" for q in B["pads"] if q[2] == net}


def test_fits_the_small_board_price():
    x0, y0, x1, y1 = B["outline"]
    assert x1 - x0 < 100 and y1 - y0 < 100


def test_every_channel_is_the_channel_boards_circuit():
    for n, g in m.GPIO.items():
        assert {f"R4{n}.1", f"R3{n}.1"} <= on(f"IO{g}" if g else "CH5_IN")
        assert on(f"LED{n}") == {f"R3{n}.2", f"U{n}.1"} and on(f"COL{n}") == {f"U{n}.4", f"R2{n}.2"}
        assert on(f"GATE{n}") == {f"Q{n}.1", f"R1{n}.2", f"D{n}.2", f"R2{n}.1"}
        assert {f"Q{n}.3", f"R1{n}.1", f"D{n}.1"} <= on("+12ALWAYS" if n == 8 else "+12LIGHTS")
        assert on(f"OUT{n}") == {f"Q{n}.2", f"J{n}.1"} | ({"D80.1"} if n == 8 else set())
        assert {f"U{n}.2", f"U{n}.3", f"R4{n}.2"} <= on("GND")


def test_esp32_pins_sit_where_espressif_draws_them():
    """DevKitC V4: with the antenna to the left, 3V3 is the lower row's left end and GND the upper row's."""
    at = {(q[0], q[1]): q for q in B["pads"]}
    for net, pin in {"IO32": 7, "IO33": 8, "IO25": 9, "IO26": 10, "IO27": 11, "3V3": 1, "PROBE_READ": 5, "5V": 19, "GND": 14}.items():
        assert at["A2", str(pin)][2] == at["A4", str(pin)][2] == net
    for net, pin in {"SDA": 6, "SCL": 3, "IO19": 8, "IO18": 9, "PROBE_DRIVE": 12, "GND": 1}.items():
        assert at["A1", str(pin)][2] == net
    rows = {r: at[r, "1"][4] for r in ("A1", "A2", "A4")}
    assert round(rows["A2"] - rows["A1"], 3) == 25.4 and round(rows["A4"] - rows["A1"], 3) == 22.86


def test_current_sensors():
    """INA226 datasheet: A1 is pin 1, A0 pin 2. Address = 0x40 + 4 x A1 + A0 for pins tied to GND (0) or VS (1)."""
    bit = {"GND": 0, "3V3": 1}
    got = []
    for i, p in enumerate(m.CHIPS):
        pin = {q[1]: q[2] for q in B["pads"] if q[0] == f"U1{i}"}
        got.append(0x40 + 4 * bit[pin["1"]] + bit[pin["2"]])
        assert (pin["4"], pin["5"], pin["6"], pin["7"]) == ("SDA", "SCL", "3V3", "GND")
        assert (pin["10"], pin["9"]) == (("P3_RETURN", "P3_S-") if p == "P3" else (f"{p}_S+", f"{p}_S-"))
        assert len(on(pin["8"])) == 2 and any(r.startswith(f"R8{i}.") for r in on(pin["8"]))
        assert f"C8{i}.1" in on("GND") and f"C8{i}.2" in on("3V3")
    assert got == [0x40, 0x41, 0x44, 0x45]


def test_probe_circuit():
    assert on("PROBE_DRIVE") == {"A1.12", "R91.2"} and on("PROBE_READ") == {"A2.5", "A4.5", "R94.2"}
    assert on("PROBE_NODE") == {"R91.1", "R92.2", "R94.1", "C91.1"}
    assert on("PROBE_AC") == {"C92.2", "R92.1"} and on("PROBE_A") == {"C92.1", "J15.1"}
    assert on("PROBE_BC") == {"C93.2", "R93.1"} and on("PROBE_B") == {"C93.1", "J15.2"}
    assert {"R93.2", "C91.2"} <= on("GND")


def test_p3_sense_pair_meets_power_only_at_the_shunt():
    pad = {q[1]: box(q[3] - q[5] / 2, q[4] - q[6] / 2, q[3] + q[5] / 2, q[4] + q[6] / 2) for q in B["pads"] if q[0] == "S3"}
    assert on("P3_S-") == {"S3.4", "U12.9"} and pad["4"].intersects(pad["2"])
    assert on("P3_RETURN") == {"J8.2", "S3.1", "U12.10"}


def test_power_copper():
    """IPC-2221, 1 oz outer copper, 10 C rise: the lights' feed 5 A (stand-in), the pump's 3.5 A. Gate feeds and sense lines are under 1 mm."""
    def amps(w):
        return 0.048 * 10 ** 0.44 * (w / 0.0254 * 1.378) ** 0.725
    power = [(n, a, c, w) for n, a, c, w, _ in B["tracks"][:B["fixed"]] if w > 1]
    assert min(amps(w) for n, a, c, w in power if n == "+12LIGHTS" and Point(a).distance(Point(c)) > 5) >= 5
    assert min(amps(w) for n, a, c, w in power if n == "+12ALWAYS" and Point(a).distance(Point(c)) > 10) >= 3.5
    assert min(amps(w) for n, _, _, w in power if n.startswith("OUT") or n == "P3_RETURN") >= 3.5


def test_no_copper_under_the_antenna():
    zone = box(*m.ANTENNA)
    assert not [q for q in B["pads"] if zone.contains(Point(q[3], q[4]))]
    assert not [t for t in B["tracks"] if zone.intersects(Point(t[1])) or zone.intersects(Point(t[2]))]


def test_committed_files_match_model():
    assert (OUT / f"{m.NAME}.kicad_pcb").read_text() == m.ch.one.to_kicad(B)
    fitted = {q[0] for q in B["pads"] if q[8] == "F"}
    placed = {r["Designator"] for r in csv.DictReader((OUT / "fab" / f"{m.NAME}-positions.csv").open())}
    listed = {d for r in csv.DictReader((OUT / "fab" / f"{m.NAME}-bom.csv").open()) for d in r["Designator"].split(",")}
    assert placed == listed == fitted
    assert (OUT / "fab" / f"{m.NAME}-gerbers.zip").exists()


def test_placement_file_turns_pin_1_onto_its_pad():
    """KiCad's own footprints, unturned: pin 1 of a chip is upper left, of a two-pad part left. Rotation is counter-clockwise."""
    for r in csv.DictReader((OUT / "fab" / f"{m.NAME}-positions.csv").open()):
        ref, turn = r["Designator"], math.radians(float(r["Rotation"]))
        x, y = float(r["Mid X"][:-2]) - m.PAGE, -float(r["Mid Y"][:-2]) - m.PAGE
        px, py = (-2.2, -1.0) if ref[0] == "U" else (-1, 0)
        qx, qy = px * math.cos(turn) + py * math.sin(turn), -px * math.sin(turn) + py * math.cos(turn)      # y down
        one = next(q for q in B["pads"] if (q[0], q[1]) == (ref, "1"))
        dx, dy = one[3] - x, one[4] - y
        assert (dx * qx + dy * qy) / (math.hypot(dx, dy) * math.hypot(qx, qy)) > 0.99, ref
