"""Utilidades compartidas de exportación GLB (con colores PBR) y póster SVG
para las recreaciones paramétricas Build123d del museo."""

from __future__ import annotations

import json
import os
import struct
from pathlib import Path
from typing import Iterable, Tuple

from build123d import Compound, ExportSVG, LineType, Shape, Unit, export_gltf

REPO_ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = REPO_ROOT / "models" / "tools"
POSTERS_DIR = REPO_ROOT / "assets" / "img" / "tools"


def _glb_has_distinct_colors(glb_path: Path) -> bool:
    """Comprueba que el chunk JSON del GLB tenga materiales con colores distintos."""
    try:
        data = glb_path.read_bytes()
        if len(data) < 20 or data[:4] != b"glTF":
            return False
        chunk_len = struct.unpack_from("<I", data, 12)[0]
        chunk_type = data[16:20]
        if chunk_type != b"JSON":
            return False
        gltf = json.loads(data[20 : 20 + chunk_len].decode("utf-8"))
        mats = gltf.get("materials", [])
        colors = set()
        for mat in mats:
            pbr = mat.get("pbrMetallicRoughness", {})
            c = pbr.get("baseColorFactor")
            if c:
                colors.add(tuple(round(float(x), 3) for x in c[:3]))
        return len(colors) >= 2
    except Exception:
        return False


def _export_colored_glb_trimesh(
    named_parts: Iterable[Tuple[str, Shape, Tuple[float, float, float, float]]],
    glb_path: Path,
    tolerance: float = 1.5,
    angular_tolerance: float = 0.25,
) -> None:
    """Fallback que tesela cada sólido y exporta un GLB con materiales PBR."""
    import numpy as np
    import trimesh
    from trimesh.visual.material import PBRMaterial

    scene = trimesh.Scene()
    for idx, (name, shape, rgba) in enumerate(named_parts):
        verts, faces = shape.tessellate(tolerance, angular_tolerance)
        if not verts or not faces:
            continue
        v_arr = np.array([[v.X, v.Y, v.Z] for v in verts], dtype=np.float64) * 0.001
        f_arr = np.array(faces, dtype=np.int64)
        # Convert Z-up (CAD) -> Y-up (glTF/model-viewer)
        v_yup = np.column_stack([v_arr[:, 0], v_arr[:, 2], -v_arr[:, 1]])
        mesh = trimesh.Trimesh(vertices=v_yup, faces=f_arr, process=False)
        rgba_u8 = [int(round(max(0.0, min(1.0, c)) * 255)) for c in rgba]
        mat = PBRMaterial(
            name=f"mat_{name}_{idx}",
            baseColorFactor=rgba_u8,
            metallicFactor=0.05,
            roughnessFactor=0.72,
        )
        mesh.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(mesh, node_name=f"{name}_{idx}", geom_name=f"{name}_{idx}")

    glb_path.write_bytes(scene.export(file_type="glb"))


def export_model_and_poster(
    model_id: str,
    named_parts: list[tuple[str, Shape, tuple[float, float, float, float]]],
    linear_deflection: float = 1.2,
    angular_deflection: float = 0.25,
    viewport_origin: tuple[float, float, float] = (1.8, -1.6, 1.35),
) -> Compound:
    """Asigna colores, exporta GLB (<= 3 MB) y genera póster SVG isométrico."""
    from build123d import Color

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    POSTERS_DIR.mkdir(parents=True, exist_ok=True)

    children = []
    for name, shape, rgba in named_parts:
        shape.label = name
        shape.color = Color(rgba[0], rgba[1], rgba[2], rgba[3])
        children.append(shape)

    assembly = Compound(label=model_id, children=children)

    glb_path = MODELS_DIR / f"{model_id}.glb"
    svg_path = POSTERS_DIR / f"{model_id}.svg"

    # Primero intentamos exportación nativa de Build123d
    try:
        export_gltf(
            assembly,
            str(glb_path),
            unit=Unit.M,
            binary=True,
            linear_deflection=linear_deflection,
            angular_deflection=angular_deflection,
        )
    except Exception:
        pass

    # Si no existe, pesa > 3 MB o pierde colores PBR, usamos trimesh con colores explícitos
    needs_fallback = (
        not glb_path.exists()
        or glb_path.stat().st_size == 0
        or glb_path.stat().st_size > 3 * 1024 * 1024
        or (len({tuple(round(c, 2) for c in p[2][:3]) for p in named_parts}) >= 2 and not _glb_has_distinct_colors(glb_path))
    )
    if needs_fallback:
        tol = max(linear_deflection, 1.5)
        ang = max(angular_deflection, 0.25)
        _export_colored_glb_trimesh(named_parts, glb_path, tolerance=tol, angular_tolerance=ang)
        if glb_path.stat().st_size > 3 * 1024 * 1024:
            _export_colored_glb_trimesh(named_parts, glb_path, tolerance=tol * 2.5, angular_tolerance=0.4)

    # Póster SVG: proyección isométrica de aristas visibles
    bb = assembly.bounding_box()
    cx, cy, cz = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, (bb.min.Z + bb.max.Z) / 2
    span = max(bb.size.X, bb.size.Y, bb.size.Z, 1.0)
    origin = (
        cx + viewport_origin[0] * span,
        cy + viewport_origin[1] * span,
        cz + viewport_origin[2] * span,
    )
    visible, hidden = assembly.project_to_viewport(
        origin,
        viewport_up=(0, 0, 1),
        look_at=(cx, cy, cz),
    )

    all_edges = visible + hidden
    xs = [e.bounding_box().min.X for e in all_edges] + [e.bounding_box().max.X for e in all_edges]
    ys = [e.bounding_box().min.Y for e in all_edges] + [e.bounding_box().max.Y for e in all_edges]
    max_extent = max(max(xs) - min(xs), max(ys) - min(ys), 1.0)
    scale = 260.0 / max_extent

    exporter = ExportSVG(scale=scale, margin=24)
    exporter.add_layer("hidden", line_color=(0.55, 0.50, 0.44), line_weight=0.55, line_type=LineType.DASHED)
    exporter.add_layer("visible", line_color=(0.227, 0.192, 0.157), line_weight=1.15)
    # No saturamos el SVG si hay demasiadas aristas ocultas
    if len(hidden) <= 600:
        exporter.add_shape(hidden, layer="hidden")
    exporter.add_shape(visible, layer="visible")
    exporter.write(str(svg_path))

    # Limpieza de fondo si hiciera falta: ExportSVG deja fondo transparente por defecto
    glb_kb = glb_path.stat().st_size / 1024.0
    svg_kb = svg_path.stat().st_size / 1024.0
    print(f"[EXPORT OK] {model_id}: GLB={glb_kb:.1f} KB (colors={_glb_has_distinct_colors(glb_path)}), SVG={svg_kb:.1f} KB")
    return assembly
