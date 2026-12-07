"""Read a 3MF's printable objects as placed on the plate: name, mesh in bed coordinates, per-object Orca settings.

Handles a bare OpenSCAD or ``shop plate`` 3MF (meshes inline in ``3D/3dmodel.model``) and an Orca export
(components pointing into ``3D/Objects/*.model``, names and per-object overrides in ``Metadata/model_settings.config``).
Standard library XML only: trimesh's 3MF loader wants lxml, which the shop does not carry.
"""

from __future__ import annotations

import json
import posixpath
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
PROD = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"
ROOT_MODEL = "3D/3dmodel.model"
SETTINGS = "Metadata/project_settings.config"
MODEL_SETTINGS = "Metadata/model_settings.config"


@dataclass
class Placed:
    name: str
    mesh: object                                   # trimesh.Trimesh, in bed coordinates
    settings: dict = field(default_factory=dict)   # per-object Orca overrides, e.g. {"brim_type": "outer_only"}


def _matrix(s: str | None) -> np.ndarray:
    """A 3MF transform (row-major 4x3, row vectors) as a 4x4 for column vectors."""
    m = np.eye(4)
    if s:
        v = [float(x) for x in s.split()]
        m[:3, :3] = np.array(v[:9]).reshape(3, 3).T
        m[:3, 3] = v[9:12]
    return m


def _mesh(obj) -> tuple[np.ndarray, np.ndarray] | None:
    mesh = obj.find(f"{CORE}mesh")
    if mesh is None:
        return None
    v = np.array([[float(e.get(k)) for k in "xyz"] for e in mesh.iter(f"{CORE}vertex")]).reshape(-1, 3)
    f = np.array([[int(e.get(k)) for k in ("v1", "v2", "v3")] for e in mesh.iter(f"{CORE}triangle")]).reshape(-1, 3)
    return v, f


def read_settings(z: zipfile.ZipFile) -> dict:
    return json.loads(z.read(SETTINGS)) if SETTINGS in z.namelist() else {}


def _object_meta(z: zipfile.ZipFile) -> dict[str, dict[str, str]]:
    """Object id -> its object-level metadata in Orca's model_settings.config (name and any overrides)."""
    if MODEL_SETTINGS not in z.namelist():
        return {}
    out = {}
    for o in ET.fromstring(z.read(MODEL_SETTINGS)).iter("object"):
        out[o.get("id")] = {m.get("key"): m.get("value") for m in o.findall("metadata")}
    return out


def objects(path: Path | str) -> list[Placed]:
    import trimesh

    with zipfile.ZipFile(path) as z:
        files: dict[str, dict[str, ET.Element]] = {}

        def objs(name: str) -> dict[str, ET.Element]:
            if name not in files:
                root = ET.fromstring(z.read(name))
                files[name] = {o.get("id"): o for o in root.iter(f"{CORE}object")}
            return files[name]

        def gather(name: str, oid: str, tf: np.ndarray, vs: list, fs: list) -> None:
            obj = objs(name)[oid]
            m = _mesh(obj)
            if m is not None:
                v, f = m
                fs.append(f + sum(len(x) for x in vs))
                vs.append((np.c_[v, np.ones(len(v))] @ tf.T)[:, :3])
            for c in obj.iter(f"{CORE}component"):
                sub = c.get(f"{PROD}path")
                sub = posixpath.normpath(sub.lstrip("/")) if sub else name
                gather(sub, c.get("objectid"), tf @ _matrix(c.get("transform")), vs, fs)

        meta = _object_meta(z)
        root = ET.fromstring(z.read(ROOT_MODEL))
        objs(ROOT_MODEL)
        out = []
        for item in root.iter(f"{CORE}item"):
            if item.get("printable") == "0":
                continue
            oid = item.get("objectid")
            vs, fs = [], []
            gather(ROOT_MODEL, oid, _matrix(item.get("transform")), vs, fs)
            if not vs:
                continue
            m = meta.get(oid, {})
            name = m.get("name") or files[ROOT_MODEL][oid].get("name") or f"object {oid}"
            settings = {k: v for k, v in m.items() if k not in ("name", "extruder")}
            mesh = trimesh.Trimesh(np.vstack(vs), np.vstack(fs), process=False)
            mesh.merge_vertices()  # a file that repeats vertices per face would otherwise split into one body per triangle
            out.append(Placed(name, mesh, settings))
        return out
