"""Recreación paramétrica educativa de un metate trípode y mano maya.

Inspirada en contextos domésticos de Joya de Cerén (El Salvador, c. 600-671 d.C.).
Todas las medidas son proporciones regionales interpretativas, no de una pieza
única catalogada.
Unidades: milímetros (mm).
"""

import sys
from pathlib import Path

from build123d import (
    Align,
    Box,
    BuildPart,
    BuildSketch,
    Cone,
    Cylinder,
    Locations,
    Mode,
    Pos,
    RectangleRounded,
    Rot,
    extrude,
    fillet,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm, interpretativos) ---
SLAB_LENGTH_MM = 500.0
SLAB_WIDTH_MM = 340.0
SLAB_THICKNESS_MM = 52.0
FRONT_LEG_H_MM = 78.0           # dos patas frontales más cortas
BACK_LEG_H_MM = 122.0           # pata trasera única más alta -> inclinación ergonómica
LEG_TOP_R_MM = 40.0
LEG_BOT_R_MM = 29.0
MANO_LENGTH_MM = 360.0
MANO_RADIUS_MM = 31.0
TILT_DEG = 5.0

BASALT_DARK = (0.31, 0.30, 0.29, 1.0)
BASALT_LIGHT = (0.43, 0.41, 0.39, 1.0)
CORN_TRACE = (0.86, 0.77, 0.48, 1.0)
GROUND = (0.64, 0.56, 0.45, 1.0)

named_parts = []

# Losa ligeramente inclinada hacia +X (lado frontal de la persona que muele)
with BuildPart() as bp_slab:
    with BuildSketch():
        RectangleRounded(SLAB_LENGTH_MM, SLAB_WIDTH_MM, radius=42.0)
    extrude(amount=SLAB_THICKNESS_MM)

# Sustraer cilindro horizontal grande para crear suave batea cóncava
bp_slab_part = bp_slab.part - (
    Pos(0, 0, SLAB_THICKNESS_MM + 492.0)
    * Rot(0, 90, 0)
    * Cylinder(radius=510.0, height=SLAB_LENGTH_MM + 40, align=(Align.CENTER, Align.CENTER, Align.CENTER))
)
# Rotamos la losa 5° para dar pendiente natural de molienda
slab_placed = Pos(0, 0, 106.0) * Rot(0, TILT_DEG, 0) * bp_slab_part
named_parts.append(("losa_metate_basalto", slab_placed, BASALT_DARK))

# Tres patas troncocónicas (dos frontales bajas en +X, una trasera alta en -X)
leg_front_l = Pos(172, -108, FRONT_LEG_H_MM / 2 + 2) * Cone(
    bottom_radius=LEG_BOT_R_MM, top_radius=LEG_TOP_R_MM, height=FRONT_LEG_H_MM + 22
)
leg_front_r = Pos(172, 108, FRONT_LEG_H_MM / 2 + 2) * Cone(
    bottom_radius=LEG_BOT_R_MM, top_radius=LEG_TOP_R_MM, height=FRONT_LEG_H_MM + 22
)
leg_back = Pos(-178, 0, BACK_LEG_H_MM / 2 + 2) * Cone(
    bottom_radius=LEG_BOT_R_MM + 3, top_radius=LEG_TOP_R_MM + 5, height=BACK_LEG_H_MM + 22
)
named_parts.append(("pata_frontal_izq", leg_front_l, BASALT_DARK))
named_parts.append(("pata_frontal_der", leg_front_r, BASALT_DARK))
named_parts.append(("pata_trasera", leg_back, BASALT_DARK))

# Mano cilíndrica fusiforme descansando transversalmente sobre la losa
mano = (
    Pos(28, 0, 106.0 + SLAB_THICKNESS_MM + MANO_RADIUS_MM - 18.5)
    * Rot(0, TILT_DEG, 0)
    * Rot(90, 0, 0)
    * Cylinder(radius=MANO_RADIUS_MM, height=MANO_LENGTH_MM)
)
named_parts.append(("mano_basalto", mano, BASALT_LIGHT))

# Pequeño disco plano de masa de maíz (ilustrativo del uso cotidiano)
masa = (
    Pos(125, 0, 106.0 + SLAB_THICKNESS_MM - 20.0)
    * Rot(0, TILT_DEG, 0)
    * Cylinder(radius=52.0, height=10.0)
)
named_parts.append(("masa_maiz_ilustrativa", masa, CORN_TRACE))

# Base neutra de apoyo
base = Pos(0, 0, -10) * Box(660, 480, 20)
named_parts.append(("base_terreno", base, GROUND))

result = export_model_and_poster(
    "maya-metate",
    named_parts,
    linear_deflection=0.8,
    angular_deflection=0.22,
    viewport_origin=(1.4, -1.6, 1.15),
)
