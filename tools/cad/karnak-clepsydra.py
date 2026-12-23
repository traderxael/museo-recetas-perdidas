"""Recreación paramétrica educativa de la clepsidra de Karnak (JE 37525).

Basada en las medidas externas/internas reportadas para el reloj de salida de
Amenhotep III (c. 1391-1353 a.C.) en calcita, con corte sectorial (100°) hecho
mediante revolución parcial limpia (260°) para visualizar las paredes inclinadas
(~70°), el orificio inferior y las 12 columnas de marcas mensuales interiores
(esquemáticas).
Unidades: milímetros (mm).
"""

import math
import sys
from pathlib import Path

from build123d import (
    Align,
    Axis,
    BuildPart,
    BuildSketch,
    Compound,
    Cylinder,
    Plane,
    Polygon,
    Pos,
    Rot,
    Sphere,
    revolve,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm) ---
EXT_HEIGHT_MM = 345.0
EXT_TOP_RADIUS_MM = 230.0       # Ø 460 mm
EXT_BOT_RADIUS_MM = 130.0       # Ø 260 mm
INT_HEIGHT_MM = 306.0
INT_TOP_RADIUS_MM = 222.0       # Ø 444 mm
INT_BOT_RADIUS_MM = 115.0       # Ø 230 mm
BASE_THICKNESS_MM = EXT_HEIGHT_MM - INT_HEIGHT_MM  # 39 mm

# Parámetros interpretativos para visualización
DRAIN_HOLE_RADIUS_MM = 5.0
REV_ARC_DEG = 260.0
START_ROT_DEG = -40.0
NUM_MONTH_COLS = 12
MARKS_PER_COL = 10

CALCITE = (0.87, 0.80, 0.67, 1.0)
CALCITE_BAND = (0.76, 0.66, 0.50, 1.0)
MARK_DARK = (0.36, 0.28, 0.20, 1.0)
WATER = (0.20, 0.49, 0.64, 0.82)
PEDESTAL = (0.50, 0.44, 0.37, 1.0)

profile_pts = [
    (0.0, 0.0),
    (EXT_BOT_RADIUS_MM, 0.0),
    (EXT_TOP_RADIUS_MM, EXT_HEIGHT_MM),
    (INT_TOP_RADIUS_MM, EXT_HEIGHT_MM),
    (INT_BOT_RADIUS_MM, BASE_THICKNESS_MM),
    (0.0, BASE_THICKNESS_MM),
]
with BuildPart() as bp_vessel:
    with BuildSketch(Plane.XZ):
        Polygon(*profile_pts, align=None)
    revolve(axis=Axis.Z, revolution_arc=REV_ARC_DEG)

vessel = Rot(0, 0, START_ROT_DEG) * bp_vessel.part

drain_hole = Pos(0, EXT_BOT_RADIUS_MM * 0.55, BASE_THICKNESS_MM + 8.0) * Rot(90, 0, 0) * Cylinder(
    radius=DRAIN_HOLE_RADIUS_MM, height=EXT_BOT_RADIUS_MM, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
vessel = vessel - drain_hole

named_parts = [("vaso_calcita", vessel, CALCITE)]

for b_idx, z_frac in enumerate([0.22, 0.52, 0.80]):
    z_band = z_frac * EXT_HEIGHT_MM
    r_at_z = EXT_BOT_RADIUS_MM + z_frac * (EXT_TOP_RADIUS_MM - EXT_BOT_RADIUS_MM)
    band_pts = [
        (r_at_z - 1.5, z_band - 3.5),
        (r_at_z + 2.5, z_band - 3.5),
        (r_at_z + 2.5, z_band + 3.5),
        (r_at_z - 1.5, z_band + 3.5),
    ]
    with BuildPart() as bp_band:
        with BuildSketch(Plane.XZ):
            Polygon(*band_pts, align=None)
        revolve(axis=Axis.Z, revolution_arc=REV_ARC_DEG)
    named_parts.append((f"registro_exterior_{b_idx}", Rot(0, 0, START_ROT_DEG) * bp_band.part, CALCITE_BAND))

marks = []
for col in range(NUM_MONTH_COLS):
    theta_deg = col * (360.0 / NUM_MONTH_COLS)
    rel = (theta_deg - START_ROT_DEG) % 360.0
    if rel < 8.0 or rel > REV_ARC_DEG - 8.0:
        continue
    theta = math.radians(theta_deg)
    season_scale = 0.78 + 0.16 * math.cos(theta - math.pi / 2)
    for row in range(MARKS_PER_COL):
        frac = (row + 0.8) / (MARKS_PER_COL + 0.5) * season_scale
        z = BASE_THICKNESS_MM + frac * INT_HEIGHT_MM
        r = INT_BOT_RADIUS_MM + frac * (INT_TOP_RADIUS_MM - INT_BOT_RADIUS_MM) - 1.2
        mx, my = r * math.cos(theta), r * math.sin(theta)
        marks.append(Pos(mx, my, z) * Rot(0, 0, theta_deg) * Rot(0, 90, 0) * Cylinder(radius=4.5, height=4.0))
named_parts.append(("marcas_mensuales_12_columnas", Compound(children=marks), MARK_DARK))

water_frac = 0.56
water_h = water_frac * INT_HEIGHT_MM
water_r_top = INT_BOT_RADIUS_MM + water_frac * (INT_TOP_RADIUS_MM - INT_BOT_RADIUS_MM) - 1.5
w_pts = [
    (0.0, BASE_THICKNESS_MM + 0.8),
    (INT_BOT_RADIUS_MM - 1.5, BASE_THICKNESS_MM + 0.8),
    (water_r_top, BASE_THICKNESS_MM + water_h),
    (0.0, BASE_THICKNESS_MM + water_h),
]
with BuildPart() as bp_water:
    with BuildSketch(Plane.XZ):
        Polygon(*w_pts, align=None)
    revolve(axis=Axis.Z, revolution_arc=REV_ARC_DEG)
named_parts.append(("agua_interior", Rot(0, 0, START_ROT_DEG) * bp_water.part, WATER))

ped = Pos(0, 0, -14) * Cylinder(radius=EXT_BOT_RADIUS_MM + 45, height=28)
named_parts.append(("base_piedra", ped, PEDESTAL))

result = export_model_and_poster(
    "karnak-clepsydra",
    named_parts,
    linear_deflection=2.0,
    angular_deflection=0.45,
    viewport_origin=(0.45, -1.9, 1.15),
)
