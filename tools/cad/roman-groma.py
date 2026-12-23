"""Recreación paramétrica educativa de la groma romana (Pompeya, s. I d.C.).

Basada en el esquema clásico de reconstrucción de Matteo Della Corte (1922).
NO es un escaneo ni replica cotas exactas pieza por pieza del inventario MANN.
Unidades: milímetros (mm).
"""

import sys
from pathlib import Path

from build123d import (
    Align,
    Box,
    Compound,
    Cone,
    Cylinder,
    Location,
    Pos,
    Rot,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm) ---
# Estimaciones de reconstrucción (literatura secundaria: Della Corte / Dilke / Lewis)
CROSS_ARM_LENGTH_MM = 450.0     # brazo desde el centro (envergadura total ~900 mm)
ROSTRUM_OFFSET_MM = 250.0       # brazo horizontal de desplazamiento (ancon)
# Parámetros interpretativos para visualización completa
STAFF_HEIGHT_MM = 1800.0        # mástil vertical de madera (aprox. altura ocular)
STAFF_RADIUS_MM = 20.0
IRON_SHOE_HEIGHT_MM = 170.0     # regatón cónico de hierro en la base
ARM_WIDTH_MM = 24.0
ARM_HEIGHT_MM = 24.0
CORD_RADIUS_MM = 1.8
CORD_LENGTH_MM = 420.0
CENTER_CORD_LENGTH_MM = 1350.0
PLUMB_RADIUS_MM = 16.0
PLUMB_HEIGHT_MM = 56.0
CROSS_Z_MM = STAFF_HEIGHT_MM + 45.0

# Paleta de materiales (RGBA 0..1)
WOOD = (0.46, 0.31, 0.19, 1.0)
IRON = (0.28, 0.27, 0.28, 1.0)
BRONZE = (0.68, 0.50, 0.25, 1.0)
CORD = (0.76, 0.68, 0.52, 1.0)
GROUND = (0.62, 0.55, 0.44, 1.0)

named_parts = []

# Base circular neutra de suelo (para asiento visual)
base_disc = Pos(0, 0, -14) * Cylinder(radius=260, height=28)
named_parts.append(("base_terreno", base_disc, GROUND))

# Regatón cónico de hierro (clavado parcialmente en la base)
iron_shoe = Pos(0, 0, IRON_SHOE_HEIGHT_MM / 2 - 4) * Cone(
    bottom_radius=4.0, top_radius=STAFF_RADIUS_MM + 2.5, height=IRON_SHOE_HEIGHT_MM
)
named_parts.append(("regaton_hierro", iron_shoe, IRON))

# Bastón vertical (ferramentum) de madera
staff = Pos(0, 0, IRON_SHOE_HEIGHT_MM - 10 + (STAFF_HEIGHT_MM - IRON_SHOE_HEIGHT_MM) / 2) * Cylinder(
    radius=STAFF_RADIUS_MM, height=STAFF_HEIGHT_MM - IRON_SHOE_HEIGHT_MM + 10
)
named_parts.append(("baston_madera", staff, WOOD))

# Collar superior de bronce del pivote
top_collar = Pos(0, 0, STAFF_HEIGHT_MM - 20) * Cylinder(radius=STAFF_RADIUS_MM + 7.5, height=70)
named_parts.append(("collar_pivote_bronce", top_collar, BRONZE))

# Brazo horizontal excéntrico (ancon / rostrum)
rostrum = Pos(ROSTRUM_OFFSET_MM / 2, 0, STAFF_HEIGHT_MM) * Box(
    ROSTRUM_OFFSET_MM + 20, ARM_WIDTH_MM + 6, ARM_HEIGHT_MM + 6
)
named_parts.append(("ancon_bronce", rostrum, BRONZE))

# Casquillo / espiga vertical donde gira la cruz (stella)
cross_x = ROSTRUM_OFFSET_MM
pivot_pin = Pos(cross_x, 0, CROSS_Z_MM - 22) * Cylinder(radius=14.0, height=96.0)
named_parts.append(("eje_cruz_bronce", pivot_pin, BRONZE))

# Cruz de 4 brazos iguales (stella) revestida en hierro
arm_x = Pos(cross_x, 0, CROSS_Z_MM) * Box(CROSS_ARM_LENGTH_MM * 2, ARM_WIDTH_MM, ARM_HEIGHT_MM)
arm_y = Pos(cross_x, 0, CROSS_Z_MM) * Box(ARM_WIDTH_MM, CROSS_ARM_LENGTH_MM * 2, ARM_HEIGHT_MM)
named_parts.append(("brazo_x_hierro", arm_x, IRON))
named_parts.append(("brazo_y_hierro", arm_y, IRON))

# Refuerzo central de bronce (escuadras)
hub_plate = Pos(cross_x, 0, CROSS_Z_MM) * Box(110, 110, ARM_HEIGHT_MM + 8)
named_parts.append(("escuadra_central_bronce", hub_plate, BRONZE))

# Terminales de bronce y 4 plomadas colgantes (perpendicula)
arm_tips = [
    (cross_x + CROSS_ARM_LENGTH_MM - 10, 0),
    (cross_x - CROSS_ARM_LENGTH_MM + 10, 0),
    (cross_x, CROSS_ARM_LENGTH_MM - 10),
    (cross_x, -CROSS_ARM_LENGTH_MM + 10),
]
for idx, (tx, ty) in enumerate(arm_tips):
    cap = Pos(tx, ty, CROSS_Z_MM) * Box(30, 30, ARM_HEIGHT_MM + 6)
    named_parts.append((f"puntera_{idx}_bronce", cap, BRONZE))
    cord_top_z = CROSS_Z_MM - ARM_HEIGHT_MM / 2
    cord = Pos(tx, ty, cord_top_z - CORD_LENGTH_MM / 2) * Cylinder(
        radius=CORD_RADIUS_MM, height=CORD_LENGTH_MM
    )
    named_parts.append((f"cuerda_{idx}", cord, CORD))
    plumb_z = cord_top_z - CORD_LENGTH_MM - PLUMB_HEIGHT_MM / 2
    plumb = Pos(tx, ty, plumb_z) * Cone(
        bottom_radius=1.5, top_radius=PLUMB_RADIUS_MM, height=PLUMB_HEIGHT_MM
    )
    named_parts.append((f"plomada_{idx}_bronce", plumb, BRONZE))

# Plomada central (umbilicus soli)
c_top = CROSS_Z_MM - 65
center_cord = Pos(cross_x, 0, c_top - CENTER_CORD_LENGTH_MM / 2) * Cylinder(
    radius=CORD_RADIUS_MM, height=CENTER_CORD_LENGTH_MM
)
named_parts.append(("cuerda_central", center_cord, CORD))
center_plumb = Pos(cross_x, 0, c_top - CENTER_CORD_LENGTH_MM - PLUMB_HEIGHT_MM / 2) * Cone(
    bottom_radius=1.5, top_radius=PLUMB_RADIUS_MM * 0.9, height=PLUMB_HEIGHT_MM
)
named_parts.append(("plomada_central_bronce", center_plumb, BRONZE))

# Estaca/hito bajo la plomada central (referencia de suelo)
stake = Pos(cross_x, 0, 22) * Cylinder(radius=14, height=44)
named_parts.append(("hito_suelo", stake, BRONZE))
# Conectar hito y base con pequeña losa para que no quede pieza flotante
runner = Pos(cross_x / 2, 0, -14) * Box(cross_x + 120, 120, 28)
named_parts.append(("plataforma_suelo", runner, GROUND))

result = export_model_and_poster(
    "roman-groma",
    named_parts,
    linear_deflection=0.8,
    angular_deflection=0.2,
    viewport_origin=(1.6, -1.5, 0.8),
)
