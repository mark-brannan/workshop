"""The masthead board's schematic: what is wired to what, that KiCad's rule check passes, and that every low is read as low."""

import csv
from pathlib import Path

import pytest

from shop import pcbfab
from shop.testing import load_model

m = load_model(__file__)
OUT = Path(__file__).parent / "out"
SCH = OUT / f"{m.NAME}.kicad_sch"

# Typed from each part's datasheet pin table, by pin number, not read back from model.py.
# U3, U4 and D3 checked 2026-12-28 against the datasheets LCSC serves for C14289 (HT75xx-1 v2.81), C21659 (XC6206) and
# C38838 (PESDxL2BT).
NETS = {
    "VCABLE": "J1.1 D1.2",
    "SDA_CABLE": "J1.3 U1.2 U1.3 R1.2 D3.1",
    "SCL_CABLE": "J1.5 U1.5 U1.6 R2.2 D3.2",
    "SDA_3V3": "U1.1 U2.6 U7.12 U8.1 R3.2",
    "SCL_3V3": "U1.7 U2.7 U7.13 U8.4 R4.2",
    "SDA_1V8": "U2.3 U5.4 U6.8",
    "SCL_1V8": "U2.2 U5.1 U6.2",
    "+12V": "D1.1 D2.1 U1.8 U3.2 R1.1 R2.1 C1.1 C4.1",
    "+3V3": "U3.3 U4.3 U2.8 U5.2 U7.3 U7.10 U8.2 R3.1 R4.1 C2.1 C5.1 C6.1 C8.1 C10.1 C11.1 C12.1",
    "+1V8": "U4.2 U2.1 U2.5 U6.1 C3.1 C7.1 C9.1",
    "GND": "J1.2 J1.4 J1.6 D2.2 D3.3 U1.4 U2.4 U3.1 U4.1 U5.3 U6.3 U6.5 U7.1 U7.2 U7.5 U7.6 U7.7 U7.8 U7.11 U7.14 U7.15"
           " U7.16 U8.3 R5.2 R6.2 " + " ".join(f"C{i}.2" for i in range(1, 13)),
    "Net-(U7-REXT)": "U7.4 R5.1",
    "Net-(U8-ADDR)": "U8.5 R6.1",
}
UNUSED = {"U6.4", "U6.6", "U6.7", "U7.9"}      # AS7341 LED driver, GPIO and interrupt; AS7331 READY


def check_nets(nets: dict[str, list[str]]) -> None:
    named = {k: set(v) for k, v in nets.items() if not k.startswith("unconnected-")}
    assert named == {k: set(v.split()) for k, v in NETS.items()}
    assert {p for k, v in nets.items() if k.startswith("unconnected-") for p in v} == UNUSED


def test_committed_nets():
    with (OUT / "nets.csv").open(newline="") as f:
        check_nets({r["net"]: r["pins"].split() for r in csv.DictReader(f)})


def test_kicad_rule_check_is_clean_and_nets_are_current():
    read = pcbfab.erc(SCH)
    if read is None:
        pytest.skip("no KiCad on this box")
    found, nets = read
    assert found == []
    check_nets(nets)


def test_committed_files_match_model():
    for name, text in m.files().items():
        assert (OUT / name).read_text() == text, f"{name}: run shop build projects/{m.NAME}"


# Datasheet volts, worst case; the 3.3 V rail at its 3.2 V minimum, the head from -20 to 60 C.
RAIL, COLD, HOT = 3.2, -20, 60
VEML_LOW, VEML_HIGH = 0.4, 1.3
AS7341_LOW, AS7341_HIGH = 0.54, 1.26


def test_every_low_sent_is_read_as_low():
    pull_up_ma = (RAIL - 0.7) / 4.7
    assert m.P.r_local == "4.7k"
    # P82B96 Sx low: 0.79 V at 0.2 mA, 1.0 V at 3 mA (maximum, 25 C), 1.8 mV higher per degree colder; straight line between
    sx_low = 0.79 + (1.0 - 0.79) * (pull_up_ma - 0.2) / (3 - 0.2) + 0.0018 * (25 - COLD)
    assert sx_low < 0.3 * RAIL                         # AS7331, MLX90632 and the TCA9509's B side
    assert min(VEML_LOW, AS7341_LOW) < 0.67            # why these two may not sit on the P82B96 side
    assert 0.3 < min(VEML_LOW, AS7341_LOW)             # TCA9509 A side pulls to 0.3 V at most


def test_every_low_answered_is_read_as_low():
    sx_reads_low = 0.6 - 0.002 * (HOT - 25)            # P82B96 Sx threshold: 0.6 V at least at 25 C, 2 mV lower per degree hotter
    for part, low in {"AS7331": 0.4, "MLX90632": 0.4, "TCA9509 B side": 0.2}.items():
        assert low < sx_reads_low, part
    a_side_guaranteed, a_side_typical = 0.110, 0.150   # what the TCA9509 reads as low from a device on its 1 mA source
    assert 0.4 / 6 < a_side_guaranteed                 # AS7341: 0.4 V at 6 mA
    assert 0.4 / 3 < a_side_typical                    # VEML7700: estimated, 3 mA at 0.4 V; typical only, so it is bench-checked


def test_highs_on_the_1v8_side():
    assert max(VEML_HIGH, AS7341_HIGH, 0.7 * 1.8) < 1.8 * 0.98


def test_cable_line_current():
    """The P82B96 sinks 30 mA a line. This end's share leaves room for a cabin-end pull-up of 680 ohm or more."""
    here = 12 / 2200
    assert m.P.r_cable == "2.2k"
    assert here + 12 / 680 < 0.030
    assert 12 ** 2 / 2200 < 0.125                      # watts in an 0805 held low
