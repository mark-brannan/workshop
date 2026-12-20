import json, shutil, zipfile
from pathlib import Path

import pytest

from shop import footing, orcacheck, orcaslice, slicer3mf

ROOT = Path(__file__).resolve().parents[1]
# Saved from Orca (K2 Plus, ASA), frozen here: a project's own 3MF loses its
# Orca settings whenever shop build rewrites it.
SAVED = ROOT / "tests/fixtures/orca-saved-k2plus-asa.3mf"
FULL = ["0.20mm Strength @Creality K2 Plus 0.4 nozzle", "", "Creality K2 Plus 0.4 nozzle"]
CUBE = [(x, y, z) for z in (-5, 5) for y in (-5, 5) for x in (-5, 5)]  # centred on the origin, as OpenSCAD leaves it
TRIS = [(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4),
        (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5)]


def bare(path: Path, transform: str = "") -> Path:
    v = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in CUBE)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in TRIS)
    tr = f' transform="{transform}"' if transform else ""
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", '<?xml version="1.0"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
                   f'<resources><object id="1" name="cube" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object></resources>'
                   f'<build><item objectid="1"{tr}/></build></model>')
    return path


def test_placed_tells_a_plate_from_a_bare_build(tmp_path):
    assert not orcaslice.placed(bare(tmp_path / "a.3mf"))
    assert orcaslice.placed(bare(tmp_path / "b.3mf", "1 0 0 0 1 0 0 0 1 100 100 5"))


def fake_orca(tmp_path, monkeypatch, result: dict, resets: bool = False):
    """An orca-slicer that exports with inherits_group truncated, as the real one does.

    ``resets``: as for a model that was sliced before, a fan value not listed as an override goes back to the preset's 80.
    """
    seen = {}

    def run(cmd, cwd, **_):
        seen["cmd"] = cmd
        cwd = Path(cwd)
        (cwd / "result.json").write_text(json.dumps(result))
        if result["return_code"] == 0:
            settings = orcaslice.read_settings(Path(cmd[-1]))
            listed = settings["different_settings_to_system"][1].split(";")
            fan = {k: "80" if resets and k not in listed else ",".join(settings[k]) for k in orcaslice.FAN_KEYS}
            (cwd / "plate_1.gcode").write_text(f"; filament_type = {';'.join(settings['filament_type'])}\n" + "".join(f"; {k} = {v}\n" for k, v in fan.items()))
            settings["inherits_group"] = settings["inherits_group"][:2]
            with zipfile.ZipFile(Path(cmd[-1])) as zin, zipfile.ZipFile(cwd / "sliced.3mf", "w") as zout:
                zout.writestr("3D/3dmodel.model", zin.read("3D/3dmodel.model"))
                zout.writestr("3D/Objects/cube_1.model", zin.read("3D/3dmodel.model"))
                zout.writestr(orcaslice.SETTINGS, json.dumps(settings))
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(orcaslice.subprocess, "run", run)
    return seen


def test_kept_3mf_carries_the_grafted_settings_whole(tmp_path, monkeypatch):
    seen = fake_orca(tmp_path, monkeypatch, {"return_code": 0})
    out = tmp_path / "out"
    model = bare(tmp_path / "m_scad.3mf")
    kept, gcode = orcaslice.slice_model(SAVED, model, out)
    assert (kept, gcode) == (out / "m_scad.3mf", out / "m_scad.gcode")
    assert orcaslice.read_settings(kept)["inherits_group"] == FULL
    assert gcode.read_text().startswith("; filament_type")
    assert seen["cmd"][seen["cmd"].index("--arrange") + 1] == "1"  # unplaced: arranged


def test_a_placed_plate_keeps_its_placement(tmp_path, monkeypatch):
    seen = fake_orca(tmp_path, monkeypatch, {"return_code": 0})
    orcaslice.slice_model(SAVED, bare(tmp_path / "p.3mf", "1 0 0 0 1 0 0 0 1 100 100 5"), tmp_path / "out")
    assert seen["cmd"][seen["cmd"].index("--arrange") + 1] == "0"


def test_a_failed_slice_reports_orcas_error(tmp_path, monkeypatch):
    fake_orca(tmp_path, monkeypatch, {"return_code": -50, "error_string": "The plate has nothing to slice"})
    with pytest.raises(RuntimeError, match="-50: The plate has nothing to slice"):
        orcaslice.slice_model(SAVED, bare(tmp_path / "m.3mf"), tmp_path / "out")
    assert not (tmp_path / "out" / "m.3mf").exists()


@pytest.mark.skipif(shutil.which("orca-slicer") is None, reason="orca-slicer not installed")
def test_real_slice_survives_a_build_and_orcacheck(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    model = bare(out / "cube_scad.3mf")
    kept, gcode = orcaslice.slice_model(SAVED, model, out)
    assert kept == model and gcode.stat().st_size > 0
    assert orcacheck.warnings(kept) == []
    prior = slicer3mf.read_prior(kept)  # what shop build does when it rewrites the 3MF
    bare(kept)
    assert "kept" in slicer3mf.carry(prior, kept)
    assert orcacheck.warnings(kept) == []


def two_bodies(path: Path, on_bed: bool) -> Path:
    import trimesh
    from shop.plate import Placed, write_3mf
    write_3mf([Placed("brim", trimesh.creation.box((20, 20, 0.4))), Placed("part", trimesh.creation.box((5, 5, 20)))],
              path, on_bed=on_bed)
    return path


def test_several_unplaced_objects_are_not_arranged_apart(tmp_path, monkeypatch):
    seen = fake_orca(tmp_path, monkeypatch, {"return_code": 0})
    with pytest.raises(RuntimeError, match="arranging moves each on its own"):
        orcaslice.slice_model(SAVED, two_bodies(tmp_path / "m.3mf", on_bed=False), tmp_path / "out")
    assert "cmd" not in seen


def test_a_plate_keeps_its_placement_whatever_its_lines_say(tmp_path, monkeypatch):
    seen = fake_orca(tmp_path, monkeypatch, {"return_code": 0})
    orcaslice.slice_model(SAVED, two_bodies(tmp_path / "p.3mf", on_bed=True), tmp_path / "out")
    assert seen["cmd"][seen["cmd"].index("--arrange") + 1] == "0"


def test_asa_and_abs_part_fan_is_capped_per_filament():
    s = {"filament_type": ["ASA", "PETG", "ABS"], "fan_max_speed": ["80", "80", "20"],
         "overhang_fan_speed": ["100", "100", "100"], "fan_min_speed": ["10", "10", "10"]}
    changed = orcaslice.cap_fan(s)
    assert s["fan_max_speed"] == ["30", "80", "20"]
    assert s["overhang_fan_speed"] == ["30", "100", "30"]
    assert s["fan_min_speed"] == ["10", "10", "10"]
    assert len(changed) == 2


def test_petg_fan_is_left_alone():
    s = {"filament_type": ["PETG"], "fan_max_speed": ["90"]}
    assert orcaslice.cap_fan(s) == [] and s["fan_max_speed"] == ["90"]


def test_a_slice_of_asa_keeps_the_capped_fan(tmp_path, monkeypatch):
    fake_orca(tmp_path, monkeypatch, {"return_code": 0})
    kept, _ = orcaslice.slice_model(SAVED, bare(tmp_path / "m.3mf"), tmp_path / "out")
    s = orcaslice.read_settings(kept)
    assert s["filament_type"] == ["ASA"] and max(float(x) for x in s["fan_max_speed"]) <= orcaslice.FAN_CAP


def test_the_cap_is_listed_as_an_override_in_its_filaments_slot():
    s = {"filament_type": ["PETG", "ASA"], "fan_max_speed": ["90", "80"], "overhang_fan_speed": ["90", "20"],
         "different_settings_to_system": ["brim_type", "", "chamber_temperature;fan_max_speed", "host_type"]}
    orcaslice.cap_fan(s)
    assert s["different_settings_to_system"] == ["brim_type", "", "chamber_temperature;fan_max_speed;overhang_fan_speed", "host_type"]


def test_the_cap_holds_when_the_model_was_sliced_before(tmp_path, monkeypatch):
    fake_orca(tmp_path, monkeypatch, {"return_code": 0}, resets=True)
    _, gcode = orcaslice.slice_model(SAVED, bare(tmp_path / "m.3mf"), tmp_path / "out")
    assert "; fan_max_speed = 30\n" in gcode.read_text()


def test_a_gcode_over_the_fan_cap_is_refused_and_not_kept(tmp_path, monkeypatch):
    fake_orca(tmp_path, monkeypatch, {"return_code": 0}, resets=True)
    monkeypatch.setattr(orcaslice, "cap_fan", lambda settings: [])
    with pytest.raises(RuntimeError, match="part fan is over the 30% cap.*fan_max_speed 80"):
        orcaslice.slice_model(SAVED, bare(tmp_path / "m.3mf"), tmp_path / "out")
    assert not list((tmp_path / "out").iterdir())


@pytest.mark.parametrize("header, over", [
    ("; filament_type = PETG;ASA\n; fan_max_speed = 90,30\n; fan_min_speed = 10,10\n; overhang_fan_speed = 90,30\n", []),
    ("; filament_type = PETG;ASA\n; fan_max_speed = 90,80\n; fan_min_speed = 10,10\n; overhang_fan_speed = 90,30\n", ["fan_max_speed 80"]),
    ("; filament_type = PETG\n; fan_max_speed = 90\n", []),
    ("; filament_type = ABS\n; fan_max_speed = 30\n; fan_min_speed = 10\n", ["overhang_fan_speed not found"]),
    ("; filament_type = ASA\n; fan_max_speed = nil\n; fan_min_speed = 10\n; overhang_fan_speed = 30\n", ["fan_max_speed nil"]),
    ("G1 X0\n", ["filament_type not found"]),
])
def test_the_fan_is_read_from_the_gcode_per_filament(tmp_path, header, over):
    (tmp_path / "a.gcode").write_text(header)
    assert orcaslice.fan_over(tmp_path / "a.gcode") == over


@pytest.mark.skipif(shutil.which("orca-slicer") is None, reason="orca-slicer not installed")
def test_real_second_slice_keeps_the_cap(tmp_path):
    """Orca resets an unlisted value to its preset when the model 3MF was sliced before."""
    first, _ = orcaslice.slice_model(SAVED, bare(tmp_path / "cube.3mf"), tmp_path / "one")
    _, gcode = orcaslice.slice_model(SAVED, first, tmp_path / "two")
    assert orcaslice.fan_over(gcode) == []
    assert "\nM106 S204" not in gcode.read_text()  # 80%


@pytest.mark.parametrize("name, filament", [("asa", "ASA"), ("asa-cf", "ASA-CF")])
def test_a_shared_profile_is_grafted_by_name(tmp_path, monkeypatch, name, filament):
    fake_orca(tmp_path, monkeypatch, {"return_code": 0})
    source = orcaslice.settings_source(name)
    kept, _ = orcaslice.slice_model(source, bare(tmp_path / "m.3mf"), tmp_path / "out")
    s = orcaslice.read_settings(kept)
    assert s == orcaslice.read_settings(source)  # whole, and nothing left for the fan cap to change
    assert s["filament_type"] == [filament]
    assert s.keys() == orcaslice.read_settings(SAVED).keys()  # every setting resolved, as Orca saves it
    assert float(s["chamber_temperature"][0]) > 40  # at 40 or less this printer leaves the chamber heater off
    assert s["brim_type"] in footing.FULL_BRIMS and float(s["brim_width"]) >= footing.BRIM_WIDTH


def test_every_profile_file_has_a_name_and_a_help_line():
    assert {p.stem for p in orcaslice.PROFILES.glob("*.json")} == set(orcaslice.PROFILE_HELP)


def test_a_path_is_still_a_path_and_an_unknown_name_is_refused(tmp_path, capsys):
    assert orcaslice.settings_source(str(SAVED)) == SAVED
    with pytest.raises(SystemExit):
        orcaslice.main(["asa-gf", str(bare(tmp_path / "m.3mf")), str(tmp_path / "out")])
    assert "asa, asa-cf" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


@pytest.mark.skipif(shutil.which("orca-slicer") is None, reason="orca-slicer not installed")
def test_orca_slices_with_a_shared_profile(tmp_path):
    source = orcaslice.settings_source("asa-cf")
    _, gcode = orcaslice.slice_model(source, bare(tmp_path / "cube.3mf"), tmp_path / "out")
    want = orcaslice.read_settings(source)
    used = dict(line[2:].rstrip("\n").split(" = ", 1) for line in gcode.open() if line.startswith("; ") and " = " in line)
    for k in ("layer_height", "wall_loops", "sparse_infill_density", "brim_type", "brim_width", "inner_wall_speed",
              "nozzle_temperature", "hot_plate_temp", "chamber_temperature", "fan_max_speed", "overhang_fan_speed"):
        assert used[k] == (want[k] if isinstance(want[k], str) else want[k][0]), k
