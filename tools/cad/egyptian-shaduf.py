"""Recreación paramétrica educativa del shaduf (cigoñal) egipcio.

Basada en la pintura mural de la tumba de Ipuy (TT217, Deir el-Medina, Dinastía XIX)
y proporciones etnográficas del valle del Nilo. Todas las medidas son interpretativas.
Unidades: milímetros (mm).
"""

import math
import sys
from pathlib import Path

from build123d import Align, Box, Cone, Cylinder, Pos, Rot, Sphere

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm, interpretativos) ---
POST_HEIGHT_MM = 1800.0
POST_SPACING_MM = 560.0
POST_RADIUS_MM = 58.0
PIVOT_Z_MM = 1660.0
BEAM_LENGTH_MM = 3400.0
BEAM_BACK_MM = 980.0            # brazo corto (contrapeso)
BEAM_RADIUS_MM = 34.0
BEAM_TILT_DEG = 16.0
ROPE_LENGTH_MM = 1120.0
BUCKET_HEIGHT_MM = 260.0
BUCKET_TOP_R_MM = 145.0
BUCKET_BOT_R_MM = 95.0

MUD_BRICK = (0.64, 0.52, 0.37, 1.0)
WOOD = (0.45, 0.30, 0.18, 1.0)
COUNTERWEIGHT_CLAY = (0.58, 0.43, 0.30, 1.0)
ROPE = (0.76, 0.67, 0.50, 1.0)
LEATHER_BUCKET = (0.40, 0.25, 0.14, 1.0)
WATER = (0.20, 0.47, 0.63, 0.85)
SOIL_UPPER = (0.56, 0.47, 0.34, 1.0)

named_parts = []

# Banco elevado de tierra + canal de agua inferior (hacia +X)
bank_block = Pos(-550, 0, -40) * Box(1850, 1200, 80)
named_parts.append(("banco_tierra", bank_block, SOIL_UPPER))

lower_bed = Pos(1450, 0, -140) * Box(2200, 1200, 80)
named_parts.append(("lecho_canal", lower_bed, SOIL_UPPER))

step_wall = Pos(380, 0, -90) * Box(80, 1200, 180)
named_parts.append(("talud_canal", step_wall, MUD_BRICK))

water_pool = Pos(1450, 0, -75) * Box(2120, 1140, 56)
named_parts.append(("agua_canal", water_pool, WATER))

# Dos postes verticales de madera / adobe reforzado
for side_idx, y_pos in enumerate((-POST_SPACING_MM / 2, POST_SPACING_MM / 2)):
    post = Pos(0, y_pos, POST_HEIGHT_MM / 2 - 4) * Cylinder(
        radius=POST_RADIUS_MM, height=POST_HEIGHT_MM, align=(Align.CENTER, Align.CENTER, Align.CENTER)
    )
    named_parts.append((f"poste_{side_idx}", post, MUD_BRICK))

# Travesaño-pivote horizontal
pivot_bar = Pos(0, 0, PIVOT_Z_MM) * Rot(90, 0, 0) * Cylinder(
    radius=30.0, height=POST_SPACING_MM + 240.0
)
named_parts.append(("travesano_pivote", pivot_bar, WOOD))

# Pértiga principal basculante (de -BEAM_BACK_MM a BEAM_LENGTH_MM - BEAM_BACK_MM)
beam_front = BEAM_LENGTH_MM - BEAM_BACK_MM
beam_mid_local = (beam_front - BEAM_BACK_MM) / 2
ang = math.radians(BEAM_TILT_DEG)

# El ángulo levanta el extremo frontal (+X) y baja el contrapeso (-X)
beam = (
    Pos(0, 0, PIVOT_Z_MM + BEAM_RADIUS_MM + 12)
    * Rot(0, -BEAM_TILT_DEG, 0)
    * Pos(beam_mid_local, 0, 0)
    * Rot(0, 90, 0)
    * Cylinder(radius=BEAM_RADIUS_MM, height=BEAM_LENGTH_MM)
)
named_parts.append(("pertiga_madera", beam, WOOD))

# Coordenadas globales de los extremos de la pértiga
z_piv = PIVOT_Z_MM + BEAM_RADIUS_MM + 12
back_x = -BEAM_BACK_MM * math.cos(ang)
back_z = z_piv - BEAM_BACK_MM * math.sin(ang)
front_x = beam_front * math.cos(ang)
front_z = z_piv + beam_front * math.sin(ang)

# Contrapeso de arcilla/barro endurecido en el extremo corto
cw = Pos(back_x, 0, back_z - 120) * Sphere(radius=165.0)
cw_lash = Pos(back_x, 0, back_z - 20) * Cylinder(radius=42.0, height=130.0)
named_parts.append(("contrapeso_barro", cw, COUNTERWEIGHT_CLAY))
named_parts.append(("amarre_contrapeso", cw_lash, ROPE))

# Cuerda / tirante vertical y cubo en el extremo largo
rope = Pos(front_x, 0, front_z - ROPE_LENGTH_MM / 2) * Cylinder(radius=8.5, height=ROPE_LENGTH_MM)
named_parts.append(("tirante_cuerda", rope, ROPE))

bucket_z = front_z - ROPE_LENGTH_MM - BUCKET_HEIGHT_MM / 2
bucket_outer = Pos(front_x, 0, bucket_z) * Cone(
    bottom_radius=BUCKET_BOT_R_MM, top_radius=BUCKET_TOP_R_MM, height=BUCKET_HEIGHT_MM
)
bucket_inner = Pos(front_x, 0, bucket_z + 18) * Cone(
    bottom_radius=BUCKET_BOT_R_MM - 12, top_radius=BUCKET_TOP_R_MM - 12, height=BUCKET_HEIGHT_MM
)
bucket = bucket_outer - bucket_inner
named_parts.append(("cubo_cuero_barro", bucket, LEATHER_BUCKET))

# Pequeña asa horizontal de cuerda sobre el cubo
handle_arch = Pos(front_x, 0, front_z - ROPE_LENGTH_MM - 10) * Rot(90, 0, 0) * Cylinder(
    radius=7.0, height=BUCKET_TOP_R_MM * 1.9
)
named_parts.append(("asa_cubo", handle_arch, ROPE))

result = export_model_and_poster(
    "egyptian-shaduf",
    named_parts,
    linear_deflection=2.0,
    angular_deflection=0.3,
    viewport_origin=(1.1, -1.7, 0.85),
)
