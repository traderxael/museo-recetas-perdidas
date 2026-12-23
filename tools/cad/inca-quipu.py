"""Recreación paramétrica ilustrativa de un quipu (khipu) inca.

AVISO: Los valores codificados en los nudos de este modelo son TOTALMENTE
ILUSTRATIVOS (secuencia didáctica decimal en centenas, decenas y unidades).
NO transcriben ningún quipu arqueológico concreto de museo.
Unidades: milímetros (mm).
"""

import math
import sys
from pathlib import Path

from build123d import Compound, Cylinder, Pos, Rot, Torus

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm, ilustrativos) ---
MAIN_CORD_LEN_MM = 540.0
MAIN_CORD_R_MM = 6.5
PENDANT_R_MM = 3.8
SUB_R_MM = 2.8
NUM_PENDANTS = 16
BAR_Z_MM = 440.0

# Paleta de fibras de algodón y camélido (RGBA)
COLOR_MAIN = (0.42, 0.30, 0.21, 1.0)
COLOR_COTTON = (0.86, 0.80, 0.68, 1.0)
COLOR_OCHRE = (0.72, 0.50, 0.25, 1.0)
COLOR_TERRACOTTA = (0.58, 0.26, 0.21, 1.0)
COLOR_INDIGO = (0.24, 0.34, 0.48, 1.0)
COLOR_KNOT = (0.28, 0.19, 0.14, 1.0)
COLOR_BAR = (0.34, 0.27, 0.21, 1.0)

GROUP_COLORS = [COLOR_COTTON, COLOR_OCHRE, COLOR_TERRACOTTA, COLOR_INDIGO]

# Valores numéricos puramente didácticos (centenas, decenas, unidades)
SAMPLE_VALUES = [
    (1, 2, 3), (0, 4, 1), (0, 1, 5), (1, 0, 2),
    (2, 1, 0), (0, 3, 4), (0, 2, 1), (1, 1, 2),
    (0, 5, 3), (0, 2, 0), (1, 3, 1), (0, 4, 2),
    (0, 1, 4), (2, 0, 1), (0, 3, 2), (1, 2, 0),
]

named_parts = []

# Barra neutra de exhibición (no es parte del artefacto original; sirve de soporte vertical)
bar = Pos(0, 0, BAR_Z_MM + 12) * Rot(0, 90, 0) * Cylinder(radius=7.5, height=MAIN_CORD_LEN_MM + 80)
named_parts.append(("barra_soporte", bar, COLOR_BAR))

# Cuerda principal
main_cord = Pos(0, 0, BAR_Z_MM) * Rot(0, 90, 0) * Cylinder(radius=MAIN_CORD_R_MM, height=MAIN_CORD_LEN_MM)
named_parts.append(("cuerda_principal", main_cord, COLOR_MAIN))

# Agrupamos colgantes por color para reducir el número de materiales/mallas GLB
cords_by_color = [[], [], [], []]
knot_shapes = []
sub_shapes = []

x_start = -MAIN_CORD_LEN_MM / 2 + 40
usable_span = MAIN_CORD_LEN_MM - 80

for i in range(NUM_PENDANTS):
    group_idx = i // 4
    group_gap = group_idx * 10.0
    x = x_start + i * ((usable_span - 30.0) / (NUM_PENDANTS - 1)) + group_gap
    length = 290.0 + (i % 3) * 32.0
    # Cuerda colgante
    p_cord = Pos(x, 0, BAR_Z_MM - length / 2) * Cylinder(radius=PENDANT_R_MM, height=length)
    cords_by_color[group_idx].append(p_cord)
    # Amarre superior en cuerda principal
    knot_shapes.append(Pos(x, 0, BAR_Z_MM) * Rot(0, 90, 0) * Cylinder(radius=MAIN_CORD_R_MM + 2.8, height=7.5))

    # Tres bandas posicionales decimales: centenas, decenas, unidades
    hundreds, tens, ones = SAMPLE_VALUES[i]
    for band_z, count in [(BAR_Z_MM - 80, hundreds), (BAR_Z_MM - 165, tens), (BAR_Z_MM - 250, ones)]:
        for k in range(count):
            kz = band_z - k * 10.0
            knot_shapes.append(Pos(x, 0, kz) * Cylinder(radius=PENDANT_R_MM + 3.2, height=6.5))

    # Algunas cuerdas subsidiarias ilustrativas
    if i in (1, 5, 10, 13):
        sub_len = 135.0
        sub_start_z = BAR_Z_MM - 115.0
        sub_cord = (
            Pos(x + 8.0, -7.0, sub_start_z - sub_len / 2)
            * Rot(10, 10, 0)
            * Cylinder(radius=SUB_R_MM, height=sub_len)
        )
        sub_shapes.append(sub_cord)
        knot_shapes.append(Pos(x + 12.0, -10.0, sub_start_z - 80) * Cylinder(radius=SUB_R_MM + 2.6, height=6.0))

for g_idx, shapes in enumerate(cords_by_color):
    named_parts.append((f"colgantes_grupo_{g_idx}", Compound(children=shapes), GROUP_COLORS[g_idx]))

named_parts.append(("cuerdas_subsidiarias", Compound(children=sub_shapes), COLOR_OCHRE))
named_parts.append(("nudos_decimales", Compound(children=knot_shapes), COLOR_KNOT))

result = export_model_and_poster(
    "inca-quipu",
    named_parts,
    linear_deflection=1.5,
    angular_deflection=0.45,
    viewport_origin=(0.55, -2.0, 0.35),
)
