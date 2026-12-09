import zipfile
from pathlib import Path

from shop import slicer3mf

MODEL = ('<?xml version="1.0"?><model><resources><object id="1"><mesh><vertices>{v}</vertices>'
         '<triangles><triangle v1="0" v2="1" v3="2"/></triangles></mesh></object></resources>'
         '<build><item objectid="1" transform="1 0 0 0 1 0 0 0 1 5 6 7"/></build></model>')


def verts(*pts):
    return "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in pts)


def fresh(path: Path, h: float):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", MODEL.format(v=verts((0, 0, 0), (10, 0, 0), (0, 10, h))))


def project(path: Path, h: float):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", MODEL.format(v=verts((0, 0, 0), (0, 0, 0), (0, 0, 0))).replace("<mesh>", "<components/><mesh>", 0))
        z.writestr("3D/Objects/o.model", MODEL.format(v=verts((-5, -5, -h / 2), (5, -5, -h / 2), (-5, 5, h / 2))))
        z.writestr(slicer3mf.SETTINGS, '{"layer_height": "0.2"}')


def test_no_project_is_left_alone(tmp_path):
    p = tmp_path / "a.3mf"
    fresh(p, 4)
    assert slicer3mf.read_prior(p) is None
    assert slicer3mf.read_prior(tmp_path / "missing.3mf") is None


def test_unchanged_geometry_keeps_the_users_file(tmp_path):
    p = tmp_path / "a.3mf"
    project(p, 4)
    old = p.read_bytes()
    prior = slicer3mf.read_prior(p)
    fresh(p, 4)
    assert "unchanged" in slicer3mf.carry(prior, p)
    assert p.read_bytes() == old and not (tmp_path / "printed").exists()


def test_changed_geometry_archives_and_grafts(tmp_path):
    p = tmp_path / "a.3mf"
    project(p, 4)
    old = p.read_bytes()
    prior = slicer3mf.read_prior(p)
    fresh(p, 8)
    slicer3mf.carry(prior, p)
    (arch,) = (tmp_path / "printed").glob("a.*.3mf")
    assert arch.read_bytes() == old
    with zipfile.ZipFile(p) as z:
        assert slicer3mf.SETTINGS in z.namelist()  # settings survive
        zs = [v[2] for v in slicer3mf._verts(z.read("3D/Objects/o.model").decode())]
        assert max(zs) - min(zs) == 8 and abs(max(zs) + min(zs)) < 1e-6  # new mesh, recentred
        assert 'transform="1 0 0 0 1 0 0 0 1 5 6 4"' in z.read("3D/3dmodel.model").decode()  # sits on the bed


def flat_project(path: Path, h: float):
    """Settings grafted onto a bare OpenSCAD 3mf: no 3D/Objects, the mesh in 3dmodel.model, unplaced."""
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", MODEL.format(v=verts((0, 0, 0), (10, 0, 0), (0, 10, h))))
        z.writestr(slicer3mf.SETTINGS, '{"layer_height": "0.2"}')


def test_flat_project_unchanged_is_kept(tmp_path):
    p = tmp_path / "a.3mf"
    flat_project(p, 4)
    old = p.read_bytes()
    prior = slicer3mf.read_prior(p)
    fresh(p, 4)
    assert "unchanged" in slicer3mf.carry(prior, p)
    assert p.read_bytes() == old


def test_flat_project_changed_keeps_settings_and_takes_new_mesh(tmp_path):
    p = tmp_path / "a.3mf"
    flat_project(p, 4)
    prior = slicer3mf.read_prior(p)
    fresh(p, 8)
    slicer3mf.carry(prior, p)
    assert len(list((tmp_path / "printed").glob("a.*.3mf"))) == 1
    with zipfile.ZipFile(p) as z:
        assert z.read(slicer3mf.SETTINGS) == b'{"layer_height": "0.2"}'
        assert max(v[2] for v in slicer3mf._verts(z.read("3D/3dmodel.model").decode())) == 8


def stamped(path: Path, date: str, uuid: str, h: float = 4):
    model = MODEL.format(v=verts((0, 0, 0), (10, 0, 0), (0, 10, h)))
    model = model.replace("<resources>", f'<metadata name="CreationDate" preserve="1">{date}</metadata><resources>')
    model = model.replace('<object id="1"', f'<object id="1" p:UUID="{uuid}"')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", model)


def test_rebuild_differing_only_in_stamps_keeps_the_old_bytes(tmp_path):
    p = tmp_path / "a.3mf"
    stamped(p, "2026-11-26T01:30:18Z", "aaaa")
    old = slicer3mf.read_existing(p)
    stamped(p, "2026-12-05T08:50:58Z", "bbbb")
    assert slicer3mf.keep_if_unchanged(old, p)
    assert p.read_bytes() == old


def test_rebuild_with_changed_geometry_is_kept_new(tmp_path):
    p = tmp_path / "a.3mf"
    stamped(p, "2026-11-26T01:30:18Z", "aaaa", h=4)
    old = slicer3mf.read_existing(p)
    stamped(p, "2026-12-05T08:50:58Z", "bbbb", h=5)
    assert not slicer3mf.keep_if_unchanged(old, p)
    assert p.read_bytes() != old
    assert b'z="5"' in zipfile.ZipFile(p).read("3D/3dmodel.model")


def test_no_old_file_or_not_a_zip_is_kept_new(tmp_path):
    p = tmp_path / "a.3mf"
    stamped(p, "2026-12-05T08:50:58Z", "bbbb")
    assert not slicer3mf.keep_if_unchanged(None, p)
    first = p.read_bytes()
    assert not slicer3mf.keep_if_unchanged(b"not a zip", p)
    assert p.read_bytes() == first


def test_normalized_rebuilds_are_byte_identical_and_uuids_follow_content(tmp_path):
    a, b, c = tmp_path / "a.3mf", tmp_path / "b.3mf", tmp_path / "c.3mf"
    stamped(a, "2026-11-26T01:30:18Z", "aaaa")
    stamped(b, "2026-12-05T08:50:58Z", "bbbb")
    stamped(c, "2026-12-05T08:50:58Z", "bbbb", h=5)
    for p in (a, b, c):
        slicer3mf.normalize(p)
    assert a.read_bytes() == b.read_bytes()
    assert a.read_bytes() != c.read_bytes()


def test_normalize_leaves_a_slicer_project_alone(tmp_path):
    p = tmp_path / "p.3mf"
    project(p, 4)
    before = p.read_bytes()
    slicer3mf.normalize(p)
    assert p.read_bytes() == before
