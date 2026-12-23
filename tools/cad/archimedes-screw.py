"""Recreación paramétrica educativa del tornillo de Arquímedes (cochlea).

Basada en Vitruvio (De architectura X.6) y restos mineros romanos de Huelva
(Sotiel Coronada, ~3,6 m × ~0,48 m reportados en literatura secundaria).
Representa un corte longitudinal (ventana) en la carcasa para mostrar las hélices.
Unidades: milímetros (mm).
"""

import math
import sys
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Cylinder,
    Face,
    Helix,
    Locations,
    Mode,
    Plane,
    Pos,
    Rectangle,
    Rot,
    Wire,
    sweep,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _export_helpers import export_model_and_poster

# --- Parámetros con nombre (mm) ---
SCREW_LENGTH_MM = 2800.0        # orientativo (Sotiel Coronada ~3600 mm en lit. sec.)
OUTER_RADIUS_MM = 220.0         # Ø 440 mm (vs. ~480 mm reportado)
CORE_RADIUS_MM = 68.0
SHELL_THICKNESS_MM = 22.0
INNER_RADIUS_MM = OUTER_RADIUS_MM - SHELL_THICKNESS_MM
BLADE_THICKNESS_MM = 16.0
NUM_HELICES = 4                 # interpretativo (Vitruvio prescribe 8 canales)
HELIX_PITCH_MM = 1400.0         # paso axial por vuelta completa
TILT_DEG = 30.0                 # rango medio entre óptimo moderno (~22-30°) y Vitruvio (36,9°)
AXLE_EXT_MM = 180.0

WOOD_CORE = (0.48, 0.34, 0.21, 1.0)
WOOD_SHELL = (0.37, 0.25, 0.16, 1.0)
WOOD_BLADE = (0.64, 0.49, 0.31, 1.0)
IRON = (0.28, 0.27, 0.29, 1.0)
SUPPORT_WOOD = (0.31, 0.22, 0.14, 1.0)
WATER = (0.20, 0.46, 0.62, 0.85)
GROUND = (0.60, 0.54, 0.44, 1.0)

tilt = Rot(0, -TILT_DEG, 0)

def place_on_axis(shape):
    # Localmente el tornillo va a lo largo de +Z desde 0 hasta SCREW_LENGTH_MM.
    # Lo rotamos para que quede inclinado desde x=0 (abajo) hacia +X,+Z (arriba).
    return Pos(180, 0, OUTER_RADIUS_MM + 160) * Rot(0, 90 - TILT_DEG, 0) * shape

named_parts = []

# Núcleo cilíndrico central
core = Cylinder(radius=CORE_RADIUS_MM, height=SCREW_LENGTH_MM, align=(Align.CENTER, Align.CENTER, Align.MIN))
named_parts.append(("nucleo_madera", place_on_axis(core), WOOD_CORE))

# Ejes / gorrones metálicos de giro en ambos extremos
lower_axle = Pos(0, 0, -AXLE_EXT_MM) * Cylinder(
    radius=24.0, height=AXLE_EXT_MM + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
upper_axle = Pos(0, 0, SCREW_LENGTH_MM - 40) * Cylinder(
    radius=24.0, height=AXLE_EXT_MM + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
named_parts.append(("gorrón_inferior", place_on_axis(lower_axle), IRON))
named_parts.append(("gorrón_superior", place_on_axis(upper_axle), IRON))

# Hélices interiores (4 canales helicoidales tipo espiral)
blade_radial = INNER_RADIUS_MM - CORE_RADIUS_MM + 4.0
for i in range(NUM_HELICES):
    angle_deg = i * (360.0 / NUM_HELICES)
    h_path = Helix(
        pitch=HELIX_PITCH_MM,
        height=SCREW_LENGTH_MM - 20,
        radius=CORE_RADIUS_MM,
        center=(0, 0, 10),
        direction=(0, 0, 1),
    )
    h_path = Rot(0, 0, angle_deg) * h_path
    with BuildPart() as bp_blade:
        p0 = h_path @ 0
        # Perfil radial rectangular en el origen de la hélice
        angle_rad = math.radians(angle_deg)
        ux, uy = math.cos(angle_rad), math.sin(angle_rad)
        plane = Plane(origin=(p0.X, p0.Y, p0.Z), x_dir=(ux, uy, 0), z_dir=(0, 0, 1))
        with BuildSketch(plane):
            with Locations((blade_radial / 2 - 4, 0)):
                Rectangle(blade_radial, BLADE_THICKNESS_MM)
        sweep(path=h_path, is_frenet=True)
    named_parts.append((f"helice_{i}", place_on_axis(bp_blade.part), WOOD_BLADE))

# Carcasa exterior con ventana longitudinal para ver las hélices
with BuildPart() as bp_shell:
    Cylinder(radius=OUTER_RADIUS_MM, height=SCREW_LENGTH_MM, align=(Align.CENTER, Align.CENTER, Align.MIN))
    Cylinder(
        radius=INNER_RADIUS_MM,
        height=SCREW_LENGTH_MM + 4,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
        mode=Mode.SUBTRACT,
    )
# Cortar ventana frontal (-Y) fuera del bloque BuildPart para mantener anillos en los extremos
shell_part = bp_shell.part - (
    Pos(0, -OUTER_RADIUS_MM * 0.78, SCREW_LENGTH_MM / 2) * Box(
        OUTER_RADIUS_MM * 2.2, OUTER_RADIUS_MM * 1.5, SCREW_LENGTH_MM - 320
    )
)
named_parts.append(("carcasa_cortada", place_on_axis(shell_part), WOOD_SHELL))

# Aros metálicos de refuerzo (en los extremos intactos)
for idx, z_pos in enumerate([70.0, SCREW_LENGTH_MM - 70.0]):
    with BuildPart() as bp_hoop:
        Cylinder(radius=OUTER_RADIUS_MM + 6, height=34, align=(Align.CENTER, Align.CENTER, Align.CENTER))
        Cylinder(radius=OUTER_RADIUS_MM - 1, height=40, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)
    named_parts.append((f"aro_hierro_{idx}", place_on_axis(Pos(0, 0, z_pos) * bp_hoop.part), IRON))

# Manivela didáctica en el extremo superior
crank_arm = Pos(0, 0, SCREW_LENGTH_MM + AXLE_EXT_MM - 10) * Pos(0, 120, 0) * Box(26, 260, 22)
crank_handle = Pos(0, 240, SCREW_LENGTH_MM + AXLE_EXT_MM + 65) * Cylinder(radius=18, height=130)
named_parts.append(("brazo_manivela", place_on_axis(crank_arm), IRON))
named_parts.append(("empunadura_manivela", place_on_axis(crank_handle), WOOD_BLADE))

# Cálculo de posiciones de los gorrones en coordenadas globales para caballetes
ang = math.radians(90 - TILT_DEG)
def axis_pt(s):
    return (180.0 + s * math.sin(ang), 0.0, OUTER_RADIUS_MM + 160 + s * math.cos(ang))

p_low = axis_pt(-AXLE_EXT_MM * 0.55)
p_high = axis_pt(SCREW_LENGTH_MM + AXLE_EXT_MM * 0.55)

# Caballetes de soporte de madera en ambos extremos
for label, (sx, sy, sz) in [("inferior", p_low), ("superior", p_high)]:
    post_h = sz + 18
    for side in (-1, 1):
        leg = Pos(sx, side * 140, (post_h - 40) / 2) * Rot(side * 8, 0, 0) * Box(58, 58, post_h + 20)
        named_parts.append((f"soporte_{label}_{side}", leg, SUPPORT_WOOD))
    cross = Pos(sx, 0, sz - 28) * Box(78, 360, 56)
    named_parts.append((f"travesano_{label}", cross, SUPPORT_WOOD))

# Base y canal inferior de agua (cubre todo el alcance longitudinal)
base_min_x = p_low[0] - 280
base_max_x = p_high[0] + 340
span_x = base_max_x - base_min_x
mid_x = (base_min_x + base_max_x) / 2
base = Pos(mid_x, 0, -20) * Box(span_x, 760, 40)
named_parts.append(("base_terreno", base, GROUND))

sump = Pos(p_low[0] + 190, 0, 35) * Box(560, 480, 70)
named_parts.append(("estanque_agua", sump, WATER))

result = export_model_and_poster(
    "archimedes-screw",
    named_parts,
    linear_deflection=2.0,
    angular_deflection=0.32,
    viewport_origin=(1.1, -1.7, 0.9),
)
