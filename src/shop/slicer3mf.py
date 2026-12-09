"""Keep a slicer project's settings when a build rewrites its 3mf.

A 3mf the user has saved from OrcaSlicer/Bambu Studio (it carries ``Metadata/project_settings.config``)
holds their printer, filament and process settings. A plain rebuild would replace it with a bare mesh.
``carry`` is best effort:

* geometry unchanged: the user's file is put back byte for byte;
* geometry changed: the old file is archived under ``printed/`` beside it (``<name>.<sha8>.3mf``, kept
  for reference), and the new mesh is grafted into a copy of the user's project, so settings, plate and
  object placement survive. Stale thumbnails stay until the slicer next saves; reslice to be sure.
"""

from __future__ import annotations

import hashlib
import re
import uuid
import zipfile
from io import BytesIO
from pathlib import Path

SETTINGS = "Metadata/project_settings.config"
MESH = re.compile(r"<mesh>.*?</mesh>", re.S)
VERTEX = re.compile(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"')
ITEM = re.compile(r'(<item\b[^>]*\btransform=")([^"]*)(")')
TOL = 1e-3


def read_prior(path: Path) -> bytes | None:
    """The existing file's bytes if it is a slicer project, else None."""
    path = Path(path)
    if not path.exists():
        return None
    data = path.read_bytes()
    try:
        with zipfile.ZipFile(BytesIO(data)) as z:
            return data if SETTINGS in z.namelist() else None
    except zipfile.BadZipFile:
        return None


def _verts(mesh: str) -> list[tuple[float, float, float]]:
    return [(float(x), float(y), float(z)) for x, y, z in VERTEX.findall(mesh)]


def _centre(mesh: str) -> tuple[str, float]:
    """The mesh recentred on its bounding box, and its height."""
    v = _verts(mesh)
    lo = [min(p[i] for p in v) for i in range(3)]
    hi = [max(p[i] for p in v) for i in range(3)]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    mesh = VERTEX.sub(lambda m: f'<vertex x="{float(m[1]) - c[0]:.7g}" y="{float(m[2]) - c[1]:.7g}" z="{float(m[3]) - c[2]:.7g}"', mesh)
    return mesh, hi[2] - lo[2]


def _same(a: list, b: list) -> bool:
    return len(a) == len(b) and all(abs(p - q) <= TOL for u, w in zip(a, b) for p, q in zip(u, w))


def _archive(prior: bytes, fresh_path: Path) -> Path:
    sha = hashlib.sha256(prior).hexdigest()[:8]
    arch = Path(fresh_path).parent / "printed" / f"{Path(fresh_path).stem}.{sha}.3mf"
    arch.parent.mkdir(exist_ok=True)
    arch.write_bytes(prior)
    return arch


def archive(prior: bytes, fresh_path: Path) -> str:
    """Keep the user's slicer project under ``printed/`` beside ``fresh_path``; returns what it did."""
    return f"previous project archived as {_archive(prior, fresh_path).name}"


def carry(prior: bytes | None, fresh_path: Path) -> str:
    """Fold ``prior`` (see ``read_prior``) into the freshly built ``fresh_path``; returns what it did."""
    if prior is None:
        return "no slicer settings to carry"
    fresh_path = Path(fresh_path)
    with zipfile.ZipFile(fresh_path) as z:
        fresh_model = z.read("3D/3dmodel.model").decode()
    new_mesh, height = _centre(MESH.search(fresh_model).group(0))

    zin = zipfile.ZipFile(BytesIO(prior))
    obj = next((n for n in zin.namelist() if n.startswith("3D/Objects/") and n.endswith(".model")), None)
    if obj is None:  # settings grafted onto a bare OpenSCAD 3mf: the mesh sits in 3dmodel.model, unplaced
        return _carry_flat(zin, prior, fresh_path, fresh_model)
    old_text = zin.read(obj).decode()
    if _same(_verts(MESH.search(old_text).group(0)), _verts(new_mesh)):
        fresh_path.write_bytes(prior)
        return "geometry unchanged: slicer project kept"

    arch = _archive(prior, fresh_path)

    def fix_item(m):
        t = m[2].split()
        if len(t) == 12:
            t[11] = f"{height / 2:.7g}"
        return m[1] + " ".join(t) + m[3]

    out = BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == obj:
                data = MESH.sub(lambda _: new_mesh, old_text, count=1).encode()
            elif info.filename == "3D/3dmodel.model":
                data = ITEM.sub(fix_item, data.decode()).encode()
            zout.writestr(info, data)
    fresh_path.write_bytes(out.getvalue())
    return f"geometry changed: settings carried, previous project archived as {arch.name}"


def _carry_flat(zin: zipfile.ZipFile, prior: bytes, fresh_path: Path, fresh_model: str) -> str:
    """``carry`` for a project whose one mesh is in ``3D/3dmodel.model``: both meshes share OpenSCAD's frame."""
    old_text = zin.read("3D/3dmodel.model").decode()
    old_mesh, fresh_mesh = MESH.search(old_text), MESH.search(fresh_model)
    if old_mesh is None:
        return f"slicer project has no mesh to graft onto: {archive(prior, fresh_path)}, settings not carried"
    if _same(_verts(old_mesh.group(0)), _verts(fresh_mesh.group(0))):
        fresh_path.write_bytes(prior)
        return "geometry unchanged: slicer project kept"
    arch = _archive(prior, fresh_path)
    out = BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == "3D/3dmodel.model":
                data = MESH.sub(lambda _: fresh_mesh.group(0), old_text, count=1).encode()
            zout.writestr(info, data)
    fresh_path.write_bytes(out.getvalue())
    return f"geometry changed: settings carried, previous project archived as {arch.name}"


STAMPS = (
    re.compile(r'(<metadata name="CreationDate"[^>]*>)[^<]*'),
    re.compile(r'(\bp:UUID=")[^"]*'),
)


def read_existing(path: Path) -> bytes | None:
    """The file's bytes before a build rewrites it, whatever it is; None if absent."""
    path = Path(path)
    return path.read_bytes() if path.exists() else None


def _unstamped(data: bytes) -> dict[str, bytes] | None:
    """Each member of a 3mf with the build's creation date and random UUIDs blanked; None if not a zip."""
    try:
        with zipfile.ZipFile(BytesIO(data)) as z:
            members = {n: z.read(n) for n in z.namelist()}
    except zipfile.BadZipFile:
        return None
    for name, body in members.items():
        if name.endswith(".model"):
            text = body.decode(errors="surrogateescape")
            for rx in STAMPS:
                text = rx.sub(r"\1", text)
            members[name] = text.encode(errors="surrogateescape")
    return members


FIXED_DATE = "1980-01-01T00:00:00Z"
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def normalize(path: Path) -> None:
    """Rewrite a freshly built 3mf so the same geometry always gives the same bytes.

    The creation date becomes a fixed one, each ``p:UUID`` is derived from the model's content, and the zip
    entries get a fixed time. A slicer project (it carries settings) is the user's and is left alone.
    """
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        if SETTINGS in z.namelist():
            return
        members = [(i, z.read(i.filename)) for i in z.infolist()]
    out = BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for info, body in members:
            if info.filename.endswith(".model"):
                text = body.decode(errors="surrogateescape")
                blank = STAMPS[1].sub(r"\1", STAMPS[0].sub(r"\g<1>" + FIXED_DATE, text))
                digest = hashlib.sha256(blank.encode(errors="surrogateescape")).hexdigest()
                n = iter(range(10**6))
                text = STAMPS[1].sub(lambda m: m[1] + str(uuid.uuid5(uuid.NAMESPACE_URL, f"{digest}/{next(n)}")), text)
                text = STAMPS[0].sub(r"\g<1>" + FIXED_DATE, text)
                body = text.encode(errors="surrogateescape")
            z.writestr(zipfile.ZipInfo(info.filename, FIXED_ZIP_TIME), body, zipfile.ZIP_DEFLATED)
    path.write_bytes(out.getvalue())


def keep_if_unchanged(old: bytes | None, path: Path) -> bool:
    """Settle a rebuilt 3mf: make it reproducible, then put ``old`` back if only stamps differed.

    OpenSCAD stamps every 3mf with the build time and fresh random UUIDs, so a rebuild of an unchanged model
    would otherwise show up as a modified file in git. ``old`` may predate ``normalize``; it is compared
    with its stamps blanked and kept byte for byte, so committed files change only when rebuilt for a reason.
    """
    path = Path(path)
    normalize(path)
    if old is None:
        return False
    a, b = _unstamped(old), _unstamped(path.read_bytes())
    if a is None or a != b:
        return False
    path.write_bytes(old)
    return True
