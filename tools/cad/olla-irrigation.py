"""Recreación paramétrica educativa de una olla de riego enterrada (China Han).

Ilustra la técnica descrita en el Fan Shengzhi shu (s. I a.C., conservada en citas
del Qimin yaoshu): vasija porosa sin esmaltar enterrada hasta el cuello, tapa y
cuatro plántulas alrededor, en corte de suelo vertical hecho por revolución parcial
(180°) para evitar artefactos booleanos.
Unidades: milímetros (mm).
"""

import math
import sys
from pathlib import Path

from build123d import (
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Compound,
    Cylinder,
    Line,
    Plane,
    Polygon,
    Pos,
    Rot,
    Sphere,
    Spline,
    make_face,
    revolve,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm, interpretativos) ---
POT_HEIGHT_MM = 300.0
POT_MAX_RADIUS_MM = 122.0
POT_WALL_MM = 15.0
NECK_RADIUS_MM = 52.0
SOIL_W_MM = 620.0
SOIL_D_MM = 240.0
SOIL_H_MM = 350.0
WATER_TOP_LOCAL_MM = 225.0

TERRACOTTA = (0.71, 0.36, 0.22, 1.0)
TERRACOTTA_DARK = (0.58, 0.28, 0.17, 1.0)
SOIL_DRY = (0.49, 0.37, 0.26, 1.0)
SOIL_MOIST = (0.31, 0.22, 0.15, 1.0)
WATER = (0.20, 0.49, 0.65, 0.85)
PLANT_GREEN = (0.29, 0.49, 0.25, 1.0)

pot_z_offset = SOIL_H_MM - POT_HEIGHT_MM + 24.0

# Mitad trasera (+Y) lograda con revolution_arc=180° (de 0° a 180° en torno a Z)
outer_pts = [
    (0.0, 0.0),
    (66.0, 0.0),
    (112.0, 70.0),
    (POT_MAX_RADIUS_MM, 155.0),
    (96.0, 232.0),
    (NECK_RADIUS_MM, 272.0),
    (NECK_RADIUS_MM + 14.0, POT_HEIGHT_MM),
]
inner_pts = [
    (NECK_RADIUS_MM - 2.0, POT_HEIGHT_MM),
    (NECK_RADIUS_MM - POT_WALL_MM, 270.0),
    (96.0 - POT_WALL_MM, 228.0),
    (POT_MAX_RADIUS_MM - POT_WALL_MM, 155.0),
    (112.0 - POT_WALL_MM, 74.0),
    (56.0, POT_WALL_MM),
    (0.0, POT_WALL_MM),
]

with BuildPart() as bp_pot:
    with BuildSketch(Plane.XZ):
        with BuildLine():
            Line((0.0, 0.0), outer_pts[1])
            Spline(*outer_pts[1:])
            Line(outer_pts[-1], inner_pts[0])
            Spline(*inner_pts[:-1])
            Line(inner_pts[-2], inner_pts[-1])
            Line(inner_pts[-1], (0.0, 0.0))
        make_face()
    revolve(axis=Axis.Z, revolution_arc=180.0)
pot_half = Pos(0, 0, pot_z_offset) * bp_pot.part

# Tapa cerámica (media tapa en corte + pomo)
with BuildPart() as bp_lid:
    with BuildSketch(Plane.XZ):
        Polygon(
            (0.0, 0.0),
            (NECK_RADIUS_MM + 20, 0.0),
            (NECK_RADIUS_MM + 20, 18.0),
            (18.0, 18.0),
            (14.0, 34.0),
            (0.0, 34.0),
            align=None,
        )
    revolve(axis=Axis.Z, revolution_arc=180.0)
lid_half = Pos(0, 0, pot_z_offset + POT_HEIGHT_MM + 1.0) * bp_lid.part

# Agua interior (media revolución simple ajustada al interior)
w_pts = [
    (0.0, POT_WALL_MM + 1.0),
    (55.0, POT_WALL_MM + 1.0),
    (95.0, 76.0),
    (POT_MAX_RADIUS_MM - POT_WALL_MM - 2.0, 155.0),
    (83.0, WATER_TOP_LOCAL_MM),
    (0.0, WATER_TOP_LOCAL_MM),
]
with BuildPart() as bp_water:
    with BuildSketch(Plane.XZ):
        Polygon(*w_pts, align=None)
    revolve(axis=Axis.Z, revolution_arc=180.0)
water_half = Pos(0, 0, pot_z_offset) * bp_water.part

# Zona húmeda de suelo alrededor de la olla (anillo exterior troncocónico limpio, 180°)
moist_pts = [
    (0.0, 26.0),
    (185.0, 26.0),
    (215.0, 175.0),
    (190.0, SOIL_H_MM - 0.5),
    (NECK_RADIUS_MM + 8.0, SOIL_H_MM - 0.5),
    (POT_MAX_RADIUS_MM + 3.0, pot_z_offset + 155.0),
    (68.0, pot_z_offset),
    (0.0, pot_z_offset),
]
with BuildPart() as bp_moist:
    with BuildSketch(Plane.XZ):
        Polygon(*moist_pts, align=None)
    revolve(axis=Axis.Z, revolution_arc=180.0)
moist_half = Pos(0, 0.4, 0) * bp_moist.part

# Bloque de suelo seco trasero (solo por detrás y lados, sin solape frontal con zona húmeda)
dry_back = Pos(0, SOIL_D_MM / 2 + 12, SOIL_H_MM / 2) * Box(SOIL_W_MM, SOIL_D_MM - 24, SOIL_H_MM)
dry_floor = Pos(0, SOIL_D_MM / 2, 13.0) * Box(SOIL_W_MM, SOIL_D_MM, 26.0)
dry_left = Pos(-255, SOIL_D_MM / 2, SOIL_H_MM / 2) * Box(110, SOIL_D_MM, SOIL_H_MM)
dry_right = Pos(255, SOIL_D_MM / 2, SOIL_H_MM / 2) * Box(110, SOIL_D_MM, SOIL_H_MM)
dry_soil = dry_back + dry_floor + dry_left + dry_right

# Cuatro plántulas alrededor de la olla (mitad trasera visible)
plant_parts = []
for p_idx, ang_deg in enumerate([26, 70, 110, 154]):
    ang = math.radians(ang_deg)
    px = 198.0 * math.cos(ang)
    py = 135.0 * math.sin(ang)
    stem = Pos(px, py, SOIL_H_MM + 45) * Cylinder(radius=5.5, height=90.0)
    plant_parts.append(stem)
    for l_ang in (-38, 38):
        leaf = (
            Pos(px + 20 * math.cos(math.radians(ang_deg + l_ang)), py + 20 * math.sin(math.radians(ang_deg + l_ang)), SOIL_H_MM + 86)
            * Rot(15, 18, ang_deg + l_ang)
            * Box(38, 18, 5.0)
        )
        plant_parts.append(leaf)

named_parts = [
    ("suelo_seco", dry_soil, SOIL_DRY),
    ("zona_humeda", moist_half, SOIL_MOIST),
    ("olla_terracota", pot_half, TERRACOTTA),
    ("tapa_ceramica", lid_half, TERRACOTTA_DARK),
    ("agua_interior", water_half, WATER),
    ("plantulas_4", Compound(children=plant_parts), PLANT_GREEN),
]

result = export_model_and_poster(
    "olla-irrigation",
    named_parts,
    linear_deflection=2.0,
    angular_deflection=0.38,
    viewport_origin=(0.55, -2.0, 0.95),
)
