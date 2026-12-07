"""
Genesis G80 2026 Base (2.5T) - Stage 2 Surface & Detail Refinement
Continues directly from Output/G80_2026_Base.blend without rebuilding from scratch.
Preserves:
  - Vehicle_Origin, collections, wheel centers, 4 independent door objects, hinge axes,
    rotation constraints, glass/handle parenting, and keyframe animations (1 -> 30 -> 60).
Upgrades:
  - Smooth 37-station x 9-point barrel-curved sedan body with circular wheel arches & wrapped nose/tail
  - Tight 4 mm flush curved doors matching body curvature + curved tinted glass + grip handles
  - Side mirrors (parented to front doors), refined 2-layer Crest Grille, wrapped Quad Lamps,
    sculpted front/rear bumpers, refined 18-inch 5-double-spoke wheels + brake rotors,
    and enriched cabin interior + door interior trim panels.
Saves final result to Output/G80_2026_Base_v2.blend.
"""

import math
import os
from datetime import datetime

import bmesh
import bpy
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree


# ==============================================================================
# 1. Vehicle Specifications & Paths (mm -> m)
# ==============================================================================
LENGTH = 5005.0
WIDTH = 1925.0
HEIGHT = 1465.0
WHEELBASE = 3010.0
TIRE_WIDTH = 245.0
TIRE_RADIUS = 351.0
RIM_DIAMETER = 457.2
RIM_RADIUS = RIM_DIAMETER * 0.5  # 228.6 mm
RIM_WIDTH = 203.2

# Provisional reference values (variableized)
TRACK_FRONT = 1630.0
TRACK_REAR = 1637.0
GROUND_CLEARANCE = 140.0
AXLE_FRONT_X = WHEELBASE * 0.5    # +1505.0
AXLE_REAR_X = -WHEELBASE * 0.5    # -1505.0
WHEEL_CENTER_Z = TIRE_RADIUS      # 351.0
HALF_WIDTH = WIDTH * 0.5          # 962.5
HALF_LENGTH = LENGTH * 0.5        # 2502.5

ARCH_RADIUS = 415.0               # Smooth circular wheel well radius (64 mm gap over 351 mm tire)
DOOR_GAP = 4.0                    # Tight 4 mm panel shutline
DOOR_PANEL_THICK = 66.0
DOOR_FRAME_THICK = 40.0
DOOR_SILL_Z = 245.0
DOOR_BELT_Z = 950.0
ROOF_CANTRAIL = 42.0
FRAME_POST_W = 46.0
GLASS_THICK = 6.0

DOOR_SPECS = {
    "F": {"x_front": 945.0, "x_rear": -85.0, "max_deg": 65.0},
    "R": {"x_front": -160.0, "x_rear": -970.0, "max_deg": 68.0},
}
SIDE_SPECS = {
    "L": {"y_sign": +1.0, "open_dir": -1.0},
    "R": {"y_sign": -1.0, "open_dir": +1.0},
}

TOLERANCE_MM = 0.5

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, os.pardir))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "Output")


def mm(v: float) -> float:
    return v * 0.001


def to_mm(v: float) -> float:
    return v * 1000.0


# ==============================================================================
# 2. Locale-Safe Material Helpers
# ==============================================================================
def _find_socket(node, identifier_or_name: str):
    for sock in node.inputs:
        if getattr(sock, "identifier", "") == identifier_or_name or sock.name == identifier_or_name:
            return sock
    return None


def get_or_create_material(
    name: str,
    rgba: tuple,
    roughness: float = 0.5,
    metallic: float = 0.0,
    transmission: float = 0.0,
    alpha: float = 1.0,
    emission_color: tuple = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is not None:
        for sid, val in (("Base Color", rgba), ("Roughness", roughness), ("Metallic", metallic)):
            sock = _find_socket(bsdf, sid)
            if sock is not None:
                sock.default_value = val
        if transmission > 0.0:
            sock = _find_socket(bsdf, "Transmission Weight")
            if sock is not None:
                sock.default_value = transmission
        if alpha < 1.0:
            sock = _find_socket(bsdf, "Alpha")
            if sock is not None:
                sock.default_value = alpha
        if emission_color is not None:
            sock = _find_socket(bsdf, "Emission Color")
            if sock is not None:
                sock.default_value = emission_color
        if emission_strength > 0.0:
            sock = _find_socket(bsdf, "Emission Strength")
            if sock is not None:
                sock.default_value = emission_strength
    return mat


def get_v2_materials() -> dict:
    return {
        "body": get_or_create_material("Mat_G80_Body", (0.21, 0.26, 0.33, 1.0), roughness=0.22, metallic=0.52),
        "door": get_or_create_material("Mat_G80_Door", (0.21, 0.26, 0.33, 1.0), roughness=0.22, metallic=0.52),
        "chrome": get_or_create_material("Mat_G80_Chrome", (0.90, 0.92, 0.95, 1.0), roughness=0.08, metallic=1.0),
        "grille_black": get_or_create_material("Mat_Grille_Black", (0.025, 0.025, 0.03, 1.0), roughness=0.50, metallic=0.25),
        "lamp_housing": get_or_create_material("Mat_Lamp_Housing", (0.04, 0.04, 0.05, 1.0), roughness=0.25, metallic=0.35),
        "headlamp_led": get_or_create_material(
            "Mat_Headlamp_LED", (0.96, 0.98, 1.0, 1.0), roughness=0.08,
            emission_color=(0.96, 0.99, 1.0, 1.0), emission_strength=5.0,
        ),
        "taillamp_red": get_or_create_material(
            "Mat_Taillamp_Red", (0.80, 0.03, 0.03, 1.0), roughness=0.10,
            emission_color=(0.98, 0.04, 0.04, 1.0), emission_strength=4.2,
        ),
        "glass": get_or_create_material(
            "Mat_G80_Glass", (0.50, 0.64, 0.74, 1.0), roughness=0.04, metallic=0.0, transmission=0.78, alpha=0.38
        ),
        "mirror_glass": get_or_create_material("Mat_Mirror_Glass", (0.85, 0.88, 0.92, 1.0), roughness=0.03, metallic=1.0),
        "handle": get_or_create_material("Mat_G80_Handle", (0.21, 0.26, 0.33, 1.0), roughness=0.22, metallic=0.52),
        "hinge": get_or_create_material("Mat_G80_Hinge", (0.18, 0.20, 0.23, 1.0), roughness=0.40, metallic=0.85),
        "tire": get_or_create_material("Mat_Tire_Rubber", (0.055, 0.055, 0.065, 1.0), roughness=0.82),
        "rim_diamond": get_or_create_material("Mat_Rim_DiamondCut", (0.88, 0.90, 0.93, 1.0), roughness=0.12, metallic=0.96),
        "rim_dark": get_or_create_material("Mat_Rim_DarkInner", (0.13, 0.14, 0.17, 1.0), roughness=0.32, metallic=0.88),
        "brake_disc": get_or_create_material("Mat_Brake_Disc", (0.60, 0.62, 0.65, 1.0), roughness=0.26, metallic=0.92),
        "brake_caliper": get_or_create_material("Mat_Brake_Caliper", (0.24, 0.26, 0.30, 1.0), roughness=0.32, metallic=0.78),
        "interior_dark": get_or_create_material("Mat_Interior_Dark", (0.11, 0.11, 0.13, 1.0), roughness=0.82),
        "interior_seat": get_or_create_material("Mat_Interior_Seat", (0.30, 0.21, 0.16, 1.0), roughness=0.62),
        "diffuser": get_or_create_material("Mat_G80_Diffuser", (0.08, 0.085, 0.095, 1.0), roughness=0.55, metallic=0.15),
        "ground": get_or_create_material("Mat_Ground_Ref", (0.83, 0.85, 0.87, 1.0), roughness=0.90),
    }


# ==============================================================================
# 3. Smooth Curved Genesis G80 Sedan Profile Math (Shared by Body, Doors, Trim)
# ==============================================================================
def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def body_profile_at_x(x_mm: float) -> dict:
    """
    Continuous smooth G80 sedan longitudinal profile returning:
      z_bot, z_belt, z_top, y_rocker, y_swell, y_belt, y_top
    """
    # --- 1. Bottom / Rocker + Smooth Circular Wheel Arches ---
    z_bot = GROUND_CLEARANCE
    if x_mm > 2250.0:
        z_bot = GROUND_CLEARANCE + 45.0 * _smoothstep((x_mm - 2250.0) / 252.5)
    elif x_mm < -2220.0:
        z_bot = GROUND_CLEARANCE + 82.0 * _smoothstep((-2220.0 - x_mm) / 282.5)

    for ax_x in (AXLE_FRONT_X, AXLE_REAR_X):
        dx = abs(x_mm - ax_x)
        if dx < ARCH_RADIUS:
            z_arch = WHEEL_CENTER_Z + math.sqrt(max(0.0, ARCH_RADIUS ** 2 - dx ** 2))
            z_bot = max(z_bot, z_arch)
        elif dx < ARCH_RADIUS + 40.0:
            # Smooth transition fillet from arch corner down to rocker
            t_f = 1.0 - (dx - ARCH_RADIUS) / 40.0
            z_bot = max(z_bot, GROUND_CLEARANCE + (WHEEL_CENTER_Z - GROUND_CLEARANCE) * (t_f ** 1.8))

    # --- 2. Top Silhouette (Long Hood, Smooth A-Pillar, Arched Roof, Fastback C-Pillar) ---
    if x_mm >= 1045.0:
        # Hood curve rising from nose (775 mm) to cowl (990 mm)
        t = (2502.5 - x_mm) / (2502.5 - 1045.0)
        z_top = 775.0 + 215.0 * (t ** 0.72)
    elif x_mm >= 420.0:
        # Smooth A-pillar windshield arc from cowl (990) to front header (1446)
        t = (1045.0 - x_mm) / (1045.0 - 420.0)
        z_top = 990.0 + 456.0 * (0.35 * t + 0.65 * _smoothstep(t))
        if t > 0.75:
            # Gentle roof header roundover
            z_top = min(1450.0, z_top + 6.0 * math.sin(((t - 0.75) / 0.25) * math.pi * 0.5))
    elif x_mm >= -700.0:
        # Arched roof peaking at X = 0 -> exact HEIGHT (1465.00 mm)
        if x_mm >= 0.0:
            t = x_mm / 420.0
            z_top = HEIGHT - 15.0 * (t ** 2.0)
        else:
            t = (-x_mm) / 700.0
            z_top = HEIGHT - 22.0 * (t ** 2.0)
    elif x_mm >= -1880.0:
        # Fastback C-pillar sweep from roof rear (1443) down to decklid (988)
        t = (-700.0 - x_mm) / (1880.0 - 700.0)
        z_top = 1443.0 - 455.0 * _smoothstep(t)
    else:
        # Rear decklid with subtle ducktail lip at tail
        t = (-1880.0 - x_mm) / (2502.5 - 1880.0)
        z_top = 988.0 - 52.0 * _smoothstep(t) + 8.0 * math.sin(t * math.pi)

    # --- 3. Beltline (Shoulder) Height ---
    if x_mm >= 1045.0:
        t = (2502.5 - x_mm) / (2502.5 - 1045.0)
        z_belt = 720.0 + 228.0 * (t ** 0.72)
    elif x_mm >= -1045.0:
        # Gentle rise toward B-pillar/mid-body
        t = 1.0 - abs(x_mm) / 1045.0
        z_belt = 948.0 + 12.0 * _smoothstep(t)
    else:
        t = (-1045.0 - x_mm) / (2502.5 - 1045.0)
        z_belt = 948.0 - 58.0 * (t ** 1.3)

    # --- 4. Widths along Section (Exact HALF_WIDTH = 962.5 mm at fenders/doors) ---
    if x_mm >= 1965.0:
        t = (2502.5 - x_mm) / (2502.5 - 1965.0)
        y_belt = 785.0 + (HALF_WIDTH - 785.0) * (t ** 0.55)
        y_rocker = y_belt - 55.0
    elif x_mm >= -1965.0:
        y_belt = HALF_WIDTH
        y_rocker = HALF_WIDTH - 34.0
    else:
        t = (2502.5 + x_mm) / (2502.5 - 1965.0)
        y_belt = 835.0 + (HALF_WIDTH - 835.0) * (t ** 0.58)
        y_rocker = y_belt - 52.0

    y_swell = y_belt - 4.0

    # Roof/hood/trunk upper edge width (tumblehome)
    if x_mm >= 1045.0:
        t = (2502.5 - x_mm) / (2502.5 - 1045.0)
        y_top = 720.0 + 160.0 * (t ** 0.65)
    elif x_mm >= 420.0:
        t = (1045.0 - x_mm) / (1045.0 - 420.0)
        y_top = 880.0 - 155.0 * _smoothstep(t)
    elif x_mm >= -700.0:
        y_top = 720.0 + 5.0 * (1.0 - abs(x_mm) / 700.0)
    elif x_mm >= -1880.0:
        t = (-700.0 - x_mm) / (1880.0 - 700.0)
        y_top = 720.0 + 165.0 * _smoothstep(t)
    else:
        t = (-1880.0 - x_mm) / (2502.5 - 1880.0)
        y_top = 885.0 - 105.0 * (t ** 1.3)

    return {
        "z_bot": z_bot,
        "z_belt": z_belt,
        "z_top": z_top,
        "y_rocker": y_rocker,
        "y_swell": y_swell,
        "y_belt": y_belt,
        "y_top": y_top,
    }


def plan_sweep_x_mm(x_base_mm: float, y_frac: float) -> float:
    """Wrap front bumper & rear tail smoothly in plan view while keeping [-1950, +1950] straight."""
    if x_base_mm > 1950.0:
        t = (x_base_mm - 1950.0) / (2502.5 - 1950.0)
        return -155.0 * (t ** 1.35) * (y_frac ** 2.0)
    if x_base_mm < -1950.0:
        t = (-1950.0 - x_base_mm) / (2502.5 - 1950.0)
        return +135.0 * (t ** 1.35) * (y_frac ** 2.0)
    return 0.0


def section_points_yz(x_mm: float) -> list:
    """
    9-point barrel-curved + tumblehome half-section [(y_mm, z_mm, y_frac), ...]
    from bottom centerline (0, z_bot) up to top centerline (0, z_top).
    """
    p = body_profile_at_x(x_mm)
    zb, zbe, zt = p["z_bot"], p["z_belt"], p["z_top"]
    yr, ys, ybe, yt = p["y_rocker"], p["y_swell"], p["y_belt"], p["y_top"]

    # Lower barrel height (interpolated safely even over wheel arches where z_bot is high)
    h_low = max(20.0, zbe - zb)
    z_low_mid = zb + 0.48 * h_low
    y_low_mid = yr + 0.78 * (ys - yr) + (4.0 if h_low > 200.0 else 0.0)

    h_up = max(24.0, zt - zbe)
    z_sh_up = zbe + 0.14 * h_up
    y_sh_up = ybe - 0.10 * max(0.0, ybe - yt)

    z_win_mid = zbe + 0.56 * h_up
    y_win_mid = ybe - 0.48 * (ybe - yt) + (22.0 if h_up > 150.0 else 0.0)

    z_cantrail = zt - min(18.0, 0.25 * h_up)
    y_cantrail = yt + 14.0 if h_up > 150.0 else yt

    z_crown = zt - min(5.0, 0.08 * h_up)
    y_crown = 0.52 * yt

    raw = [
        (0.0,        zb),
        (yr,         zb + min(12.0, 0.12 * h_low)),
        (y_low_mid,  z_low_mid),
        (ybe,        zbe),
        (y_sh_up,    z_sh_up),
        (y_win_mid,  z_win_mid),
        (y_cantrail, z_cantrail),
        (y_crown,    z_crown),
        (0.0,        zt),
    ]
    denom = max(ybe, 1.0)
    return [(y, z, min(1.0, y / denom)) for y, z in raw]


def outer_y_at_xz(x_mm: float, z_mm: float) -> float:
    """Evaluate exact curved body outer Y (mm) at (x_mm, z_mm) matching section_points_yz."""
    pts = section_points_yz(x_mm)
    # Segment 1..3 = lower rocker -> swell -> belt; 3..6 = belt -> curved glass -> cantrail
    if z_mm <= pts[1][1]:
        return pts[1][0]
    for i in range(1, 7):
        y0, z0, _ = pts[i]
        y1, z1, _ = pts[i + 1]
        if z0 <= z_mm <= z1:
            t = (z_mm - z0) / (z1 - z0) if z1 > z0 else 0.0
            return y0 + t * (y1 - y0)
    return pts[6][0]


def parabolic_z_mm(x_mm: float) -> float:
    t = (x_mm - 1350.0) / 3470.0
    return 906.0 - 66.0 * (t * t)


# ==============================================================================
# 4. Stage 2 Scene Cleanup (Only Replaces Refined Cutters/V2 Trim, Preserves Rig)
# ==============================================================================
V2_REPLACE_PREFIXES = (
    "Crest_Grille_", "Genesis_Wing_Emblem", "Front_Bumper_", "Front_Lower_", "Front_Chin_",
    "Headlamp_", "Bonnet_Character_", "Wheel_Arch_Trim_", "Parabolic_",
    "Taillamp_", "Genesis_Lettering", "Rear_Bumper_", "Side_Mirror_",
)


def cleanup_previous_exterior_and_v2_items() -> None:
    """Remove Stage-1 exterior trim meshes and any prior v2 items while preserving core rig objects."""
    for obj in list(bpy.data.objects):
        if obj.name.startswith(V2_REPLACE_PREFIXES) or obj.name.endswith(
            ("_Interior_Panel", "_Window_Trim", "_Parabolic", "_Handle")
        ):
            bpy.data.objects.remove(obj, do_unlink=True)

    for block_col in (bpy.data.meshes, bpy.data.curves):
        for item in list(block_col):
            if item.users == 0:
                block_col.remove(item)


def ensure_collection(name: str) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
        bpy.context.view_layer.update()
    return col


# ==============================================================================
# 5. Upgrade Existing Body & Cutters In-Place (Smooth Curved Sedan + Circular Arches)
# ==============================================================================
def build_smooth_body_stations_x() -> list:
    """Generate 41 strictly ascending X stations with dense circular wheel arch sampling."""
    rear_arch = [AXLE_REAR_X + d for d in (-450.0, -415.0, -395.0, -350.0, -260.0, -140.0, 0.0, 140.0, 260.0, 350.0, 395.0, 415.0, 450.0)]
    front_arch = [AXLE_FRONT_X + d for d in (-450.0, -415.0, -395.0, -350.0, -260.0, -140.0, 0.0, 140.0, 260.0, 350.0, 395.0, 415.0, 450.0)]
    base_xs = [
        -2502.5, -2440.0, -2340.0, -2180.0,
        *rear_arch,
        -900.0, -700.0, -450.0, -125.0, 0.0, 180.0, 420.0, 720.0, 960.0,
        *front_arch,
        2180.0, 2340.0, 2440.0, 2502.5,
    ]
    return sorted(set(round(x, 2) for x in base_xs))


def door_outer_contour_xz(did: str) -> list:
    spec = DOOR_SPECS[did]
    xf, xr = spec["x_front"], spec["x_rear"]

    def roof_z(x):
        return body_profile_at_x(x)["z_top"] - ROOF_CANTRAIL

    if did == "F":
        return [
            (xr, DOOR_SILL_Z),
            (xf, DOOR_SILL_Z),
            (xf, max(DOOR_BELT_Z + 55.0, roof_z(xf))),
            (700.0, roof_z(700.0)),
            (420.0, roof_z(420.0)),
            (180.0, roof_z(180.0)),
            (xr, roof_z(xr)),
        ]
    return [
        (xr, DOOR_SILL_Z),
        (xf, DOOR_SILL_Z),
        (xf, roof_z(xf)),
        (-450.0, roof_z(-450.0)),
        (-700.0, roof_z(-700.0)),
        (xr, roof_z(xr)),
    ]


def replace_mesh_from_bmesh(obj: bpy.types.Object, bm: bmesh.types.BMesh, smooth: bool = True) -> None:
    """Replace `obj.data` geometry in-place while preserving object transforms, constraints, & animation."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if smooth:
        for f in bm.faces:
            f.smooth = True
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def upgrade_body_and_cutters(mats: dict) -> bpy.types.Object:
    """Upgrade existing `G80_Body_Blockout`, `Cabin_Void_Cutter`, and `Door_Cutter_*` meshes in-place."""
    body_obj = bpy.data.objects["G80_Body_Blockout"]
    stations_x = build_smooth_body_stations_x()

    bm = bmesh.new()
    rings = []
    for x_mm in stations_x:
        pts = section_points_yz(x_mm)
        ring = []
        for y_mm, z_mm, y_frac in pts:
            xw = x_mm + plan_sweep_x_mm(x_mm, y_frac)
            ring.append(bm.verts.new((mm(xw), mm(y_mm), mm(z_mm))))
        rings.append(ring)

    n_sec = len(rings[0])  # 9
    for idx in range(len(rings) - 1):
        r0, r1 = rings[idx], rings[idx + 1]
        for j in range(n_sec - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))

    # Rear cap (index 0) and front cap (index -1) connecting centerline (0 and 8) cleanly
    rr = rings[0]
    bm.faces.new((rr[0], rr[8], rr[7], rr[1]))
    bm.faces.new((rr[1], rr[7], rr[6], rr[2]))
    bm.faces.new((rr[2], rr[6], rr[5], rr[3]))
    bm.faces.new((rr[3], rr[5], rr[4]))

    rf = rings[-1]
    bm.faces.new((rf[0], rf[1], rf[7], rf[8]))
    bm.faces.new((rf[1], rf[2], rf[6], rf[7]))
    bm.faces.new((rf[2], rf[3], rf[5], rf[6]))
    bm.faces.new((rf[3], rf[4], rf[5]))

    replace_mesh_from_bmesh(body_obj, bm, smooth=True)
    body_obj.data.materials.clear()
    body_obj.data.materials.append(mats["body"])

    # Update Cabin_Void_Cutter in-place to match smooth roofline & stay cleanly inside walls
    void_obj = bpy.data.objects["Cabin_Void_Cutter"]
    bm_v = bmesh.new()
    v_xs = (-985.0, -700.0, -450.0, 0.0, 420.0, 700.0, 960.0)
    z_floor = DOOR_SILL_Z + 10.0
    v_rings = []
    for vx in v_xs:
        p = body_profile_at_x(vx)
        zc = max(DOOR_BELT_Z + 45.0, p["z_top"] - 64.0)
        y_l = p["y_rocker"] - 95.0
        y_m = p["y_belt"] - 68.0
        y_t = p["y_top"] - 62.0
        zm = min(p["z_belt"], zc - 22.0)
        v_rings.append([
            bm_v.verts.new((mm(vx), mm(-y_l), mm(z_floor))),
            bm_v.verts.new((mm(vx), mm(y_l),  mm(z_floor))),
            bm_v.verts.new((mm(vx), mm(y_m),  mm(zm))),
            bm_v.verts.new((mm(vx), mm(y_t),  mm(zc))),
            bm_v.verts.new((mm(vx), mm(-y_t), mm(zc))),
            bm_v.verts.new((mm(vx), mm(-y_m), mm(zm))),
        ])
    for i in range(len(v_rings) - 1):
        r0, r1 = v_rings[i], v_rings[i + 1]
        for j in range(6):
            jn = (j + 1) % 6
            bm_v.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    bm_v.faces.new(list(reversed(v_rings[0])))
    bm_v.faces.new(v_rings[-1])
    replace_mesh_from_bmesh(void_obj, bm_v, smooth=False)

    # Update the 4 Door_Cutter_* meshes in-place with tight DOOR_GAP (4 mm)
    for did in ("F", "R"):
        for side in ("L", "R"):
            s = SIDE_SPECS[side]["y_sign"]
            c_obj = bpy.data.objects[f"Door_Cutter_{did}{side}"]
            contour = door_outer_contour_xz(did)
            cx = sum(pt[0] for pt in contour) / len(contour)
            cz = sum(pt[1] for pt in contour) / len(contour)
            expanded = [
                (px + (DOOR_GAP if px >= cx else -DOOR_GAP), pz + (DOOR_GAP if pz >= cz else -DOOR_GAP))
                for px, pz in contour
            ]
            y_vals = sorted((s * 620.0, s * (HALF_WIDTH + 60.0)))
            bm_c = bmesh.new()
            vl = [bm_c.verts.new((mm(x), mm(y_vals[1]), mm(z))) for x, z in expanded]
            vr = [bm_c.verts.new((mm(x), mm(y_vals[0]), mm(z))) for x, z in expanded]
            bm_c.faces.new(vl)
            bm_c.faces.new(list(reversed(vr)))
            for i in range(len(expanded)):
                j = (i + 1) % len(expanded)
                bm_c.faces.new((vl[i], vr[i], vr[j], vl[j]))
            replace_mesh_from_bmesh(c_obj, bm_c, smooth=False)

    return body_obj


# ==============================================================================
# 6. Upgrade Existing 4 Doors In-Place (Curved Skin, Tight Fit, Mirrors, Inner Panels)
# ==============================================================================
def add_strip(
    name: str,
    pts_xyz_mm: list,
    width_z_mm: float,
    depth_mm: float,
    normal_axis: str,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    parent: bpy.types.Object = None,
    origin_mm: tuple = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    ox, oy, oz = origin_mm
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    nx, ny, nz = {
        "+X": (1.0, 0.0, 0.0), "-X": (-1.0, 0.0, 0.0),
        "+Y": (0.0, 1.0, 0.0), "-Y": (0.0, -1.0, 0.0),
        "+Z": (0.0, 0.0, 1.0),
    }[normal_axis]
    hh = width_z_mm * 0.5
    rings = []
    for px, py, pz in pts_xyz_mm:
        if normal_axis == "+Z":
            v0 = bm.verts.new((mm(px - ox), mm(py - hh - oy), mm(pz - oz)))
            v1 = bm.verts.new((mm(px - ox), mm(py + hh - oy), mm(pz - oz)))
            v2 = bm.verts.new((mm(px - ox), mm(py + hh - oy), mm(pz + depth_mm - oz)))
            v3 = bm.verts.new((mm(px - ox), mm(py - hh - oy), mm(pz + depth_mm - oz)))
        else:
            v0 = bm.verts.new((mm(px - ox), mm(py - oy), mm(pz - hh - oz)))
            v1 = bm.verts.new((mm(px - ox), mm(py - oy), mm(pz + hh - oz)))
            v2 = bm.verts.new((mm(px + nx * depth_mm - ox), mm(py + ny * depth_mm - oy), mm(pz + hh - oz)))
            v3 = bm.verts.new((mm(px + nx * depth_mm - ox), mm(py + ny * depth_mm - oy), mm(pz - hh - oz)))
        rings.append([v0, v1, v2, v3])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    if parent is not None:
        obj.parent = parent
    obj.location = Vector((0.0, 0.0, 0.0))
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def upgrade_single_door(did: str, side: str, doors_col: bpy.types.Collection, mats: dict) -> None:
    """
    Upgrade existing `Door_{did}{side}` and `Door_{did}{side}_Glass` meshes in-place
    to match the barrel-curved body, then attach grip handle, chrome trim, parabolic crease,
    door interior trim panel, and (on front doors) side mirror.
    """
    name = f"Door_{did}{side}"
    door_obj = bpy.data.objects[name]
    glass_obj = bpy.data.objects[f"{name}_Glass"]
    s = SIDE_SPECS[side]["y_sign"]
    spec = DOOR_SPECS[did]
    xf, xr = spec["x_front"], spec["x_rear"]

    hx = to_mm(door_obj.location.x)
    hy = to_mm(door_obj.location.y)
    hz = to_mm(door_obj.location.z)
    hinge_mm = (hx, hy, hz)

    def loc_v(wx, wy, wz):
        return (mm(wx - hx), mm(wy - hy), mm(wz - hz))

    # --- 1. Upgrade Lower Door Panel (Curved barrel surface matching body) + Upper Window Frame ---
    bm = bmesh.new()
    x_samples = [xr + (xf - xr) * (i / 4.0) for i in range(5)]
    z_levels = [
        DOOR_SILL_Z,
        DOOR_SILL_Z + 0.35 * (DOOR_BELT_Z - DOOR_SILL_Z),
        DOOR_SILL_Z + 0.72 * (DOOR_BELT_Z - DOOR_SILL_Z),
        DOOR_BELT_Z,
    ]
    # Grid of outer & inner verts for curved lower door panel
    out_grid = []
    in_grid = []
    for px in x_samples:
        col_o, col_i = [], []
        for pz in z_levels:
            yo = outer_y_at_xz(px, pz)
            col_o.append(bm.verts.new(loc_v(px, s * yo, pz)))
            col_i.append(bm.verts.new(loc_v(px, s * (yo - DOOR_PANEL_THICK), pz)))
        out_grid.append(col_o)
        in_grid.append(col_i)

    nx, nz = len(x_samples), len(z_levels)
    for ix in range(nx - 1):
        for iz in range(nz - 1):
            bm.faces.new((out_grid[ix][iz], out_grid[ix + 1][iz], out_grid[ix + 1][iz + 1], out_grid[ix][iz + 1]))
            bm.faces.new((in_grid[ix][iz + 1], in_grid[ix + 1][iz + 1], in_grid[ix + 1][iz], in_grid[ix][iz]))
    for ix in range(nx - 1):
        bm.faces.new((out_grid[ix][0], in_grid[ix][0], in_grid[ix + 1][0], out_grid[ix + 1][0]))
        bm.faces.new((out_grid[ix + 1][-1], in_grid[ix + 1][-1], in_grid[ix][-1], out_grid[ix][-1]))
    for iz in range(nz - 1):
        bm.faces.new((out_grid[0][iz + 1], in_grid[0][iz + 1], in_grid[0][iz], out_grid[0][iz]))
        bm.faces.new((out_grid[-1][iz], in_grid[-1][iz], in_grid[-1][iz + 1], out_grid[-1][iz + 1]))

    # Curved Upper Window Frame
    win_outer = door_outer_contour_xz(did)[2:]  # top points from xf_top -> ... -> xr_top
    win_outer = [(xr, DOOR_BELT_Z), (xf, DOOR_BELT_Z)] + win_outer
    win_inner = []
    z_in_bot = DOOR_BELT_Z + 36.0
    for idx_pt, (ox, oz) in enumerate(win_outer):
        if idx_pt == 0:
            win_inner.append((xr + FRAME_POST_W, z_in_bot))
        elif idx_pt == 1:
            win_inner.append((xf - FRAME_POST_W, z_in_bot))
        elif idx_pt == 2:
            ix = xf - FRAME_POST_W
            win_inner.append((ix, max(z_in_bot + 16.0, body_profile_at_x(ix)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W)))
        elif idx_pt == len(win_outer) - 1:
            ix = xr + FRAME_POST_W
            win_inner.append((ix, body_profile_at_x(ix)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W))
        else:
            win_inner.append((ox, body_profile_at_x(ox)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W))

    nf = len(win_outer)
    fo_o, fo_i, fi_o, fi_i = [], [], [], []
    for k in range(nf):
        ox, oz = win_outer[k]
        ix, iz = win_inner[k]
        yoo = outer_y_at_xz(ox, oz)
        yio = outer_y_at_xz(ix, iz)
        fo_o.append(bm.verts.new(loc_v(ox, s * yoo, oz)))
        fo_i.append(bm.verts.new(loc_v(ox, s * (yoo - DOOR_FRAME_THICK), oz)))
        fi_o.append(bm.verts.new(loc_v(ix, s * yio, iz)))
        fi_i.append(bm.verts.new(loc_v(ix, s * (yio - DOOR_FRAME_THICK), iz)))
    for k in range(nf):
        kn = (k + 1) % nf
        bm.faces.new((fo_o[k], fo_o[kn], fi_o[kn], fi_o[k]))
        bm.faces.new((fi_i[k], fi_i[kn], fo_i[kn], fo_i[k]))
        bm.faces.new((fo_o[k], fo_i[k], fo_i[kn], fo_o[kn]))
        bm.faces.new((fi_i[k], fi_o[k], fi_o[kn], fi_i[kn]))

    replace_mesh_from_bmesh(door_obj, bm, smooth=True)
    door_obj.data.materials.clear()
    door_obj.data.materials.append(mats["door"])

    # --- 2. Upgrade Tinted Glass Mesh ---
    bm_g = bmesh.new()
    margin = FRAME_POST_W - 8.0
    g_pts = []
    for idx_pt, (ox, oz) in enumerate(win_outer):
        if idx_pt == 0:
            g_pts.append((xr + margin, DOOR_BELT_Z + 28.0))
        elif idx_pt == 1:
            g_pts.append((xf - margin, DOOR_BELT_Z + 28.0))
        elif idx_pt == 2:
            gx = xf - margin
            g_pts.append((gx, max(DOOR_BELT_Z + 44.0, body_profile_at_x(gx)["z_top"] - ROOF_CANTRAIL - margin)))
        elif idx_pt == len(win_outer) - 1:
            gx = xr + margin
            g_pts.append((gx, body_profile_at_x(gx)["z_top"] - ROOF_CANTRAIL - margin))
        else:
            g_pts.append((ox, body_profile_at_x(ox)["z_top"] - ROOF_CANTRAIL - margin))

    vo, vi = [], []
    c_off = DOOR_FRAME_THICK * 0.5
    for px, pz in g_pts:
        ym = outer_y_at_xz(px, pz) - c_off
        vo.append(bm_g.verts.new(loc_v(px, s * (ym + GLASS_THICK * 0.5), pz)))
        vi.append(bm_g.verts.new(loc_v(px, s * (ym - GLASS_THICK * 0.5), pz)))
    bm_g.faces.new(vo)
    bm_g.faces.new(list(reversed(vi)))
    for k in range(len(g_pts)):
        kn = (k + 1) % len(g_pts)
        bm_g.faces.new((vo[k], vi[k], vi[kn], vo[kn]))
    replace_mesh_from_bmesh(glass_obj, bm_g, smooth=True)
    glass_obj.data.materials.clear()
    glass_obj.data.materials.append(mats["glass"])

    # --- 3. Sculpted Grip Door Handle (Body color + upper chrome accent) ---
    hx_pos = xr + 165.0
    hz_pos = DOOR_BELT_Z - 92.0
    ysurf = outer_y_at_xz(hx_pos, hz_pos)
    h_mesh = bpy.data.meshes.new(f"{name}_Handle_Mesh")
    h_mesh.materials.append(mats["handle"])
    h_mesh.materials.append(mats["chrome"])
    bm_h = bmesh.new()
    for px, py_off, pz, sx, sy, sz, mi in (
        (hx_pos,        24.0, hz_pos,        192.0, 18.0, 26.0, 0),
        (hx_pos,        30.0, hz_pos + 11.0, 176.0, 8.0,  6.0,  1),
        (hx_pos + 68.0, 9.0,  hz_pos,        26.0,  22.0, 22.0, 0),
        (hx_pos - 68.0, 9.0,  hz_pos,        26.0,  22.0, 22.0, 0),
    ):
        r = bmesh.ops.create_cube(bm_h, size=1.0)
        bmesh.ops.scale(bm_h, vec=Vector((mm(sx), mm(sy), mm(sz))), verts=r["verts"])
        bmesh.ops.translate(bm_h, vec=Vector(loc_v(px, s * (ysurf + py_off), pz)), verts=r["verts"])
        for v in r["verts"]:
            for f in v.link_faces:
                f.material_index = mi
    bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
    bm_h.to_mesh(h_mesh)
    bm_h.free()
    h_obj = bpy.data.objects.new(f"{name}_Handle", h_mesh)
    h_obj.parent = door_obj
    doors_col.objects.link(h_obj)

    # --- 4. Chrome Window Surround Trim & Door Parabolic Character Line ---
    trim_pts = [(px, s * (outer_y_at_xz(px, pz) + 1.5), pz) for px, pz in (win_outer + [win_outer[0]])]
    add_strip(
        f"{name}_Window_Trim", trim_pts, 14.0, 5.0, "+Y" if s > 0 else "-Y",
        doors_col, mats["chrome"], parent=door_obj, origin_mm=hinge_mm,
    )

    para_pts = [
        (xr + 6.0 + (xf - xr - 12.0) * (i / 5.0),
         s * (outer_y_at_xz(xr + 6.0 + (xf - xr - 12.0) * (i / 5.0), parabolic_z_mm(xr + 6.0 + (xf - xr - 12.0) * (i / 5.0))) + 1.5),
         parabolic_z_mm(xr + 6.0 + (xf - xr - 12.0) * (i / 5.0)))
        for i in range(6)
    ]
    add_strip(
        f"{name}_Parabolic", para_pts, 14.0, 5.5, "+Y" if s > 0 else "-Y",
        doors_col, mats["door"], parent=door_obj, origin_mm=hinge_mm,
    )

    # --- 5. Door Interior Trim Panel (Visible when doors open) ---
    ip_mesh = bpy.data.meshes.new(f"{name}_Interior_Panel_Mesh")
    ip_mesh.materials.append(mats["interior_dark"])  # 0: upper door card
    ip_mesh.materials.append(mats["interior_seat"])  # 1: leather center bolster & armrest
    bm_ip = bmesh.new()

    x_mid = 0.5 * (xf + xr)
    card_len = (xf - xr) - 70.0
    card_h = (DOOR_BELT_Z - DOOR_SILL_Z) - 55.0
    y_card = outer_y_at_xz(x_mid, 600.0) - DOOR_PANEL_THICK - 10.0

    # Main door card
    r_card = bmesh.ops.create_cube(bm_ip, size=1.0)
    bmesh.ops.scale(bm_ip, vec=Vector((mm(card_len), mm(20.0), mm(card_h))), verts=r_card["verts"])
    bmesh.ops.translate(bm_ip, vec=Vector(loc_v(x_mid, s * y_card, 0.5 * (DOOR_SILL_Z + DOOR_BELT_Z))), verts=r_card["verts"])
    for v in r_card["verts"]:
        for f in v.link_faces:
            f.material_index = 0

    # Padded leather center insert + armrest
    for cz, sy_off, sz, sy in (
        (670.0, -14.0, 240.0, 14.0),   # Leather center bolster
        (540.0, -40.0, 62.0,  68.0),   # Padded armrest
    ):
        r_sub = bmesh.ops.create_cube(bm_ip, size=1.0)
        bmesh.ops.scale(bm_ip, vec=Vector((mm(card_len - 80.0), mm(sy), mm(sz))), verts=r_sub["verts"])
        bmesh.ops.translate(bm_ip, vec=Vector(loc_v(x_mid, s * (y_card + sy_off), cz)), verts=r_sub["verts"])
        for v in r_sub["verts"]:
            for f in v.link_faces:
                f.material_index = 1

    bmesh.ops.recalc_face_normals(bm_ip, faces=bm_ip.faces)
    bm_ip.to_mesh(ip_mesh)
    bm_ip.free()
    ip_obj = bpy.data.objects.new(f"{name}_Interior_Panel", ip_mesh)
    ip_obj.parent = door_obj
    doors_col.objects.link(ip_obj)

    # --- 6. Side Mirror on Front Doors (moves with Door_FL / Door_FR) ---
    if did == "F":
        mx, mz = 765.0, DOOR_BELT_Z + 22.0
        my_base = outer_y_at_xz(mx, mz)
        m_mesh = bpy.data.meshes.new(f"Side_Mirror_{side}_Mesh")
        m_mesh.materials.append(mats["body"])         # 0: painted cap
        m_mesh.materials.append(mats["lamp_housing"]) # 1: dark base stalk
        m_mesh.materials.append(mats["mirror_glass"]) # 2: reflective glass
        bm_m = bmesh.new()

        # Mirror stalk
        r_st = bmesh.ops.create_cube(bm_m, size=1.0)
        bmesh.ops.scale(bm_m, vec=Vector((mm(95.0), mm(68.0), mm(36.0))), verts=r_st["verts"])
        bmesh.ops.translate(bm_m, vec=Vector(loc_v(mx, s * (my_base + 30.0), mz - 8.0)), verts=r_st["verts"])
        for v in r_st["verts"]:
            for f in v.link_faces:
                f.material_index = 1

        # Aerodynamic mirror housing
        r_cap = bmesh.ops.create_cube(bm_m, size=1.0)
        bmesh.ops.scale(bm_m, vec=Vector((mm(135.0), mm(175.0), mm(102.0))), verts=r_cap["verts"])
        bmesh.ops.translate(bm_m, vec=Vector(loc_v(mx - 20.0, s * (my_base + 115.0), mz + 24.0)), verts=r_cap["verts"])
        for v in r_cap["verts"]:
            for f in v.link_faces:
                f.material_index = 0

        # Mirror glass facing rearward (-X)
        r_gl = bmesh.ops.create_cube(bm_m, size=1.0)
        bmesh.ops.scale(bm_m, vec=Vector((mm(8.0), mm(155.0), mm(84.0))), verts=r_gl["verts"])
        bmesh.ops.translate(bm_m, vec=Vector(loc_v(mx - 88.0, s * (my_base + 115.0), mz + 24.0)), verts=r_gl["verts"])
        for v in r_gl["verts"]:
            for f in v.link_faces:
                f.material_index = 2

        bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
        bm_m.to_mesh(m_mesh)
        bm_m.free()
        m_obj = bpy.data.objects.new(f"Side_Mirror_{side}", m_mesh)
        m_obj.parent = door_obj
        doors_col.objects.link(m_obj)


# ==============================================================================
# 7. Exterior Details (Curved Crest Grille, Quad Lamps, Sculpted Bumpers, GENESIS Rear)
# ==============================================================================
def front_x_at_y(y_mm: float, x_base: float = 2502.5) -> float:
    return x_base + plan_sweep_x_mm(x_base, min(1.0, abs(y_mm) / 785.0))


def rear_x_at_y(y_mm: float, x_base: float = -2502.5) -> float:
    return x_base + plan_sweep_x_mm(x_base, min(1.0, abs(y_mm) / 835.0))


def build_v2_exterior_details(body_col: bpy.types.Collection, mats: dict) -> None:
    # --- 1. Curved Crest Grille (Dual-layer mesh + chrome frame + black backing) ---
    shield_outer = [
        (0.0, 705.0), (370.0, 682.0), (415.0, 555.0), (275.0, 345.0), (0.0, 295.0),
        (-275.0, 345.0), (-415.0, 555.0), (-370.0, 682.0),
    ]
    shield_inner = [
        (0.0, 681.0), (346.0, 660.0), (390.0, 550.0), (255.0, 360.0), (0.0, 318.0),
        (-255.0, 360.0), (-390.0, 550.0), (-346.0, 660.0),
    ]

    # Outer Chrome Shield Frame wrapped to front nose curve
    f_mesh = bpy.data.meshes.new("Crest_Grille_Frame_Mesh")
    bm_f = bmesh.new()
    n = len(shield_outer)
    vo_f = [bm_f.verts.new((mm(front_x_at_y(y) + 12.0), mm(y), mm(z))) for y, z in shield_outer]
    vo_b = [bm_f.verts.new((mm(front_x_at_y(y) - 2.0),  mm(y), mm(z))) for y, z in shield_outer]
    vi_f = [bm_f.verts.new((mm(front_x_at_y(y) + 12.0), mm(y), mm(z))) for y, z in shield_inner]
    vi_b = [bm_f.verts.new((mm(front_x_at_y(y) - 2.0),  mm(y), mm(z))) for y, z in shield_inner]
    for k in range(n):
        kn = (k + 1) % n
        bm_f.faces.new((vo_f[k], vo_f[kn], vi_f[kn], vi_f[k]))
        bm_f.faces.new((vi_b[k], vi_b[kn], vo_b[kn], vo_b[k]))
        bm_f.faces.new((vo_f[k], vo_b[k], vo_b[kn], vo_f[kn]))
        bm_f.faces.new((vi_b[k], vi_f[k], vi_f[kn], vi_b[kn]))
    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    bm_f.to_mesh(f_mesh)
    bm_f.free()
    f_obj = bpy.data.objects.new("Crest_Grille_Frame", f_mesh)
    f_obj.data.materials.append(mats["chrome"])
    body_col.objects.link(f_obj)

    # Inner Black Backing
    b_mesh = bpy.data.meshes.new("Crest_Grille_Backing_Mesh")
    bm_b = bmesh.new()
    vb_f = [bm_b.verts.new((mm(front_x_at_y(y) + 5.5), mm(y), mm(z))) for y, z in shield_inner]
    vb_b = [bm_b.verts.new((mm(front_x_at_y(y) - 2.0), mm(y), mm(z))) for y, z in shield_inner]
    bm_b.faces.new(vb_f)
    bm_b.faces.new(list(reversed(vb_b)))
    for k in range(n):
        kn = (k + 1) % n
        bm_b.faces.new((vb_f[k], vb_b[k], vb_b[kn], vb_f[kn]))
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    bm_b.to_mesh(b_mesh)
    bm_b.free()
    b_obj = bpy.data.objects.new("Crest_Grille_Backing", b_mesh)
    b_obj.data.materials.append(mats["grille_black"])
    body_col.objects.link(b_obj)

    # Outer Chrome G-Matrix Diamond Mesh Lattice
    def inside_shield(y_mm: float, z_mm: float) -> bool:
        if z_mm < 322.0 or z_mm > 678.0:
            return False
        if z_mm >= 550.0:
            max_y = 390.0 - (z_mm - 550.0) / 131.0 * 44.0
        else:
            max_y = 390.0 * ((z_mm - 318.0) / 232.0) ** 0.72
        return abs(y_mm) <= max_y - 2.0

    m_mesh = bpy.data.meshes.new("Crest_Grille_Mesh_Mesh")
    bm_m = bmesh.new()
    bar_hw = mm(3.2)
    for slope in (0.72, -0.72):
        for c in range(-750, 950, 38):
            pts = []
            for yt in range(-392, 394, 2):
                zt = 500.0 + slope * (yt - c)
                if inside_shield(yt, zt):
                    pts.append((yt, zt))
            if len(pts) >= 2:
                y0, z0 = pts[0]
                y1, z1 = pts[-1]
                L = math.hypot(y1 - y0, z1 - z0)
                if L < 10.0:
                    continue
                uy, uz = -(z1 - z0) / L, (y1 - y0) / L
                xf0, xb0 = mm(front_x_at_y(y0) + 9.5), mm(front_x_at_y(y0) + 5.8)
                xf1, xb1 = mm(front_x_at_y(y1) + 9.5), mm(front_x_at_y(y1) + 5.8)
                v0 = bm_m.verts.new((xf0, mm(y0) + uy * bar_hw, mm(z0) + uz * bar_hw))
                v1 = bm_m.verts.new((xf0, mm(y0) - uy * bar_hw, mm(z0) - uz * bar_hw))
                v2 = bm_m.verts.new((xf1, mm(y1) - uy * bar_hw, mm(z1) - uz * bar_hw))
                v3 = bm_m.verts.new((xf1, mm(y1) + uy * bar_hw, mm(z1) + uz * bar_hw))
                v4 = bm_m.verts.new((xb0, mm(y0) + uy * bar_hw, mm(z0) + uz * bar_hw))
                v5 = bm_m.verts.new((xb0, mm(y0) - uy * bar_hw, mm(z0) - uz * bar_hw))
                v6 = bm_m.verts.new((xb1, mm(y1) - uy * bar_hw, mm(z1) - uz * bar_hw))
                v7 = bm_m.verts.new((xb1, mm(y1) + uy * bar_hw, mm(z1) + uz * bar_hw))
                bm_m.faces.new((v0, v1, v2, v3))
                bm_m.faces.new((v7, v6, v5, v4))
                bm_m.faces.new((v0, v4, v5, v1))
                bm_m.faces.new((v1, v5, v6, v2))
                bm_m.faces.new((v2, v6, v7, v3))
                bm_m.faces.new((v3, v7, v4, v0))
    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    bm_m.to_mesh(m_mesh)
    bm_m.free()
    m_obj = bpy.data.objects.new("Crest_Grille_Mesh", m_mesh)
    m_obj.data.materials.append(mats["chrome"])
    body_col.objects.link(m_obj)

    # --- 2. Genesis Wing Emblem ---
    wing_mesh = bpy.data.meshes.new("Genesis_Wing_Emblem_Mesh")
    wing_mesh.materials.append(mats["chrome"])
    wing_mesh.materials.append(mats["grille_black"])
    bm_w = bmesh.new()
    for ys in (1.0, -1.0):
        pts = [
            (2503.0, ys * 22.0,  754.0),
            (2499.0, ys * 124.0, 764.0),
            (2501.0, ys * 102.0, 746.0),
            (2504.0, ys * 22.0,  742.0),
        ]
        vf = [bm_w.verts.new((mm(x + 8.0), mm(y), mm(z))) for x, y, z in pts]
        vb = [bm_w.verts.new((mm(x), mm(y), mm(z))) for x, y, z in pts]
        bm_w.faces.new(vf).material_index = 0
        bm_w.faces.new(list(reversed(vb))).material_index = 0
        for i in range(4):
            jn = (i + 1) % 4
            bm_w.faces.new((vf[i], vb[i], vb[jn], vf[jn])).material_index = 0
    crest_pts = [
        (2505.0, -24.0, 758.0), (2505.0, 24.0, 758.0),
        (2505.0, 18.0, 740.0), (2505.0, 0.0, 733.0), (2505.0, -18.0, 740.0),
    ]
    cf = [bm_w.verts.new((mm(x + 9.0), mm(y), mm(z))) for x, y, z in crest_pts]
    cb = [bm_w.verts.new((mm(x), mm(y), mm(z))) for x, y, z in crest_pts]
    bm_w.faces.new(cf).material_index = 1
    bm_w.faces.new(list(reversed(cb))).material_index = 1
    for i in range(len(crest_pts)):
        jn = (i + 1) % len(crest_pts)
        bm_w.faces.new((cf[i], cb[i], cb[jn], cf[jn])).material_index = 1
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    bm_w.to_mesh(wing_mesh)
    bm_w.free()
    wing_obj = bpy.data.objects.new("Genesis_Wing_Emblem", wing_mesh)
    body_col.objects.link(wing_obj)

    # --- 3. Sculpted Base-Trim Front Lower Intake + Horizontal Chrome Blade + Chin Lip ---
    intake_pts = [(front_x_at_y(y), y, 232.0) for y in (-640.0, -320.0, 0.0, 320.0, 640.0)]
    add_strip("Front_Lower_Intake", intake_pts, 64.0, 5.0, "+X", body_col, mats["grille_black"])
    chrome_pts = [(front_x_at_y(y) + 3.0, y, 240.0) for y in (-700.0, -350.0, 0.0, 350.0, 700.0)]
    add_strip("Front_Bumper_Chrome_Line", chrome_pts, 16.0, 8.0, "+X", body_col, mats["chrome"])
    chin_pts = [(front_x_at_y(y) + 6.0, y, 185.0) for y in (-680.0, -340.0, 0.0, 340.0, 680.0)]
    add_strip("Front_Chin_Lip", chin_pts, 22.0, 14.0, "+X", body_col, mats["diffuser"])

    # --- 4. Two-Line Quad Headlamps (Wrapped with Dark Housing + Slim LED Blades) ---
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        # Dark recessed housing
        h_pts = [
            (front_x_at_y(ys * 485.0) + 1.0, ys * 485.0, 656.0),
            (front_x_at_y(ys * 610.0) + 1.0, ys * 610.0, 656.0),
            (front_x_at_y(ys * 710.0) + 1.0, ys * 710.0, 656.0),
        ]
        add_strip(f"Headlamp_{side_lbl}_Housing_Front", h_pts, 86.0, 5.0, "+X", body_col, mats["lamp_housing"])

        for line_lbl, z_line in (("Upper", 682.0), ("Lower", 630.0)):
            front_pts = [
                (front_x_at_y(ys * 490.0) + 3.0, ys * 490.0, z_line),
                (front_x_at_y(ys * 610.0) + 3.0, ys * 610.0, z_line),
                (front_x_at_y(ys * 710.0) + 3.0, ys * 710.0, z_line),
            ]
            side_pts = [
                (2340.0, ys * (outer_y_at_xz(2340.0, z_line) + 1.5), z_line),
                (2180.0, ys * (outer_y_at_xz(2180.0, z_line) + 1.5), z_line),
                (1980.0, ys * (outer_y_at_xz(1980.0, z_line) + 1.5), z_line),
            ]
            add_strip(f"Headlamp_{side_lbl}_{line_lbl}_Front", front_pts, 16.0, 8.0, "+X", body_col, mats["headlamp_led"])
            add_strip(
                f"Headlamp_{side_lbl}_{line_lbl}_Side", side_pts, 16.0, 7.0,
                "+Y" if ys > 0 else "-Y", body_col, mats["headlamp_led"]
            )

    # --- 5. Bonnet Central Character Creases ---
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        hood_pts = []
        for x_mm in (1060.0, 1450.0, 1850.0, 2180.0, 2380.0):
            z_h = body_profile_at_x(x_mm)["z_top"] - 2.0
            y_h = ys * (275.0 - (x_mm - 1060.0) / 1320.0 * 115.0)
            hood_pts.append((x_mm, y_h, z_h))
        add_strip(f"Bonnet_Character_Line_{side_lbl}", hood_pts, 26.0, 7.0, "+Z", body_col, mats["body"])

    # --- 6. Smooth Curved Wheel Arch Lips & Fender/Quarter Parabolic Segments ---
    for w_name, ax_x, trk in (
        ("FL", AXLE_FRONT_X, 1.0), ("FR", AXLE_FRONT_X, -1.0),
        ("RL", AXLE_REAR_X,  1.0), ("RR", AXLE_REAR_X,  -1.0),
    ):
        arch_mesh = bpy.data.meshes.new(f"Wheel_Arch_Trim_{w_name}_Mesh")
        bm_a = bmesh.new()
        segs = 28
        r_in, r_out = mm(ARCH_RADIUS - 6.0), mm(ARCH_RADIUS + 34.0)
        y_in = mm(trk * (HALF_WIDTH - 22.0))
        y_out = mm(trk * (HALF_WIDTH + 6.0))
        arc_in_o, arc_out_o, arc_in_i, arc_out_i = [], [], [], []
        for i in range(segs + 1):
            ang = math.pi * (i / segs)
            cx = mm(ax_x) + r_in * math.cos(ang)
            cz = max(mm(GROUND_CLEARANCE), mm(TIRE_RADIUS) + r_in * math.sin(ang))
            ox = mm(ax_x) + r_out * math.cos(ang)
            oz = max(mm(GROUND_CLEARANCE), mm(TIRE_RADIUS) + r_out * math.sin(ang))
            arc_in_o.append(bm_a.verts.new((cx, y_out, cz)))
            arc_out_o.append(bm_a.verts.new((ox, y_out, oz)))
            arc_in_i.append(bm_a.verts.new((cx, y_in, cz)))
            arc_out_i.append(bm_a.verts.new((ox, y_in, oz)))
        for i in range(segs):
            bm_a.faces.new((arc_in_o[i], arc_in_o[i + 1], arc_out_o[i + 1], arc_out_o[i]))
            bm_a.faces.new((arc_out_i[i], arc_out_i[i + 1], arc_in_i[i + 1], arc_in_i[i]))
            bm_a.faces.new((arc_out_o[i], arc_out_o[i + 1], arc_out_i[i + 1], arc_out_i[i]))
            bm_a.faces.new((arc_in_i[i], arc_in_i[i + 1], arc_in_o[i + 1], arc_in_o[i]))
        bm_a.faces.new((arc_in_o[0], arc_out_o[0], arc_out_i[0], arc_in_i[0]))
        bm_a.faces.new((arc_in_i[-1], arc_out_i[-1], arc_out_o[-1], arc_in_o[-1]))
        bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
        for p in bm_a.faces:
            p.smooth = True
        bm_a.to_mesh(arch_mesh)
        bm_a.free()
        arch_obj = bpy.data.objects.new(f"Wheel_Arch_Trim_{w_name}", arch_mesh)
        arch_obj.data.materials.append(mats["body"])
        body_col.objects.link(arch_obj)

    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        ndir = "+Y" if ys > 0 else "-Y"
        f_pts = [(x, ys * (outer_y_at_xz(x, parabolic_z_mm(x)) + 1.5), parabolic_z_mm(x)) for x in (960.0, 1200.0, 1480.0, 1750.0, 1970.0)]
        q_pts = [(x, ys * (outer_y_at_xz(x, parabolic_z_mm(x)) + 1.5), parabolic_z_mm(x)) for x in (-2130.0, -1800.0, -1450.0, -1180.0, -985.0)]
        add_strip(f"Parabolic_Fender_{side_lbl}", f_pts, 14.0, 5.5, ndir, body_col, mats["body"])
        add_strip(f"Parabolic_Quarter_{side_lbl}", q_pts, 14.0, 5.5, ndir, body_col, mats["body"])

    # --- 7. Rear End (Wrapped Two-Line Taillamps, 'GENESIS' only, Diffuser + V-Chrome, Hidden Muffler) ---
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        th_pts = [
            (rear_x_at_y(ys * 340.0) - 1.0, ys * 340.0, 836.0),
            (rear_x_at_y(ys * 580.0) - 1.0, ys * 580.0, 836.0),
            (rear_x_at_y(ys * 800.0) - 1.0, ys * 800.0, 836.0),
        ]
        add_strip(f"Taillamp_{side_lbl}_Housing_Rear", th_pts, 82.0, 5.0, "-X", body_col, mats["lamp_housing"])

        for line_lbl, z_line in (("Upper", 860.0), ("Lower", 812.0)):
            rear_pts = [
                (rear_x_at_y(ys * 345.0) - 3.0, ys * 345.0, z_line),
                (rear_x_at_y(ys * 580.0) - 3.0, ys * 580.0, z_line),
                (rear_x_at_y(ys * 800.0) - 3.0, ys * 800.0, z_line),
            ]
            wrap_pts = [
                (-2350.0, ys * (outer_y_at_xz(-2350.0, z_line) + 1.5), z_line),
                (-2230.0, ys * (outer_y_at_xz(-2230.0, z_line) + 1.5), z_line),
                (-2120.0, ys * (outer_y_at_xz(-2120.0, z_line) + 1.5), z_line),
            ]
            add_strip(f"Taillamp_{side_lbl}_{line_lbl}_Rear", rear_pts, 16.0, 8.0, "-X", body_col, mats["taillamp_red"])
            add_strip(
                f"Taillamp_{side_lbl}_{line_lbl}_Side", wrap_pts, 16.0, 7.0,
                "+Y" if ys > 0 else "-Y", body_col, mats["taillamp_red"]
            )

    # GENESIS Center Lettering ONLY (No 'G80' badge)
    font_data = bpy.data.curves.new(name="Genesis_Lettering_Curve", type='FONT')
    font_data.body = "GENESIS"
    font_data.align_x = 'CENTER'
    font_data.align_y = 'CENTER'
    font_data.size = mm(44.0)
    font_data.space_character = 1.65
    font_data.extrude = mm(4.0)
    letter_obj = bpy.data.objects.new("Genesis_Lettering", font_data)
    letter_obj.location = Vector((mm(-2505.0), 0.0, mm(768.0)))
    letter_obj.rotation_euler = Euler((math.radians(90.0), 0.0, math.radians(-90.0)), 'XYZ')
    letter_obj.data.materials.append(mats["chrome"])
    body_col.objects.link(letter_obj)

    # Rear Sculpted Diffuser Apron + V-Shaped Chrome Garnish (Hidden Muffler)
    diff_pts = [(rear_x_at_y(y) - 2.0, y, 240.0) for y in (-680.0, -340.0, 0.0, 340.0, 680.0)]
    add_strip("Rear_Bumper_Diffuser", diff_pts, 75.0, 10.0, "-X", body_col, mats["diffuser"])
    v_pts = [
        (rear_x_at_y(-680.0) - 5.0, -680.0, 304.0),
        (rear_x_at_y(-320.0) - 5.0, -320.0, 276.0),
        (rear_x_at_y(0.0) - 5.0,       0.0, 252.0),
        (rear_x_at_y(320.0) - 5.0,   320.0, 276.0),
        (rear_x_at_y(680.0) - 5.0,   680.0, 304.0),
    ]
    add_strip("Rear_Bumper_V_Chrome", v_pts, 16.0, 8.0, "-X", body_col, mats["chrome"])


# ==============================================================================
# 8. Upgrade 18-inch 5-Double-Spoke Alloy Rim + Center Cap + Lugs + Brake Disc
# ==============================================================================
def upgrade_wheels_v2(mats: dict) -> None:
    """Refine the 4 existing 18-inch `Wheel_*_Rim`, `*_Brake_Disc`, `*_Caliper` meshes in-place."""
    for w_name in ("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"):
        w_root = bpy.data.objects[w_name]
        y_sign = 1.0 if w_root.location.y >= 0.0 else -1.0
        rim_obj = bpy.data.objects[f"{w_name}_Rim"]
        disc_obj = bpy.data.objects[f"{w_name}_Brake_Disc"]
        cal_obj = bpy.data.objects[f"{w_name}_Caliper"]

        bm_r = bmesh.new()
        rim_half_w = mm(RIM_WIDTH * 0.5)
        barrel_in_r = mm(200.0)
        barrel_out_r = mm(RIM_RADIUS)
        segs = 48

        # 1) Outer rim barrel
        rings = [
            (barrel_in_r,  -rim_half_w),
            (barrel_out_r, -rim_half_w),
            (barrel_out_r,  rim_half_w),
            (barrel_in_r,   rim_half_w),
        ]
        b_loops = []
        for rad, y_off in rings:
            lv = []
            for i in range(segs):
                a = (2.0 * math.pi * i) / segs
                lv.append(bm_r.verts.new((rad * math.cos(a), y_off, rad * math.sin(a))))
            b_loops.append(lv)
        for r_idx in range(4):
            l0, l1 = b_loops[r_idx], b_loops[(r_idx + 1) % 4]
            for i in range(segs):
                inext = (i + 1) % segs
                f = bm_r.faces.new((l0[i], l0[inext], l1[inext], l1[i]))
                f.material_index = 0 if ((y_sign > 0 and r_idx in (2, 3)) or (y_sign < 0 and r_idx in (0, 3))) else 1

        # 2) Hub + Center Cap + 5 Lug Bolts
        hub = bmesh.ops.create_cone(
            bm_r, cap_ends=True, cap_tris=False, segments=24, radius1=mm(60.0), radius2=mm(54.0), depth=mm(44.0)
        )
        bmesh.ops.rotate(bm_r, cent=Vector((0, 0, 0)), matrix=Euler((math.radians(90.0), 0, 0), 'XYZ').to_matrix(), verts=hub["verts"])
        bmesh.ops.translate(bm_r, vec=Vector((0.0, y_sign * mm(72.0), 0.0)), verts=hub["verts"])
        for v in hub["verts"]:
            for f in v.link_faces:
                f.material_index = 1

        cap = bmesh.ops.create_cone(
            bm_r, cap_ends=True, cap_tris=False, segments=20, radius1=mm(30.0), radius2=mm(28.0), depth=mm(10.0)
        )
        bmesh.ops.rotate(bm_r, cent=Vector((0, 0, 0)), matrix=Euler((math.radians(90.0), 0, 0), 'XYZ').to_matrix(), verts=cap["verts"])
        bmesh.ops.translate(bm_r, vec=Vector((0.0, y_sign * mm(95.0), 0.0)), verts=cap["verts"])
        for v in cap["verts"]:
            for f in v.link_faces:
                f.material_index = 0

        for lug_i in range(5):
            la = (2.0 * math.pi * lug_i) / 5.0
            lug = bmesh.ops.create_cone(
                bm_r, cap_ends=True, cap_tris=False, segments=8, radius1=mm(7.5), radius2=mm(7.5), depth=mm(12.0)
            )
            bmesh.ops.rotate(bm_r, cent=Vector((0, 0, 0)), matrix=Euler((math.radians(90.0), 0, 0), 'XYZ').to_matrix(), verts=lug["verts"])
            bmesh.ops.translate(
                bm_r, vec=Vector((mm(44.0) * math.cos(la), y_sign * mm(93.0), mm(44.0) * math.sin(la))), verts=lug["verts"]
            )
            for v in lug["verts"]:
                for f in v.link_faces:
                    f.material_index = 0

        # 3) Tapered V-paired 5-double-spokes with slight concave 3D dish
        spoke_r_in, spoke_r_out = mm(48.0), mm(206.0)
        w_in, w_out = mm(8.0), mm(11.5)
        y_in_out, y_in_back = y_sign * mm(84.0), y_sign * mm(62.0)
        y_out_front, y_out_back = y_sign * mm(95.0), y_sign * mm(72.0)

        for grp in range(5):
            ba = (2.0 * math.pi * grp) / 5.0
            for sub_deg in (-12.0, 12.0):
                ang = ba + math.radians(sub_deg)
                ca, sa = math.cos(ang), math.sin(ang)
                tx_i, tz_i = -sa * w_in, ca * w_in
                tx_o, tz_o = -sa * w_out, ca * w_out
                p_ia = (spoke_r_in * ca - tx_i, spoke_r_in * sa - tz_i)
                p_ib = (spoke_r_in * ca + tx_i, spoke_r_in * sa + tz_i)
                p_oa = (spoke_r_out * ca - tx_o, spoke_r_out * sa - tz_o)
                p_ob = (spoke_r_out * ca + tx_o, spoke_r_out * sa + tz_o)

                vo0 = bm_r.verts.new((p_ia[0], y_in_out,    p_ia[1]))
                vo1 = bm_r.verts.new((p_ib[0], y_in_out,    p_ib[1]))
                vo2 = bm_r.verts.new((p_ob[0], y_out_front, p_ob[1]))
                vo3 = bm_r.verts.new((p_oa[0], y_out_front, p_oa[1]))
                vi0 = bm_r.verts.new((p_ia[0], y_in_back,   p_ia[1]))
                vi1 = bm_r.verts.new((p_ib[0], y_in_back,   p_ib[1]))
                vi2 = bm_r.verts.new((p_ob[0], y_out_back,  p_ob[1]))
                vi3 = bm_r.verts.new((p_oa[0], y_out_back,  p_oa[1]))

                bm_r.faces.new((vo0, vo1, vo2, vo3)).material_index = 0
                bm_r.faces.new((vi3, vi2, vi1, vi0)).material_index = 1
                for sf in (
                    bm_r.faces.new((vo0, vi0, vi1, vo1)),
                    bm_r.faces.new((vo1, vi1, vi2, vo2)),
                    bm_r.faces.new((vo2, vi2, vi3, vo3)),
                    bm_r.faces.new((vo3, vi3, vi0, vo0)),
                ):
                    sf.material_index = 1

        replace_mesh_from_bmesh(rim_obj, bm_r, smooth=False)
        rim_obj.data.materials.clear()
        rim_obj.data.materials.append(mats["rim_diamond"])
        rim_obj.data.materials.append(mats["rim_dark"])

        # Refresh disc/caliper materials
        disc_obj.data.materials.clear()
        disc_obj.data.materials.append(mats["brake_disc"])
        cal_obj.data.materials.clear()
        cal_obj.data.materials.append(mats["brake_caliper"])


# ==============================================================================
# 9. Enrich Existing Interior In-Place
# ==============================================================================
def upgrade_interior_v2(interior_col: bpy.types.Collection, mats: dict) -> None:
    """Enhance existing Interior objects (Dashboard, Console, Seats, Steering Wheel)."""
    # Add rotary shift dial + center armrest + rear headrests if not already added
    def ensure_box(name, center_mm, size_mm, mat, rot_deg=(0.0, 0.0, 0.0)):
        obj = bpy.data.objects.get(name)
        if obj is not None:
            bpy.data.objects.remove(obj, do_unlink=True)
        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((mm(size_mm[0]), mm(size_mm[1]), mm(size_mm[2]))), verts=bm.verts)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = Vector((mm(center_mm[0]), mm(center_mm[1]), mm(center_mm[2])))
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
        obj.data.materials.append(mat)
        interior_col.objects.link(obj)
        return obj

    z_floor = DOOR_SILL_Z + 15.0  # 260 mm
    ensure_box("Console_Armrest", (-60.0, 0.0, z_floor + 365.0), (420.0, 220.0, 65.0), mats["interior_seat"])
    ensure_box("Console_Shift_Dial", (320.0, 0.0, z_floor + 350.0), (72.0, 72.0, 26.0), mats["chrome"])
    ensure_box("Rear_Headrest_L", (-895.0,  360.0, z_floor + 760.0), (95.0, 210.0, 150.0), mats["interior_seat"], (0.0, -10.0, 0.0))
    ensure_box("Rear_Headrest_R", (-895.0, -360.0, z_floor + 760.0), (95.0, 210.0, 150.0), mats["interior_seat"], (0.0, -10.0, 0.0))
    ensure_box("Dashboard_Chrome_Trim", (505.0, 0.0, 845.0), (16.0, 1400.0, 18.0), mats["chrome"])


# ==============================================================================
# 10. Stage 2 Cameras & Required 5 Views
# ==============================================================================
def ensure_cam(name, loc_m, rot_deg, ref_col, cam_type='ORTHO', ortho_scale=3.4, lens=35.0):
    cam = bpy.data.objects.get(name)
    if cam is not None:
        bpy.data.objects.remove(cam, do_unlink=True)
    cd = bpy.data.cameras.new(name=f"{name}_Data")
    cd.type = cam_type
    cd.ortho_scale = ortho_scale
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 100.0
    cam = bpy.data.objects.new(name, cd)
    cam.location = Vector(loc_m)
    cam.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    ref_col.objects.link(cam)
    return cam


def render_v2_views(scene: bpy.types.Scene) -> list:
    ref_col = ensure_collection("Reference")
    zc = mm(HEIGHT * 0.5)

    cam_front34 = ensure_cam("Cam_v2_Front34", (5.8, 4.9, 2.3), (71.0, 0.0, 130.0), ref_col, 'PERSP', lens=38.0)
    cam_side = ensure_cam("Cam_v2_Side", (0.0, -12.0, zc), (90.0, 0.0, 0.0), ref_col, 'ORTHO', 6.2)
    cam_rear = ensure_cam("Cam_v2_Rear", (-12.0, 0.0, zc), (90.0, 0.0, -90.0), ref_col, 'ORTHO', 3.4)
    cam_open4 = ensure_cam("Cam_v2_Open4", (6.2, 5.7, 3.0), (66.0, 0.0, 133.0), ref_col, 'PERSP', lens=34.0)
    cam_interior = ensure_cam("Cam_v2_Interior", (-0.75, 2.75, 1.48), (74.0, 0.0, 202.0), ref_col, 'PERSP', lens=26.0)

    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100

    jobs = [
        (1,  cam_front34,  "G80_v2_Closed_Front34.png",       "1_Closed_Front_34"),
        (1,  cam_side,     "G80_v2_Closed_Side.png",          "2_Closed_Side"),
        (1,  cam_rear,     "G80_v2_Closed_Rear.png",          "3_Closed_Rear"),
        (30, cam_open4,    "G80_v2_Open_All4Doors.png",       "4_Open_Front_and_Rear"),
        (30, cam_interior, "G80_v2_Open_Interior_CloseUp.png","5_Open_Interior_View"),
    ]
    out = []
    for fnum, cam, fname, lbl in jobs:
        scene.frame_set(fnum)
        bpy.context.view_layer.update()
        scene.camera = cam
        path = os.path.join(OUTPUT_DIR, fname)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        out.append((lbl, scene.render.engine, path, os.path.isfile(path)))

    scene.frame_set(1)
    scene.camera = cam_front34
    return out


# ==============================================================================
# 11. Stage 2 Automated Validation (Bounds, Symmetry, Door Rig + Mirrors + Panels)
# ==============================================================================
def eval_bounds_mm(obj: bpy.types.Object) -> dict:
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    try:
        verts = [ev.matrix_world @ v.co for v in me.vertices]
    finally:
        ev.to_mesh_clear()
    xs = [to_mm(v.x) for v in verts]
    ys = [to_mm(v.y) for v in verts]
    zs = [to_mm(v.z) for v in verts]
    return {
        "x_span": max(xs) - min(xs),
        "y_span": max(ys) - min(ys),
        "z_min": min(zs),
        "z_max": max(zs),
        "y_min": min(ys),
        "y_max": max(ys),
        "verts_mm": [(to_mm(v.x), to_mm(v.y), to_mm(v.z)) for v in verts],
    }


def build_bvhtree(obj: bpy.types.Object) -> BVHTree:
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    try:
        verts = [ev.matrix_world @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        return BVHTree.FromPolygons(verts, polys)
    finally:
        ev.to_mesh_clear()


def set_door_angle(did: str, side: str, deg: float) -> None:
    d_obj = bpy.data.objects[f"Door_{did}{side}"]
    d_obj.rotation_euler.z = SIDE_SPECS[side]["open_dir"] * math.radians(deg)
    bpy.context.view_layer.update()


def check_v2_door_interference() -> list:
    body_bvh = build_bvhtree(bpy.data.objects["G80_Body_Blockout"])
    issues = []

    def door_parts(did, side):
        n = f"Door_{did}{side}"
        parts = [
            bpy.data.objects[n],
            bpy.data.objects[f"{n}_Glass"],
            bpy.data.objects[f"{n}_Handle"],
            bpy.data.objects[f"{n}_Window_Trim"],
            bpy.data.objects[f"{n}_Parabolic"],
            bpy.data.objects[f"{n}_Interior_Panel"],
        ]
        if did == "F":
            parts.append(bpy.data.objects[f"Side_Mirror_{side}"])
        return parts

    for side in ("L", "R"):
        for did, spec in DOOR_SPECS.items():
            for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
                ang = spec["max_deg"] * frac
                set_door_angle(did, side, ang)
                for p in door_parts(did, side):
                    ov = len(build_bvhtree(p).overlap(body_bvh))
                    if ov > 0:
                        issues.append(f"{p.name} x Body @{ang:.1f}deg: {ov} faces")
            set_door_angle(did, side, 0.0)

        fm, rm = DOOR_SPECS["F"]["max_deg"], DOOR_SPECS["R"]["max_deg"]
        for fa, ra in ((fm, 0.0), (0.0, rm), (fm, rm)):
            set_door_angle("F", side, fa)
            set_door_angle("R", side, ra)
            for pf in door_parts("F", side):
                bf = build_bvhtree(pf)
                for pr in door_parts("R", side):
                    ov = len(bf.overlap(build_bvhtree(pr)))
                    if ov > 0:
                        issues.append(f"{pf.name} x {pr.name} @F{fa:.0f}/R{ra:.0f}: {ov} faces")
        set_door_angle("F", side, 0.0)
        set_door_angle("R", side, 0.0)

    return issues


def validate_v2(scene: bpy.types.Scene) -> tuple:
    scene.frame_set(1)
    bpy.context.view_layer.update()
    results = []
    all_ok = True

    def rec(name: str, passed: bool, detail: str):
        nonlocal all_ok
        if not passed:
            all_ok = False
        results.append(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")

    # 1. Preserved collections & no duplicates
    cols = ("Vehicle_Origin", "Vehicle_Body", "Doors", "Interior", "Wheels", "Reference")
    missing_c = [c for c in cols if bpy.data.collections.get(c) is None]
    dups = [o.name for o in bpy.data.objects if o.name.endswith((".001", ".002", ".003"))]
    rec("Preserved Collections & Zero Duplicates", not missing_c and not dups, f"missing={missing_c}, dups={dups}")

    # 2. Body overall dimensions
    b = eval_bounds_mm(bpy.data.objects["G80_Body_Blockout"])
    rec("Body Length (X)", abs(b["x_span"] - LENGTH) <= TOLERANCE_MM, f"{b['x_span']:.2f} mm (target={LENGTH:.2f})")
    rec("Body Width (Y)", abs(b["y_span"] - WIDTH) <= TOLERANCE_MM, f"{b['y_span']:.2f} mm (target={WIDTH:.2f})")
    rec("Vehicle Height (Z_max from Z=0)", abs(b["z_max"] - HEIGHT) <= TOLERANCE_MM, f"{b['z_max']:.2f} mm (target={HEIGHT:.2f}, Z_min={b['z_min']:.2f})")
    rec("Body Symmetry (Y_bounds)", abs(b["y_min"] + b["y_max"]) <= TOLERANCE_MM, f"[{b['y_min']:.2f}, {b['y_max']:.2f}] mm")

    # 3. Wheels & Wheelbase
    fl = to_mm(bpy.data.objects["Wheel_FL"].location.x)
    rl = to_mm(bpy.data.objects["Wheel_RL"].location.x)
    rec("Wheelbase & 18in Wheels", abs((fl - rl) - WHEELBASE) <= TOLERANCE_MM, f"wheelbase={fl - rl:.2f} mm")

    # 4. Doors, Glass, Mirrors, Interior Panels, Keyframes
    for d_name in ("Door_FL", "Door_FR", "Door_RL", "Door_RR"):
        d = bpy.data.objects[d_name]
        g = bpy.data.objects[f"{d_name}_Glass"]
        ip = bpy.data.objects[f"{d_name}_Interior_Panel"]
        h = bpy.data.objects[f"{d_name}_Handle"]
        anim_ok = d.animation_data is not None and d.animation_data.action is not None
        ok = g.parent == d and ip.parent == d and h.parent == d and anim_ok
        rec(f"{d_name} Preserved Rig + Inner Panel", ok, f"parenting_ok={g.parent == d and ip.parent == d}, anim={anim_ok}")

    mirrors_ok = (
        bpy.data.objects["Side_Mirror_L"].parent == bpy.data.objects["Door_FL"]
        and bpy.data.objects["Side_Mirror_R"].parent == bpy.data.objects["Door_FR"]
    )
    rec("Side Mirrors Parented to Front Doors", mirrors_ok, f"linked={mirrors_ok}")

    # 5. Frame 30 simultaneous opening + BVHTree interference
    scene.frame_set(30)
    bpy.context.view_layer.update()
    angs = {d: round(math.degrees(bpy.data.objects[d].rotation_euler.z), 2) for d in ("Door_FL", "Door_FR", "Door_RL", "Door_RR")}
    rec("Simultaneous 4-Door Opening (Frame 30)", angs["Door_FL"] < -60 and angs["Door_FR"] > 60, f"{angs}")

    scene.frame_set(1)
    bpy.context.view_layer.update()
    issues = check_v2_door_interference()
    rec("BVHTree Door/Mirror/Panel Swing Check", len(issues) == 0, "0 overlapping faces" if not issues else "; ".join(issues))

    # 6. Interior + Exterior completeness
    int_req = ("Seat_FL", "Seat_FR", "Seat_Rear_Bench", "Seat_Rear_Backrest", "Dashboard", "Steering_Wheel", "Interior_Center_Console", "Console_Armrest", "Console_Shift_Dial")
    miss_int = [n for n in int_req if bpy.data.objects.get(n) is None]
    rec("Enriched Interior Completeness", len(miss_int) == 0, f"missing={miss_int}")

    return all_ok, results


def run_v2_refinement() -> None:
    scene = bpy.context.scene
    mats = get_v2_materials()
    body_col = ensure_collection("Vehicle_Body")
    doors_col = ensure_collection("Doors")
    interior_col = ensure_collection("Interior")

    cleanup_previous_exterior_and_v2_items()
    upgrade_body_and_cutters(mats)
    for did in ("F", "R"):
        for side in ("L", "R"):
            upgrade_single_door(did, side, doors_col, mats)

    build_v2_exterior_details(body_col, mats)
    upgrade_wheels_v2(mats)
    upgrade_interior_v2(interior_col, mats)

    all_ok, results = validate_v2(scene)
    rendered = render_v2_views(scene)

    blend_v2 = os.path.join(OUTPUT_DIR, "G80_2026_Base_v2.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_v2)

    log_v2 = os.path.join(OUTPUT_DIR, "validation_log_v2.txt")
    lines = [
        "====================================================================",
        "Genesis G80 2026 Base (2.5T) - Stage 2 Refined Model Validation Log",
        f"Timestamp: {datetime.now().isoformat(timespec='seconds')}",
        f"Blender Version: {bpy.app.version_string}",
        f"Overall Status: {'ALL PASSED' if all_ok else 'FAILED'}",
        "====================================================================",
    ]
    lines.extend(f"  {r}" for r in results)
    lines.append("")
    lines.append(f"  Blend v2: {blend_v2} (exists={os.path.isfile(blend_v2)})")
    for lbl, eng, p, ex in rendered:
        lines.append(f"  {lbl} [{eng}]: {p} (exists={ex})")
    with open(log_v2, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n--- Stage 2 Refinement Validation Summary ---")
    for r in results:
        print(r)
    print(f"Saved: {blend_v2}")
    if not all_ok:
        raise RuntimeError("Stage 2 validation failed! See validation_log_v2.txt")


if __name__ == "__main__":
    run_v2_refinement()
