"""
Genesis G80 2026 Base (2.5 Turbo Standard) - Stage 1 Blockout + 4-Door Opening System & Interior
Target Environment: Blender 4.x (1 Blender Unit = 1 m, UI display in mm)
Coordinate System: +X = Forward, Y = Width (+Y Left / -Y Right), +Z = Up (Ground Z = 0)

Integrates:
- DeepSeek technical architecture (unit scale, coordinate axes, collections, ortho views, validation)
- Base Blender Python structure (mm constants, ensure_collection, create_wheel, Origin & Axle empties)
- Door rig engineering (outer-corner Z-axis hinge pivots, panel gaps, glass & handle parenting,
  hollowed cabin + true Boolean door openings, keyframe animation, BVHTree interference verification)
- Simple LHD interior (floor/console, front seats, rear bench, dashboard, steering wheel)
"""

import math
import os
from datetime import datetime

import bmesh
import bpy
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree


# ==============================================================================
# 1. Vehicle Specifications (mm)
# ==============================================================================
# Confirmed 2026 Genesis G80 Base (2.5T Standard) specifications
LENGTH = 5005.0          # mm - Overall length
WIDTH = 1925.0           # mm - Overall width
HEIGHT = 1465.0          # mm - Overall height from ground (Z = 0)
WHEELBASE = 3010.0       # mm - Front-to-rear axle distance
TIRE_WIDTH = 245.0       # mm - 245/50R18 section width
TIRE_RADIUS = 351.0      # mm - 245/50R18 outer radius (OD ~702 mm)
RIM_DIAMETER = 457.2     # mm - 18-inch rim (18 * 25.4 mm)
RIM_RADIUS = RIM_DIAMETER * 0.5  # 228.6 mm

# Provisional / Temporary parameters (NOT confirmed 18-inch base trim specs)
TRACK_FRONT = 1630.0     # mm [PROVISIONAL: 20-inch spec reference; update when 18-inch confirmed]
TRACK_REAR = 1637.0      # mm [PROVISIONAL: 20-inch spec reference; update when 18-inch confirmed]
GROUND_CLEARANCE = 140.0 # mm [PROVISIONAL: temporary underbody ground clearance]
OVERHANG_OFFSET_X = 0.0  # mm [PROVISIONAL: symmetric overhangs (997.5 mm F/R) until blueprint aligned]
RIM_WIDTH = 203.2        # mm [PROVISIONAL: 8.0J rim width placeholder for 245 tire]

# Derived positions (mm)
AXLE_FRONT_X = WHEELBASE * 0.5    # +1505.0 mm
AXLE_REAR_X = -WHEELBASE * 0.5    # -1505.0 mm
WHEEL_CENTER_Z = TIRE_RADIUS      # +351.0 mm (tire bottom sits at Z = 0)
HALF_WIDTH = WIDTH * 0.5          # 962.5 mm
HALF_LENGTH = LENGTH * 0.5        # 2502.5 mm

# Door & Cabin Parameters (mm, PROVISIONAL blockout door proportions)
DOOR_GAP = 5.0           # mm - Panel gap around each door
DOOR_PANEL_THICK = 68.0  # mm - Lower door shell thickness
DOOR_FRAME_THICK = 42.0  # mm - Upper window frame thickness
DOOR_SILL_Z = 245.0      # mm - Door bottom height above ground (leaves rocker sill 140..240 mm)
DOOR_BELT_Z = 950.0      # mm - Beltline height
ROOF_CANTRAIL = 45.0     # mm - Roof rail thickness kept on body above door frame
FRAME_POST_W = 48.0      # mm - Window frame post width
GLASS_THICK = 6.0        # mm - Door glass thickness

DOOR_SPECS = {
    # x_front = hinge X (front edge), x_rear = latch X (rear edge), max_deg = outward opening limit
    "F": {"x_front": 945.0, "x_rear": -85.0, "max_deg": 65.0, "label": "Front"},
    "R": {"x_front": -160.0, "x_rear": -970.0, "max_deg": 68.0, "label": "Rear"},
}
SIDE_SPECS = {
    # +Y = Left (LHD Driver side), -Y = Right (Passenger side)
    # Outward Z-rotation sign in +X=Front, +Y=Left, +Z=Up: Left=-1, Right=+1
    "L": {"y_sign": +1.0, "open_dir": -1.0, "label": "Left"},
    "R": {"y_sign": -1.0, "open_dir": +1.0, "label": "Right"},
}

TOLERANCE_MM = 0.5


def mm(value_mm: float) -> float:
    """Convert millimeters to Blender internal units (meters, 1 BU = 1 m)."""
    return value_mm * 0.001


def to_mm(value_m: float) -> float:
    """Convert Blender internal units (meters) to millimeters."""
    return value_m * 1000.0


# ==============================================================================
# 2. Paths & Scene Management
# ==============================================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, os.pardir))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "Output")
REFERENCE_DIR = os.path.join(PROJECT_ROOT, "Reference")

MANAGED_COLLECTIONS = (
    "Vehicle_Origin",
    "Vehicle_Body",
    "Doors",
    "Interior",
    "Wheels",
    "Reference",
)


def ensure_directories() -> None:
    """Ensure project folders exist on disk."""
    for folder in ("Vehicle_Body", "Wheels", "Reference", "Scripts", "Output"):
        os.makedirs(os.path.join(PROJECT_ROOT, folder), exist_ok=True)


def setup_units(scene: bpy.types.Scene) -> None:
    """Configure Blender Metric system with 1 BU = 1 m and UI unit in mm."""
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'MILLIMETERS'


def ensure_collection(name: str, parent: bpy.types.Collection = None) -> bpy.types.Collection:
    """Get or create a Blender collection and link it under parent (or Scene Collection)."""
    if parent is None:
        parent = bpy.context.scene.collection

    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)

    if col.name not in parent.children:
        parent.children.link(col)
        bpy.context.view_layer.update()

    return col


def cleanup_managed_scene(scene: bpy.types.Scene) -> None:
    """Remove previously generated managed collections/objects so re-runs never duplicate."""
    objects_to_remove = set()
    for col_name in MANAGED_COLLECTIONS:
        col = bpy.data.collections.get(col_name)
        if col is not None:
            for obj in list(col.objects):
                objects_to_remove.add(obj)

    for obj in objects_to_remove:
        bpy.data.objects.remove(obj, do_unlink=True)

    for col_name in MANAGED_COLLECTIONS:
        col = bpy.data.collections.get(col_name)
        if col is not None:
            bpy.data.collections.remove(col)

    for default_name in ("Cube", "Light", "Camera"):
        default_obj = bpy.data.objects.get(default_name)
        if default_obj is not None:
            bpy.data.objects.remove(default_obj, do_unlink=True)

    for block_collection in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.actions,
    ):
        for item in list(block_collection):
            if item.users == 0:
                block_collection.remove(item)


# ==============================================================================
# 3. Materials
# ==============================================================================
def _find_socket(node, identifier_or_name: str):
    """Find a node input socket by locale-independent identifier first, then name."""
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
    """Create a Principled BSDF material compatible with Blender 4.x EEVEE Next (locale-safe)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is not None:
        for sock_id, val in (
            ("Base Color", rgba),
            ("Roughness", roughness),
            ("Metallic", metallic),
        ):
            sock = _find_socket(bsdf, sock_id)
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


def build_materials() -> dict:
    """Create clean materials for body, chrome, LEDs, doors, glass, interior, and 18in wheels."""
    return {
        "body": get_or_create_material("Mat_G80_Body", (0.24, 0.29, 0.36, 1.0), roughness=0.26, metallic=0.45),
        "door": get_or_create_material("Mat_G80_Door", (0.25, 0.30, 0.37, 1.0), roughness=0.26, metallic=0.45),
        "chrome": get_or_create_material("Mat_G80_Chrome", (0.88, 0.90, 0.93, 1.0), roughness=0.10, metallic=1.0),
        "grille_black": get_or_create_material("Mat_Grille_Black", (0.03, 0.03, 0.035, 1.0), roughness=0.55, metallic=0.20),
        "lamp_housing": get_or_create_material("Mat_Lamp_Housing", (0.05, 0.05, 0.06, 1.0), roughness=0.30, metallic=0.30),
        "headlamp_led": get_or_create_material(
            "Mat_Headlamp_LED", (0.95, 0.98, 1.0, 1.0), roughness=0.10,
            emission_color=(0.95, 0.98, 1.0, 1.0), emission_strength=4.5,
        ),
        "taillamp_red": get_or_create_material(
            "Mat_Taillamp_Red", (0.78, 0.04, 0.04, 1.0), roughness=0.12,
            emission_color=(0.95, 0.05, 0.05, 1.0), emission_strength=3.8,
        ),
        "glass": get_or_create_material(
            "Mat_G80_Glass", (0.55, 0.68, 0.78, 1.0), roughness=0.05, metallic=0.0, transmission=0.75, alpha=0.42
        ),
        "handle": get_or_create_material("Mat_G80_Handle", (0.84, 0.86, 0.89, 1.0), roughness=0.14, metallic=0.92),
        "hinge": get_or_create_material("Mat_G80_Hinge", (0.18, 0.20, 0.23, 1.0), roughness=0.40, metallic=0.85),
        "tire": get_or_create_material("Mat_Tire_Rubber", (0.06, 0.06, 0.07, 1.0), roughness=0.82),
        "rim_diamond": get_or_create_material("Mat_Rim_DiamondCut", (0.86, 0.88, 0.91, 1.0), roughness=0.14, metallic=0.95),
        "rim_dark": get_or_create_material("Mat_Rim_DarkInner", (0.14, 0.15, 0.18, 1.0), roughness=0.34, metallic=0.85),
        "brake_disc": get_or_create_material("Mat_Brake_Disc", (0.58, 0.60, 0.63, 1.0), roughness=0.28, metallic=0.92),
        "brake_caliper": get_or_create_material("Mat_Brake_Caliper", (0.22, 0.24, 0.28, 1.0), roughness=0.35, metallic=0.75),
        "interior_dark": get_or_create_material("Mat_Interior_Dark", (0.12, 0.12, 0.14, 1.0), roughness=0.85),
        "interior_seat": get_or_create_material("Mat_Interior_Seat", (0.26, 0.20, 0.17, 1.0), roughness=0.68),
        "ground": get_or_create_material("Mat_Ground_Ref", (0.82, 0.84, 0.86, 1.0), roughness=0.92),
    }


# ==============================================================================
# 4. Shared Body Profile Math (Keeps Body, Cutters, Doors & Glass Aligned)
# ==============================================================================
# Stations along X (mm), strictly ascending from rear (-2502.5) to front (+2502.5).
# (x_mm, z_bot_mm, z_mid_mm, z_top_mm, y_bot_mm, y_mid_mm, y_top_mm)
ARCH_Z = TIRE_RADIUS * 2.0 + 63.0  # 765.0 mm wheel-well clearance above 702 mm tire
BODY_STATIONS_MM = [
    (-HALF_LENGTH + OVERHANG_OFFSET_X, 240.0,            860.0, 900.0,  780.0, 860.0,      800.0),
    (-2350.0 + OVERHANG_OFFSET_X,      GROUND_CLEARANCE, 940.0, 980.0,  900.0, 950.0,      880.0),
    (-1965.0 + OVERHANG_OFFSET_X,      GROUND_CLEARANCE, 950.0, 990.0,  930.0, HALF_WIDTH, 890.0),
    (-1885.0 + OVERHANG_OFFSET_X,      ARCH_Z,           950.0, 995.0,  935.0, HALF_WIDTH, 885.0),
    (-1125.0 + OVERHANG_OFFSET_X,      ARCH_Z,           955.0, 1265.0, 935.0, HALF_WIDTH, 790.0),
    (-1045.0 + OVERHANG_OFFSET_X,      GROUND_CLEARANCE, 955.0, 1310.0, 935.0, HALF_WIDTH, 775.0),
    (-700.0 + OVERHANG_OFFSET_X,       GROUND_CLEARANCE, 960.0, 1445.0, 940.0, HALF_WIDTH, 730.0),
    (0.0 + OVERHANG_OFFSET_X,          GROUND_CLEARANCE, 960.0, HEIGHT, 940.0, HALF_WIDTH, 725.0),
    (420.0 + OVERHANG_OFFSET_X,        GROUND_CLEARANCE, 955.0, 1450.0, 940.0, HALF_WIDTH, 730.0),
    (1045.0 + OVERHANG_OFFSET_X,       GROUND_CLEARANCE, 940.0, 980.0,  935.0, HALF_WIDTH, 885.0),
    (1125.0 + OVERHANG_OFFSET_X,       ARCH_Z,           935.0, 975.0,  935.0, HALF_WIDTH, 885.0),
    (1885.0 + OVERHANG_OFFSET_X,       ARCH_Z,           900.0, 935.0,  930.0, HALF_WIDTH, 860.0),
    (1965.0 + OVERHANG_OFFSET_X,       GROUND_CLEARANCE, 890.0, 925.0,  925.0, 955.0,      850.0),
    (2350.0 + OVERHANG_OFFSET_X,       GROUND_CLEARANCE, 810.0, 850.0,  870.0, 910.0,      810.0),
    (HALF_LENGTH + OVERHANG_OFFSET_X,  180.0,            740.0, 780.0,  720.0, 800.0,      720.0),
]


def interp_body_station(x_mm: float) -> dict:
    """Linearly interpolate body cross-section values (z_bot, z_mid, z_top, y_bot, y_mid, y_top) at x_mm."""
    pts = BODY_STATIONS_MM
    if x_mm <= pts[0][0]:
        s = pts[0]
        return {"z_bot": s[1], "z_mid": s[2], "z_top": s[3], "y_bot": s[4], "y_mid": s[5], "y_top": s[6]}
    if x_mm >= pts[-1][0]:
        s = pts[-1]
        return {"z_bot": s[1], "z_mid": s[2], "z_top": s[3], "y_bot": s[4], "y_mid": s[5], "y_top": s[6]}

    for i in range(len(pts) - 1):
        x0 = pts[i][0]
        x1 = pts[i + 1][0]
        if x0 <= x_mm <= x1:
            t = (x_mm - x0) / (x1 - x0) if x1 != x0 else 0.0
            vals = [pts[i][k] + t * (pts[i + 1][k] - pts[i][k]) for k in range(1, 7)]
            return {
                "z_bot": vals[0], "z_mid": vals[1], "z_top": vals[2],
                "y_bot": vals[3], "y_mid": vals[4], "y_top": vals[5],
            }
    raise RuntimeError(f"Interpolation failed for x_mm={x_mm}")


def outer_y_at_xz(x_mm: float, z_mm: float) -> float:
    """Compute outer body half-width Y (mm) at given (x_mm, z_mm) matching body tumblehome."""
    st = interp_body_station(x_mm)
    if z_mm <= st["z_mid"]:
        denom = max(st["z_mid"] - st["z_bot"], 1.0)
        t = max(0.0, min(1.0, (z_mm - st["z_bot"]) / denom))
        return st["y_bot"] + t * (st["y_mid"] - st["y_bot"])
    denom = max(st["z_top"] - st["z_mid"], 1.0)
    t = max(0.0, min(1.0, (z_mm - st["z_mid"]) / denom))
    return st["y_mid"] + t * (st["y_top"] - st["y_mid"])


# ==============================================================================
# 5. Origin, Reference Axes, Ground & Blueprint Placeholders
# ==============================================================================
def create_empty(
    name: str,
    location_m: tuple,
    collection: bpy.types.Collection,
    display_type: str = 'PLAIN_AXES',
    display_size: float = 0.35,
    rotation_euler: tuple = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    """Create an Empty object inside the specified collection."""
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = display_type
    empty.empty_display_size = display_size
    empty.location = Vector(location_m)
    empty.rotation_euler = Euler(rotation_euler, 'XYZ')
    collection.objects.link(empty)
    return empty


def create_reference_elements(
    origin_col: bpy.types.Collection,
    ref_col: bpy.types.Collection,
    mats: dict,
) -> None:
    """Create Vehicle_Origin, Axle_Front/Rear, overall spec bounds, ground plane, and blueprint slots."""
    create_empty(
        name="Vehicle_Origin",
        location_m=(0.0, 0.0, 0.0),
        collection=origin_col,
        display_type='PLAIN_AXES',
        display_size=0.6,
    )

    create_empty(
        name="Axle_Front",
        location_m=(mm(AXLE_FRONT_X), 0.0, mm(WHEEL_CENTER_Z)),
        collection=ref_col,
        display_type='ARROWS',
        display_size=0.45,
    )
    create_empty(
        name="Axle_Rear",
        location_m=(mm(AXLE_REAR_X), 0.0, mm(WHEEL_CENTER_Z)),
        collection=ref_col,
        display_type='ARROWS',
        display_size=0.45,
    )

    # Overall Spec Envelope Wireframe (5005 x 1925 x 1465 mm from Z=0 to Z=1465 mm)
    bounds_mesh = bpy.data.meshes.new("G80_Overall_Bounds_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((mm(LENGTH), mm(WIDTH), mm(HEIGHT))), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((mm(OVERHANG_OFFSET_X), 0.0, mm(HEIGHT * 0.5))), verts=bm.verts)
    bm.to_mesh(bounds_mesh)
    bm.free()

    bounds_obj = bpy.data.objects.new("G80_Overall_Bounds", bounds_mesh)
    bounds_obj.display_type = 'WIRE'
    bounds_obj.hide_render = True
    ref_col.objects.link(bounds_obj)

    # Ground Reference Plane at Z = 0
    ground_mesh = bpy.data.meshes.new("Ground_Plane_Ref_Mesh")
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=10, y_segments=10, size=5.0)
    bm_g.to_mesh(ground_mesh)
    bm_g.free()

    ground_obj = bpy.data.objects.new("Ground_Plane_Ref", ground_mesh)
    ground_obj.location = Vector((0.0, 0.0, 0.0))
    ground_obj.data.materials.append(mats["ground"])
    ref_col.objects.link(ground_obj)

    # Blueprint Image Empty placeholders
    bp_specs = [
        ("Blueprint_Front", (mm(-3200.0), 0.0, mm(HEIGHT * 0.5)), (math.radians(90.0), 0.0, math.radians(90.0)), mm(WIDTH)),
        ("Blueprint_Rear",  (mm(3200.0), 0.0, mm(HEIGHT * 0.5)),  (math.radians(90.0), 0.0, math.radians(-90.0)), mm(WIDTH)),
        ("Blueprint_Side",  (0.0, mm(2000.0), mm(HEIGHT * 0.5)),  (math.radians(90.0), 0.0, 0.0), mm(LENGTH)),
    ]
    for bp_name, loc, rot, disp_size in bp_specs:
        bp = create_empty(
            name=bp_name,
            location_m=loc,
            collection=ref_col,
            display_type='IMAGE',
            display_size=disp_size,
            rotation_euler=rot,
        )
        bp.hide_render = True


# ==============================================================================
# 6. Vehicle Body Shell (Hollowed Cabin + True 4-Door Openings)
# ==============================================================================
def build_prism_from_xz_loop(
    name: str,
    xz_points_mm: list,
    y_min_mm: float,
    y_max_mm: float,
    collection: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a closed watertight mesh by extruding a 2D (x, z) polygon along [y_min, y_max]."""
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()

    v_left = [bm.verts.new((mm(x), mm(y_max_mm), mm(z))) for x, z in xz_points_mm]
    v_right = [bm.verts.new((mm(x), mm(y_min_mm), mm(z))) for x, z in xz_points_mm]

    n = len(xz_points_mm)
    bm.faces.new(v_left)
    bm.faces.new(list(reversed(v_right)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_left[i], v_right[i], v_right[j], v_left[j]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def door_outer_contour_xz(did: str) -> list:
    """
    Return the ordered (x_mm, z_mm) counter-clockwise polygon (viewed from +Y)
    for door `did` ('F' or 'R'), following the G80 roofline minus ROOF_CANTRAIL.
    """
    spec = DOOR_SPECS[did]
    xf = spec["x_front"]
    xr = spec["x_rear"]

    def roof_z(x):
        return interp_body_station(x)["z_top"] - ROOF_CANTRAIL

    if did == "F":
        # Follows roof front bend at x=420 mm so frame never pokes above sloped A-pillar
        return [
            (xr, DOOR_SILL_Z),
            (xf, DOOR_SILL_Z),
            (xf, max(DOOR_BELT_Z + 55.0, roof_z(xf))),
            (420.0, roof_z(420.0)),
            (xr, roof_z(xr)),
        ]
    # Rear door follows roof rear header bend at x=-700 mm
    return [
        (xr, DOOR_SILL_Z),
        (xf, DOOR_SILL_Z),
        (xf, roof_z(xf)),
        (-700.0, roof_z(-700.0)),
        (xr, roof_z(xr)),
    ]


def build_cabin_void_cutter(ref_col: bpy.types.Collection) -> bpy.types.Object:
    """
    Create the interior cabin void cutter so opening any door reveals a real hollow
    passenger compartment while preserving floor pan, pillars, and roof cantrails.
    """
    # Keep >= 65 mm roof thickness, >= 100 mm floor/rocker thickness, >= 65 mm side wall thickness
    stations_x = (-980.0, -700.0, 0.0, 420.0, 955.0)
    z_floor = DOOR_SILL_Z + 10.0  # 255 mm floor pan top

    mesh = bpy.data.meshes.new("Cabin_Void_Cutter_Mesh")
    bm = bmesh.new()

    rings = []
    for x_mm in stations_x:
        st = interp_body_station(x_mm)
        z_ceil = max(DOOR_BELT_Z + 40.0, st["z_top"] - 70.0)
        y_low = st["y_bot"] - 110.0
        y_mid = st["y_mid"] - 75.0
        y_top = st["y_top"] - 70.0
        z_mid = min(st["z_mid"], z_ceil - 20.0)
        ring = [
            bm.verts.new((mm(x_mm), mm(-y_low), mm(z_floor))),
            bm.verts.new((mm(x_mm), mm(y_low),  mm(z_floor))),
            bm.verts.new((mm(x_mm), mm(y_mid),  mm(z_mid))),
            bm.verts.new((mm(x_mm), mm(y_top),  mm(z_ceil))),
            bm.verts.new((mm(x_mm), mm(-y_top), mm(z_ceil))),
            bm.verts.new((mm(x_mm), mm(-y_mid), mm(z_mid))),
        ]
        rings.append(ring)

    for idx in range(len(rings) - 1):
        r0, r1 = rings[idx], rings[idx + 1]
        for j in range(6):
            j_next = (j + 1) % 6
            bm.faces.new((r0[j], r1[j], r1[j_next], r0[j_next]))

    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Cabin_Void_Cutter", mesh)
    obj.display_type = 'WIRE'
    obj.hide_render = True
    ref_col.objects.link(obj)
    bpy.context.view_layer.update()
    obj.hide_set(True)
    return obj


def build_door_opening_cutter(did: str, side: str, ref_col: bpy.types.Collection) -> bpy.types.Object:
    """Create a through-wall Boolean cutter for one door opening (outer skin into cabin void)."""
    s = SIDE_SPECS[side]["y_sign"]
    contour = door_outer_contour_xz(did)
    # Expand outward by DOOR_GAP in (X, Z) relative to contour centroid
    cx = sum(p[0] for p in contour) / len(contour)
    cz = sum(p[1] for p in contour) / len(contour)
    expanded = []
    for px, pz in contour:
        nx = px + (DOOR_GAP if px >= cx else -DOOR_GAP)
        nz = pz + (DOOR_GAP if pz >= cz else -DOOR_GAP)
        expanded.append((nx, nz))

    y_vals = sorted((s * 620.0, s * (HALF_WIDTH + 60.0)))
    cutter = build_prism_from_xz_loop(
        name=f"Door_Cutter_{did}{side}",
        xz_points_mm=expanded,
        y_min_mm=y_vals[0],
        y_max_mm=y_vals[1],
        collection=ref_col,
    )
    cutter.display_type = 'WIRE'
    cutter.hide_render = True
    bpy.context.view_layer.update()
    cutter.hide_set(True)
    return cutter


def create_body_blockout(
    body_col: bpy.types.Collection,
    ref_col: bpy.types.Collection,
    mats: dict,
) -> bpy.types.Object:
    """
    Create Genesis G80 2026 Stage-1 body shell with Mirror_Y, hollowed passenger cabin,
    and 4 real Boolean door openings.
    """
    mesh = bpy.data.meshes.new("G80_Body_Blockout_Mesh")
    bm = bmesh.new()

    rings = []
    for x_mm, z_bot, z_mid, z_top, y_bot, y_mid, y_top in BODY_STATIONS_MM:
        v_bot_c = bm.verts.new((mm(x_mm), 0.0,       mm(z_bot)))
        v_bot_o = bm.verts.new((mm(x_mm), mm(y_bot), mm(z_bot)))
        v_mid_o = bm.verts.new((mm(x_mm), mm(y_mid), mm(z_mid)))
        v_top_o = bm.verts.new((mm(x_mm), mm(y_top), mm(z_top)))
        v_top_c = bm.verts.new((mm(x_mm), 0.0,       mm(z_top)))
        rings.append([v_bot_c, v_bot_o, v_mid_o, v_top_o, v_top_c])

    for idx in range(len(rings) - 1):
        r0 = rings[idx]
        r1 = rings[idx + 1]
        for j in range(4):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))

    r_rear = rings[0]
    bm.faces.new((r_rear[0], r_rear[4], r_rear[3], r_rear[1]))
    bm.faces.new((r_rear[1], r_rear[3], r_rear[2]))

    r_front = rings[-1]
    bm.faces.new((r_front[0], r_front[1], r_front[3], r_front[4]))
    bm.faces.new((r_front[1], r_front[2], r_front[3]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    body_obj = bpy.data.objects.new("G80_Body_Blockout", mesh)
    body_obj.location = Vector((0.0, 0.0, 0.0))
    body_obj.data.materials.append(mats["body"])
    body_col.objects.link(body_obj)

    # 1. Symmetric Mirror_Y
    mirror_mod = body_obj.modifiers.new(name="Mirror_Y", type='MIRROR')
    mirror_mod.use_axis = (False, True, False)
    mirror_mod.use_clip = True
    mirror_mod.use_mirror_merge = True
    mirror_mod.merge_threshold = 0.0005

    # 2. Hollow interior cabin cavity
    cabin_void = build_cabin_void_cutter(ref_col)
    void_mod = body_obj.modifiers.new(name="Cut_Cabin_Void", type='BOOLEAN')
    void_mod.operation = 'DIFFERENCE'
    void_mod.solver = 'EXACT'
    void_mod.object = cabin_void

    # 3. Four independent door openings cut right into the hollowed cabin
    for did in ("F", "R"):
        for side in ("L", "R"):
            cutter = build_door_opening_cutter(did, side, ref_col)
            c_mod = body_obj.modifiers.new(name=f"Cut_Door_{did}{side}", type='BOOLEAN')
            c_mod.operation = 'DIFFERENCE'
            c_mod.solver = 'EXACT'
            c_mod.object = cutter

    # Smooth shading with sharp angle split keeps curved fenders clean while preserving creases
    for poly in body_obj.data.polygons:
        poly.use_smooth = True
    es_mod = body_obj.modifiers.new(name="EdgeSplit_Body", type='EDGE_SPLIT')
    es_mod.split_angle = math.radians(32.0)

    return body_obj


def parabolic_z_mm(x_mm: float) -> float:
    """Graceful Genesis parabolic side character line Z(x) arching from front to rear lamps."""
    # Starts ~865 at X=+1970, peaks ~905 near X=+1350, gently slopes down to ~838 at X=-2120
    t = (x_mm - 1350.0) / 3470.0
    return 905.0 - 67.0 * (t * t)


def add_extruded_strip(
    name: str,
    points_xyz_mm: list,
    width_z_mm: float,
    depth_normal_mm: float,
    normal_axis: str,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    parent: bpy.types.Object = None,
    origin_mm: tuple = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    """
    Build a thin rectangular strip mesh sweeping along `points_xyz_mm` [(x,y,z), ...].
    `normal_axis`: '+X', '-X', '+Y', '-Y', '+Z' defines outward normal direction.
    """
    ox, oy, oz = origin_mm
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()

    nx, ny, nz = {
        "+X": (1.0, 0.0, 0.0),
        "-X": (-1.0, 0.0, 0.0),
        "+Y": (0.0, 1.0, 0.0),
        "-Y": (0.0, -1.0, 0.0),
        "+Z": (0.0, 0.0, 1.0),
    }[normal_axis]

    half_h = width_z_mm * 0.5
    rings = []
    for px, py, pz in points_xyz_mm:
        if normal_axis == "+Z":
            # Strip lies horizontally on hood (width along Y, thickness along Z)
            v0 = bm.verts.new((mm(px - ox), mm(py - half_h - oy), mm(pz - oz)))
            v1 = bm.verts.new((mm(px - ox), mm(py + half_h - oy), mm(pz - oz)))
            v2 = bm.verts.new((mm(px - ox), mm(py + half_h - oy), mm(pz + depth_normal_mm - oz)))
            v3 = bm.verts.new((mm(px - ox), mm(py - half_h - oy), mm(pz + depth_normal_mm - oz)))
        else:
            v0 = bm.verts.new((mm(px - ox), mm(py - oy), mm(pz - half_h - oz)))
            v1 = bm.verts.new((mm(px - ox), mm(py - oy), mm(pz + half_h - oz)))
            v2 = bm.verts.new((mm(px + nx * depth_normal_mm - ox), mm(py + ny * depth_normal_mm - oy), mm(pz + half_h - oz)))
            v3 = bm.verts.new((mm(px + nx * depth_normal_mm - ox), mm(py + ny * depth_normal_mm - oy), mm(pz - half_h - oz)))
        rings.append([v0, v1, v2, v3])

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    if parent is not None:
        obj.parent = parent
    obj.location = Vector((0.0, 0.0, 0.0))
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_crest_grille(body_col: bpy.types.Collection, mats: dict) -> None:
    """
    Build 2026 G80 shield-shaped Crest Grille:
      - Outer chrome shield frame
      - Dual-layer interior: black backing plate + outer chrome G-Matrix mesh
    """
    shield_outer = [
        (0.0, 705.0), (370.0, 682.0), (415.0, 555.0), (275.0, 345.0), (0.0, 295.0),
        (-275.0, 345.0), (-415.0, 555.0), (-370.0, 682.0),
    ]
    shield_inner = [
        (0.0, 681.0), (346.0, 660.0), (390.0, 550.0), (255.0, 360.0), (0.0, 318.0),
        (-255.0, 360.0), (-390.0, 550.0), (-346.0, 660.0),
    ]

    # 1. Outer Chrome Shield Frame
    frame_mesh = bpy.data.meshes.new("Crest_Grille_Frame_Mesh")
    bm_f = bmesh.new()
    n = len(shield_outer)
    x_back, x_front = mm(2498.0), mm(2511.0)
    vo_f = [bm_f.verts.new((x_front, mm(y), mm(z))) for y, z in shield_outer]
    vo_b = [bm_f.verts.new((x_back,  mm(y), mm(z))) for y, z in shield_outer]
    vi_f = [bm_f.verts.new((x_front, mm(y), mm(z))) for y, z in shield_inner]
    vi_b = [bm_f.verts.new((x_back,  mm(y), mm(z))) for y, z in shield_inner]
    for k in range(n):
        kn = (k + 1) % n
        bm_f.faces.new((vo_f[k], vo_f[kn], vi_f[kn], vi_f[k]))
        bm_f.faces.new((vi_b[k], vi_b[kn], vo_b[kn], vo_b[k]))
        bm_f.faces.new((vo_f[k], vo_b[k], vo_b[kn], vo_f[kn]))
        bm_f.faces.new((vi_b[k], vi_f[k], vi_f[kn], vi_b[kn]))
    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    bm_f.to_mesh(frame_mesh)
    bm_f.free()
    frame_obj = bpy.data.objects.new("Crest_Grille_Frame", frame_mesh)
    frame_obj.data.materials.append(mats["chrome"])
    body_col.objects.link(frame_obj)

    # 2. Inner Black Backing Plate
    back_mesh = bpy.data.meshes.new("Crest_Grille_Backing_Mesh")
    bm_b = bmesh.new()
    vb_f = [bm_b.verts.new((mm(2504.0), mm(y), mm(z))) for y, z in shield_inner]
    vb_b = [bm_b.verts.new((mm(2498.0), mm(y), mm(z))) for y, z in shield_inner]
    bm_b.faces.new(vb_f)
    bm_b.faces.new(list(reversed(vb_b)))
    for k in range(n):
        kn = (k + 1) % n
        bm_b.faces.new((vb_f[k], vb_b[k], vb_b[kn], vb_f[kn]))
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    bm_b.to_mesh(back_mesh)
    bm_b.free()
    back_obj = bpy.data.objects.new("Crest_Grille_Backing", back_mesh)
    back_obj.data.materials.append(mats["grille_black"])
    body_col.objects.link(back_obj)

    # 3. Outer Chrome G-Matrix Diamond Mesh Lattice
    def inside_shield(y_mm: float, z_mm: float) -> bool:
        if z_mm < 322.0 or z_mm > 678.0:
            return False
        if z_mm >= 550.0:
            max_y = 390.0 - (z_mm - 550.0) / 131.0 * 44.0
        else:
            max_y = 390.0 * ((z_mm - 318.0) / 232.0) ** 0.72
        return abs(y_mm) <= max_y - 2.0

    mesh_obj_data = bpy.data.meshes.new("Crest_Grille_Mesh_Mesh")
    bm_m = bmesh.new()
    # Clip diagonal bars inside shield bounds with fine 2 mm sampling so mesh fills to frame edge
    bar_half_w = mm(3.4)
    step = 40.0
    for slope in (0.72, -0.72):
        for c in range(-750, 950, int(step)):
            pts = []
            for y_test in range(-392, 394, 2):
                z_test = 500.0 + slope * (y_test - c)
                if inside_shield(y_test, z_test):
                    pts.append((y_test, z_test))
            if len(pts) >= 2:
                y0, z0 = pts[0]
                y1, z1 = pts[-1]
                dy, dz = y1 - y0, z1 - z0
                L = math.hypot(dy, dz)
                if L < 10.0:
                    continue
                uy, uz = -dz / L, dy / L
                xf, xb = mm(2508.5), mm(2504.5)
                v0 = bm_m.verts.new((xf, mm(y0) + uy * bar_half_w, mm(z0) + uz * bar_half_w))
                v1 = bm_m.verts.new((xf, mm(y0) - uy * bar_half_w, mm(z0) - uz * bar_half_w))
                v2 = bm_m.verts.new((xf, mm(y1) - uy * bar_half_w, mm(z1) - uz * bar_half_w))
                v3 = bm_m.verts.new((xf, mm(y1) + uy * bar_half_w, mm(z1) + uz * bar_half_w))
                v4 = bm_m.verts.new((xb, mm(y0) + uy * bar_half_w, mm(z0) + uz * bar_half_w))
                v5 = bm_m.verts.new((xb, mm(y0) - uy * bar_half_w, mm(z0) - uz * bar_half_w))
                v6 = bm_m.verts.new((xb, mm(y1) - uy * bar_half_w, mm(z1) - uz * bar_half_w))
                v7 = bm_m.verts.new((xb, mm(y1) + uy * bar_half_w, mm(z1) + uz * bar_half_w))
                bm_m.faces.new((v0, v1, v2, v3))
                bm_m.faces.new((v7, v6, v5, v4))
                bm_m.faces.new((v0, v4, v5, v1))
                bm_m.faces.new((v1, v5, v6, v2))
                bm_m.faces.new((v2, v6, v7, v3))
                bm_m.faces.new((v3, v7, v4, v0))

    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    bm_m.to_mesh(mesh_obj_data)
    bm_m.free()
    grille_mesh_obj = bpy.data.objects.new("Crest_Grille_Mesh", mesh_obj_data)
    grille_mesh_obj.data.materials.append(mats["chrome"])
    body_col.objects.link(grille_mesh_obj)


def build_g80_exterior_details(body_col: bpy.types.Collection, mats: dict) -> None:
    """
    Add 2026 Genesis G80 base trim exterior styling details:
      - Front: Crest Grille (chrome frame + mesh + black backing), Wing Emblem, Two-Line Headlamps,
               Horizontal Lower Bumper Chrome Line, Bonnet Character Lines
      - Side: Smooth Wheel Arch Lips, Parabolic Character Line (fender & quarter segments)
      - Rear: Two-Line Taillamps, center 'GENESIS' lettering only (no G80), V-shaped chrome garnish,
              hidden muffler (no visible exhaust tips)
    """
    # --- 1. Front End ---
    build_crest_grille(body_col, mats)

    # Genesis Wing Emblem on hood nose above Crest Grille (proud of nose slope)
    wing_mesh = bpy.data.meshes.new("Genesis_Wing_Emblem_Mesh")
    wing_mesh.materials.append(mats["chrome"])
    wing_mesh.materials.append(mats["grille_black"])
    bm_w = bmesh.new()
    # Left/Right swept wings
    for y_s in (1.0, -1.0):
        pts = [
            (2503.0, y_s * 22.0,  756.0),
            (2501.0, y_s * 124.0, 766.0),
            (2504.0, y_s * 102.0, 748.0),
            (2504.0, y_s * 22.0,  744.0),
        ]
        vf = [bm_w.verts.new((mm(x + 9.0), mm(y), mm(z))) for x, y, z in pts]
        vb = [bm_w.verts.new((mm(x), mm(y), mm(z))) for x, y, z in pts]
        bm_w.faces.new(vf).material_index = 0
        bm_w.faces.new(list(reversed(vb))).material_index = 0
        for i in range(4):
            jn = (i + 1) % 4
            bm_w.faces.new((vf[i], vb[i], vb[jn], vf[jn])).material_index = 0
    # Center shield crest
    crest_pts = [
        (2505.0, -24.0, 760.0),
        (2505.0,  24.0, 760.0),
        (2505.0,  18.0, 742.0),
        (2505.0,   0.0, 735.0),
        (2505.0, -18.0, 742.0),
    ]
    cf = [bm_w.verts.new((mm(x + 10.0), mm(y), mm(z))) for x, y, z in crest_pts]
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

    # Base Trim Horizontal Lower Front Bumper Chrome Line
    add_extruded_strip(
        "Front_Bumper_Chrome_Line",
        points_xyz_mm=[(2501.0, -690.0, 236.0), (2502.5, 0.0, 236.0), (2501.0, 690.0, 236.0)],
        width_z_mm=18.0,
        depth_normal_mm=8.0,
        normal_axis="+X",
        col=body_col,
        mat=mats["chrome"],
    )

    # Two-Line Quad Headlamps (wrap from front corners back onto fenders)
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        for line_lbl, z_line in (("Upper", 686.0), ("Lower", 632.0)):
            front_pts = [
                (2503.0, ys * 490.0, z_line),
                (2498.0, ys * 765.0, z_line),
            ]
            side_pts = [
                (2485.0, ys * 795.0, z_line),
                (2350.0, ys * (outer_y_at_xz(2350.0, z_line) + 2.0), z_line),
                (1980.0, ys * (outer_y_at_xz(1980.0, z_line) + 2.0), z_line),
            ]
            add_extruded_strip(
                f"Headlamp_{side_lbl}_{line_lbl}_Front", front_pts, 18.0, 7.0, "+X", body_col, mats["headlamp_led"]
            )
            add_extruded_strip(
                f"Headlamp_{side_lbl}_{line_lbl}_Side", side_pts, 18.0, 7.0, "+Y" if ys > 0 else "-Y", body_col, mats["headlamp_led"]
            )

    # Bonnet Central Left/Right Character Lines
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        hood_pts = []
        for x_mm in (1060.0, 1450.0, 1900.0, 2350.0, 2475.0):
            z_h = interp_body_station(x_mm)["z_top"] - 2.0
            y_h = ys * (275.0 - (x_mm - 1060.0) / 1415.0 * 115.0)
            hood_pts.append((x_mm, y_h, z_h))
        add_extruded_strip(
            f"Bonnet_Character_Line_{side_lbl}", hood_pts, 28.0, 8.0, "+Z", body_col, mats["body"]
        )

    # --- 2. Side Profile (Wheel Arch Lips & Parabolic Fender/Quarter Segments) ---
    for w_name, ax_x, trk in (
        ("FL", AXLE_FRONT_X, 1.0), ("FR", AXLE_FRONT_X, -1.0),
        ("RL", AXLE_REAR_X,  1.0), ("RR", AXLE_REAR_X,  -1.0),
    ):
        arch_mesh = bpy.data.meshes.new(f"Wheel_Arch_Trim_{w_name}_Mesh")
        bm_a = bmesh.new()
        segs = 20
        r_in, r_out = mm(392.0), mm(442.0)
        y_in = mm(trk * (HALF_WIDTH - 24.0))
        y_out = mm(trk * (HALF_WIDTH + 6.0))
        arc_in_o, arc_out_o, arc_in_i, arc_out_i = [], [], [], []
        for i in range(segs + 1):
            ang = math.pi * (i / segs)
            cx = mm(ax_x) + r_in * math.cos(ang)
            cz = mm(TIRE_RADIUS) + r_in * math.sin(ang)
            ox = mm(ax_x) + r_out * math.cos(ang)
            oz = mm(TIRE_RADIUS) + r_out * math.sin(ang)
            if cz < mm(GROUND_CLEARANCE):
                cz = mm(GROUND_CLEARANCE)
            if oz < mm(GROUND_CLEARANCE):
                oz = mm(GROUND_CLEARANCE)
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

    # Parabolic Line (front fender & rear quarter segments; door segments live on each door)
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        norm_dir = "+Y" if ys > 0 else "-Y"
        fender_pts = [
            (x_mm, ys * (outer_y_at_xz(x_mm, parabolic_z_mm(x_mm)) + 2.0), parabolic_z_mm(x_mm))
            for x_mm in (960.0, 1200.0, 1480.0, 1750.0, 1970.0)
        ]
        quarter_pts = [
            (x_mm, ys * (outer_y_at_xz(x_mm, parabolic_z_mm(x_mm)) + 2.0), parabolic_z_mm(x_mm))
            for x_mm in (-2130.0, -1800.0, -1450.0, -1180.0, -985.0)
        ]
        add_extruded_strip(f"Parabolic_Fender_{side_lbl}", fender_pts, 14.0, 6.0, norm_dir, body_col, mats["body"])
        add_extruded_strip(f"Parabolic_Quarter_{side_lbl}", quarter_pts, 14.0, 6.0, norm_dir, body_col, mats["body"])

    # --- 3. Rear End (2026 Base: Two-Line Taillamps, 'GENESIS' center only, V-Chrome, Hidden Muffler) ---
    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        for line_lbl, z_line in (("Upper", 856.0), ("Lower", 806.0)):
            rear_pts = [
                (-2502.5, ys * 340.0, z_line),
                (-2498.0, ys * 830.0, z_line),
            ]
            wrap_pts = [
                (-2485.0, ys * 855.0, z_line),
                (-2350.0, ys * (outer_y_at_xz(-2350.0, z_line) + 2.0), z_line),
                (-2140.0, ys * (outer_y_at_xz(-2140.0, z_line) + 2.0), z_line),
            ]
            add_extruded_strip(
                f"Taillamp_{side_lbl}_{line_lbl}_Rear", rear_pts, 18.0, 7.0, "-X", body_col, mats["taillamp_red"]
            )
            add_extruded_strip(
                f"Taillamp_{side_lbl}_{line_lbl}_Side", wrap_pts, 18.0, 7.0, "+Y" if ys > 0 else "-Y", body_col, mats["taillamp_red"]
            )

    # Center GENESIS Lettering ONLY (No 'G80' badge on left)
    font_data = bpy.data.curves.new(name="Genesis_Lettering_Curve", type='FONT')
    font_data.body = "GENESIS"
    font_data.align_x = 'CENTER'
    font_data.align_y = 'CENTER'
    font_data.size = mm(44.0)
    font_data.space_character = 1.65
    font_data.extrude = mm(4.0)
    letter_obj = bpy.data.objects.new("Genesis_Lettering", font_data)
    letter_obj.location = Vector((mm(-2504.0), 0.0, mm(765.0)))
    letter_obj.rotation_euler = Euler((math.radians(90.0), 0.0, math.radians(-90.0)), 'XYZ')
    letter_obj.data.materials.append(mats["chrome"])
    body_col.objects.link(letter_obj)

    # Rear Bumper V-Shaped Chrome Garnish (Hidden muffler, no exposed exhaust tips)
    v_chrome_pts = [
        (-2496.0, -680.0, 296.0),
        (-2501.0, -320.0, 272.0),
        (-2503.0,    0.0, 250.0),
        (-2501.0,  320.0, 272.0),
        (-2496.0,  680.0, 296.0),
    ]
    add_extruded_strip(
        "Rear_Bumper_V_Chrome", v_chrome_pts, 16.0, 7.0, "-X", body_col, mats["chrome"]
    )


# ==============================================================================
# 7. Articulated 4-Door System (Hinge Origin, Frame, Glass, Handle, Animation)
# ==============================================================================
def build_tumblehome_door_mesh(name: str, did: str, side: str, hinge_mm: tuple) -> bpy.types.Mesh:
    """
    Build a watertight lower door panel + hollow upper window frame mesh in local space
    with origin at `hinge_mm` = (x_hinge, y_hinge, z_hinge).
    Outer surface follows the exact body tumblehome so closed doors sit flush with 5 mm gap.
    """
    s = SIDE_SPECS[side]["y_sign"]
    hx, hy, hz = hinge_mm
    contour = door_outer_contour_xz(did)

    # Inner window opening loop (inset inward by FRAME_POST_W above DOOR_BELT_Z)
    spec = DOOR_SPECS[did]
    xf, xr = spec["x_front"], spec["x_rear"]
    z_in_bot = DOOR_BELT_Z + 38.0

    if did == "F":
        top_at_f_in = interp_body_station(xf - FRAME_POST_W)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W
        top_at_420 = interp_body_station(420.0)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W
        top_at_r_in = interp_body_station(xr + FRAME_POST_W)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W
        win_outer = [
            (xr, DOOR_BELT_Z),
            (xf, DOOR_BELT_Z),
            (xf, max(DOOR_BELT_Z + 55.0, interp_body_station(xf)["z_top"] - ROOF_CANTRAIL)),
            (420.0, interp_body_station(420.0)["z_top"] - ROOF_CANTRAIL),
            (xr, interp_body_station(xr)["z_top"] - ROOF_CANTRAIL),
        ]
        win_inner = [
            (xr + FRAME_POST_W, z_in_bot),
            (xf - FRAME_POST_W, z_in_bot),
            (xf - FRAME_POST_W, max(z_in_bot + 15.0, top_at_f_in)),
            (420.0, top_at_420),
            (xr + FRAME_POST_W, top_at_r_in),
        ]
    else:
        top_at_f_in = interp_body_station(xf - FRAME_POST_W)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W
        top_at_700 = interp_body_station(-700.0)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W
        top_at_r_in = interp_body_station(xr + FRAME_POST_W)["z_top"] - ROOF_CANTRAIL - FRAME_POST_W
        win_outer = [
            (xr, DOOR_BELT_Z),
            (xf, DOOR_BELT_Z),
            (xf, interp_body_station(xf)["z_top"] - ROOF_CANTRAIL),
            (-700.0, interp_body_station(-700.0)["z_top"] - ROOF_CANTRAIL),
            (xr, interp_body_station(xr)["z_top"] - ROOF_CANTRAIL),
        ]
        win_inner = [
            (xr + FRAME_POST_W, z_in_bot),
            (xf - FRAME_POST_W, z_in_bot),
            (xf - FRAME_POST_W, top_at_f_in),
            (-700.0, top_at_700),
            (xr + FRAME_POST_W, top_at_r_in),
        ]

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()

    def to_local(wx_mm: float, wy_mm: float, wz_mm: float) -> tuple:
        return (mm(wx_mm - hx), mm(wy_mm - hy), mm(wz_mm - hz))

    # --- Part 1: Lower Door Panel (DOOR_SILL_Z to DOOR_BELT_Z) ---
    low_outer_pts = [
        (xr, DOOR_SILL_Z),
        (xf, DOOR_SILL_Z),
        (xf, DOOR_BELT_Z),
        (xr, DOOR_BELT_Z),
    ]
    lo_out = []
    lo_in = []
    for px, pz in low_outer_pts:
        yo = outer_y_at_xz(px, pz)
        yi = yo - DOOR_PANEL_THICK
        lo_out.append(bm.verts.new(to_local(px, s * yo, pz)))
        lo_in.append(bm.verts.new(to_local(px, s * yi, pz)))

    bm.faces.new(lo_out)
    bm.faces.new(list(reversed(lo_in)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo_out[i], lo_in[i], lo_in[j], lo_out[j]))

    # --- Part 2: Hollow Upper Window Frame (clean quad ring, no boolean needed) ---
    n_f = len(win_outer)
    f_out_outer = []
    f_out_inner = []
    f_in_outer = []
    f_in_inner = []
    for k in range(n_f):
        ox, oz = win_outer[k]
        ix, iz = win_inner[k]
        yo_o = outer_y_at_xz(ox, oz)
        yi_o = outer_y_at_xz(ix, iz)
        f_out_outer.append(bm.verts.new(to_local(ox, s * yo_o, oz)))
        f_out_inner.append(bm.verts.new(to_local(ox, s * (yo_o - DOOR_FRAME_THICK), oz)))
        f_in_outer.append(bm.verts.new(to_local(ix, s * yi_o, iz)))
        f_in_inner.append(bm.verts.new(to_local(ix, s * (yi_o - DOOR_FRAME_THICK), iz)))

    for k in range(n_f):
        kn = (k + 1) % n_f
        # Outer face (facing outside), inner face (facing cabin), outer rim, inner window reveal
        bm.faces.new((f_out_outer[k], f_out_outer[kn], f_in_outer[kn], f_in_outer[k]))
        bm.faces.new((f_in_inner[k], f_in_inner[kn], f_out_inner[kn], f_out_inner[k]))
        bm.faces.new((f_out_outer[k], f_out_inner[k], f_out_inner[kn], f_out_outer[kn]))
        bm.faces.new((f_in_inner[k], f_in_outer[k], f_in_outer[kn], f_in_inner[kn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def build_door_glass_mesh(name: str, did: str, side: str, hinge_mm: tuple) -> bpy.types.Mesh:
    """Build tinted door window glass seated inside the upper door frame aperture."""
    s = SIDE_SPECS[side]["y_sign"]
    hx, hy, hz = hinge_mm
    spec = DOOR_SPECS[did]
    xf, xr = spec["x_front"], spec["x_rear"]

    # Slightly overlap inside frame aperture by 8 mm so glass sits snugly inside frame channel
    margin = FRAME_POST_W - 8.0
    z_bot = DOOR_BELT_Z + 30.0
    if did == "F":
        pts_xz = [
            (xr + margin, z_bot),
            (xf - margin, z_bot),
            (xf - margin, max(z_bot + 20.0, interp_body_station(xf - margin)["z_top"] - ROOF_CANTRAIL - margin)),
            (420.0, interp_body_station(420.0)["z_top"] - ROOF_CANTRAIL - margin),
            (xr + margin, interp_body_station(xr + margin)["z_top"] - ROOF_CANTRAIL - margin),
        ]
    else:
        pts_xz = [
            (xr + margin, z_bot),
            (xf - margin, z_bot),
            (xf - margin, interp_body_station(xf - margin)["z_top"] - ROOF_CANTRAIL - margin),
            (-700.0, interp_body_station(-700.0)["z_top"] - ROOF_CANTRAIL - margin),
            (xr + margin, interp_body_station(xr + margin)["z_top"] - ROOF_CANTRAIL - margin),
        ]

    mesh = bpy.data.meshes.new(f"{name}_Glass_Mesh")
    bm = bmesh.new()

    v_out = []
    v_in = []
    center_offset = DOOR_FRAME_THICK * 0.5
    for px, pz in pts_xz:
        y_mid_glass = outer_y_at_xz(px, pz) - center_offset
        v_out.append(bm.verts.new((mm(px - hx), mm(s * (y_mid_glass + GLASS_THICK * 0.5) - hy), mm(pz - hz))))
        v_in.append(bm.verts.new((mm(px - hx), mm(s * (y_mid_glass - GLASS_THICK * 0.5) - hy), mm(pz - hz))))

    n = len(pts_xz)
    bm.faces.new(v_out)
    bm.faces.new(list(reversed(v_in)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_out[i], v_in[i], v_in[j], v_out[j]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def build_door_handle(
    door_obj: bpy.types.Object,
    did: str,
    side: str,
    hinge_mm: tuple,
    doors_col: bpy.types.Collection,
    mats: dict,
) -> bpy.types.Object:
    """Create protruding grip-type exterior door handle child object moving with `door_obj`."""
    s = SIDE_SPECS[side]["y_sign"]
    hx, hy, hz = hinge_mm
    xr = DOOR_SPECS[did]["x_rear"]

    handle_x = xr + 165.0
    handle_z = DOOR_BELT_Z - 95.0  # 855 mm height
    y_surface = outer_y_at_xz(handle_x, handle_z)

    mesh = bpy.data.meshes.new(f"{door_obj.name}_Handle_Mesh")
    bm = bmesh.new()

    # Outer protruding grip bar + two recessed mounting standoffs
    parts = [
        (handle_x,        y_surface + 24.0, handle_z, 190.0, 18.0, 28.0),  # Grip bar
        (handle_x + 65.0, y_surface + 9.0,  handle_z, 26.0,  22.0, 24.0),  # Front standoff
        (handle_x - 65.0, y_surface + 9.0,  handle_z, 26.0,  22.0, 24.0),  # Rear standoff
    ]
    for px, py_abs, pz, sx, sy, sz in parts:
        ret = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((mm(sx), mm(sy), mm(sz))), verts=ret["verts"])
        bmesh.ops.translate(
            bm,
            vec=Vector((mm(px - hx), mm(s * py_abs - hy), mm(pz - hz))),
            verts=ret["verts"],
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    handle_obj = bpy.data.objects.new(f"{door_obj.name}_Handle", mesh)
    handle_obj.parent = door_obj
    handle_obj.location = Vector((0.0, 0.0, 0.0))
    handle_obj.data.materials.append(mats["handle"])
    doors_col.objects.link(handle_obj)
    return handle_obj


def build_door_chrome_trim(
    door_obj: bpy.types.Object,
    did: str,
    side: str,
    hinge_mm: tuple,
    doors_col: bpy.types.Collection,
    mats: dict,
) -> bpy.types.Object:
    """Create bright chrome window surround molding moving with `door_obj`."""
    s = SIDE_SPECS[side]["y_sign"]
    spec = DOOR_SPECS[did]
    xf, xr = spec["x_front"], spec["x_rear"]

    if did == "F":
        loop_xz = [
            (xr + 8.0, DOOR_BELT_Z + 8.0),
            (xf - 8.0, DOOR_BELT_Z + 8.0),
            (xf - 8.0, max(DOOR_BELT_Z + 52.0, interp_body_station(xf - 8.0)["z_top"] - ROOF_CANTRAIL - 6.0)),
            (420.0, interp_body_station(420.0)["z_top"] - ROOF_CANTRAIL - 6.0),
            (xr + 8.0, interp_body_station(xr + 8.0)["z_top"] - ROOF_CANTRAIL - 6.0),
        ]
    else:
        loop_xz = [
            (xr + 8.0, DOOR_BELT_Z + 8.0),
            (xf - 8.0, DOOR_BELT_Z + 8.0),
            (xf - 8.0, interp_body_station(xf - 8.0)["z_top"] - ROOF_CANTRAIL - 6.0),
            (-700.0, interp_body_station(-700.0)["z_top"] - ROOF_CANTRAIL - 6.0),
            (xr + 8.0, interp_body_station(xr + 8.0)["z_top"] - ROOF_CANTRAIL - 6.0),
        ]

    # Close loop for continuous beltline + upper window chrome surround
    pts_xyz = [
        (px, s * (outer_y_at_xz(px, pz) + 1.5), pz)
        for px, pz in (loop_xz + [loop_xz[0]])
    ]
    return add_extruded_strip(
        f"{door_obj.name}_Window_Trim",
        pts_xyz,
        width_z_mm=14.0,
        depth_normal_mm=5.0,
        normal_axis="+Y" if s > 0 else "-Y",
        col=doors_col,
        mat=mats["chrome"],
        parent=door_obj,
        origin_mm=hinge_mm,
    )


def build_door_parabolic_line(
    door_obj: bpy.types.Object,
    did: str,
    side: str,
    hinge_mm: tuple,
    doors_col: bpy.types.Collection,
    mats: dict,
) -> bpy.types.Object:
    """Create the door's segment of the Genesis parabolic side character line."""
    s = SIDE_SPECS[side]["y_sign"]
    spec = DOOR_SPECS[did]
    xf, xr = spec["x_front"] - 6.0, spec["x_rear"] + 6.0
    steps = 5
    pts_xyz = []
    for i in range(steps + 1):
        x_mm = xr + (xf - xr) * (i / steps)
        z_mm = parabolic_z_mm(x_mm)
        y_mm = s * (outer_y_at_xz(x_mm, z_mm) + 1.5)
        pts_xyz.append((x_mm, y_mm, z_mm))

    return add_extruded_strip(
        f"{door_obj.name}_Parabolic",
        pts_xyz,
        width_z_mm=14.0,
        depth_normal_mm=5.5,
        normal_axis="+Y" if s > 0 else "-Y",
        col=doors_col,
        mat=mats["door"],
        parent=door_obj,
        origin_mm=hinge_mm,
    )


def build_door_hinge_pins(
    door_obj: bpy.types.Object,
    side: str,
    doors_col: bpy.types.Collection,
    mats: dict,
) -> list:
    """Create upper & lower cosmetic hinge pins along the door's local hinge axis."""
    s = SIDE_SPECS[side]["y_sign"]
    pins = []
    for label, z_off_mm in (("Upper", 220.0), ("Lower", -220.0)):
        mesh = bpy.data.meshes.new(f"{door_obj.name}_Hinge_{label}_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=mm(10.0), radius2=mm(10.0), depth=mm(65.0))
        bmesh.ops.translate(bm, vec=Vector((mm(-12.0), mm(s * -24.0), mm(z_off_mm))), verts=bm.verts)
        bm.to_mesh(mesh)
        bm.free()

        pin_obj = bpy.data.objects.new(f"{door_obj.name}_Hinge_{label}", mesh)
        pin_obj.parent = door_obj
        pin_obj.location = Vector((0.0, 0.0, 0.0))
        pin_obj.data.materials.append(mats["hinge"])
        doors_col.objects.link(pin_obj)
        pins.append(pin_obj)
    return pins


def create_hinge_door(
    did: str,
    side: str,
    doors_col: bpy.types.Collection,
    mats: dict,
) -> dict:
    """
    Create an independently articulated door (`Door_FL`, `Door_FR`, `Door_RL`, `Door_RR`)
    whose object origin sits directly on the front outer corner vertical hinge axis.
    """
    name = f"Door_{did}{side}"
    spec = DOOR_SPECS[did]
    s = SIDE_SPECS[side]["y_sign"]
    open_dir = SIDE_SPECS[side]["open_dir"]

    # Place hinge axis at the door's front OUTER edge (HALF_WIDTH) at mid-lower height
    hinge_z_mm = (DOOR_SILL_Z + DOOR_BELT_Z) * 0.5  # 597.5 mm
    hinge_mm = (spec["x_front"], s * HALF_WIDTH, hinge_z_mm)

    door_mesh = build_tumblehome_door_mesh(name, did, side, hinge_mm)
    door_obj = bpy.data.objects.new(name, door_mesh)
    door_obj.location = Vector((mm(hinge_mm[0]), mm(hinge_mm[1]), mm(hinge_mm[2])))
    door_obj.rotation_mode = 'XYZ'
    door_obj.data.materials.append(mats["door"])
    doors_col.objects.link(door_obj)

    # Rotation limit constraint around local Z so door only swings outward up to max_deg
    lim = door_obj.constraints.new('LIMIT_ROTATION')
    lim.use_limit_x = True
    lim.min_x = 0.0
    lim.max_x = 0.0
    lim.use_limit_y = True
    lim.min_y = 0.0
    lim.max_y = 0.0
    lim.use_limit_z = True
    lim.owner_space = 'LOCAL'
    max_rad = math.radians(spec["max_deg"])
    if open_dir > 0:
        lim.min_z, lim.max_z = 0.0, max_rad
    else:
        lim.min_z, lim.max_z = -max_rad, 0.0

    # Smooth shading with sharp edge split for clean door creases
    for poly in door_obj.data.polygons:
        poly.use_smooth = True
    es_d = door_obj.modifiers.new(name="EdgeSplit_Door", type='EDGE_SPLIT')
    es_d.split_angle = math.radians(32.0)

    # Child Glass (moves together with door)
    glass_mesh = build_door_glass_mesh(name, did, side, hinge_mm)
    glass_obj = bpy.data.objects.new(f"{name}_Glass", glass_mesh)
    glass_obj.parent = door_obj
    glass_obj.location = Vector((0.0, 0.0, 0.0))
    glass_obj.data.materials.append(mats["glass"])
    doors_col.objects.link(glass_obj)

    # Child Handle, Window Chrome Trim, Parabolic Crease & Cosmetic Hinges
    handle_obj = build_door_handle(door_obj, did, side, hinge_mm, doors_col, mats)
    chrome_trim_obj = build_door_chrome_trim(door_obj, did, side, hinge_mm, doors_col, mats)
    parabolic_obj = build_door_parabolic_line(door_obj, did, side, hinge_mm, doors_col, mats)
    hinges = build_door_hinge_pins(door_obj, side, doors_col, mats)

    # Keyframe animation: Frame 1 Closed -> Frame 30 Open -> Frame 60 Closed
    for frame_idx, angle_deg in ((1, 0.0), (30, spec["max_deg"]), (60, 0.0)):
        door_obj.rotation_euler.z = open_dir * math.radians(angle_deg)
        door_obj.keyframe_insert("rotation_euler", index=2, frame=frame_idx)

    if door_obj.animation_data and door_obj.animation_data.action:
        for fc in door_obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'

    door_obj.rotation_euler.z = 0.0
    return {
        "door": door_obj,
        "glass": glass_obj,
        "handle": handle_obj,
        "chrome_trim": chrome_trim_obj,
        "parabolic": parabolic_obj,
        "hinges": hinges,
        "did": did,
        "side": side,
    }


def create_all_doors(doors_col: bpy.types.Collection, mats: dict) -> dict:
    """Create all 4 independent Genesis G80 doors: FL, FR, RL, RR."""
    doors = {}
    for did in ("F", "R"):
        for side in ("L", "R"):
            key = f"{did}{side}"
            doors[key] = create_hinge_door(did, side, doors_col, mats)
    return doors


def set_door_angle(did: str, side: str, angle_deg: float) -> None:
    """Set an individual door opening angle (deg >= 0 swings outward)."""
    door_obj = bpy.data.objects[f"Door_{did}{side}"]
    open_dir = SIDE_SPECS[side]["open_dir"]
    door_obj.rotation_euler.z = open_dir * math.radians(angle_deg)
    bpy.context.view_layer.update()


# ==============================================================================
# 8. Simple Interior (Seats, Center Console, Dashboard, LHD Steering Wheel)
# ==============================================================================
def add_box_object(
    name: str,
    center_mm: tuple,
    size_mm: tuple,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    rot_deg: tuple = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    """Create a simple positioned box mesh in `col`."""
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
    col.objects.link(obj)
    return obj


def create_seat(
    name: str,
    x_mm: float,
    y_mm: float,
    z_floor_mm: float,
    width_mm: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    """Create a simplified automotive seat (cushion + angled backrest + headrest)."""
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()

    parts = [
        # (cx, cy, cz, sx, sy, sz, tilt_y_deg)
        (0.0,    0.0, 120.0, 480.0, width_mm, 140.0,   4.0),   # Seat cushion
        (-210.0, 0.0, 450.0, 140.0, width_mm - 30.0, 560.0, -16.0),  # Backrest
        (-285.0, 0.0, 810.0, 100.0, 220.0,    160.0,  -8.0),   # Headrest
    ]
    for cx, cy, cz, sx, sy, sz, tilt_y in parts:
        ret = bmesh.ops.create_cube(bm, size=1.0)
        verts = ret["verts"]
        bmesh.ops.scale(bm, vec=Vector((mm(sx), mm(sy), mm(sz))), verts=verts)
        bmesh.ops.rotate(
            bm,
            cent=Vector((0.0, 0.0, 0.0)),
            matrix=Euler((0.0, math.radians(tilt_y), 0.0), 'XYZ').to_matrix(),
            verts=verts,
        )
        bmesh.ops.translate(bm, vec=Vector((mm(cx), mm(cy), mm(cz))), verts=verts)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector((mm(x_mm), mm(y_mm), mm(z_floor_mm)))
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def create_steering_wheel(
    x_mm: float,
    y_mm: float,
    z_mm: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    """Create a tilted LHD steering wheel (rim ring + center hub) on driver (+Y) side."""
    mesh = bpy.data.meshes.new("Steering_Wheel_Mesh")
    bm = bmesh.new()

    ring_r = mm(185.0)
    tube_r = mm(18.0)
    major_seg = 28
    minor_seg = 10

    rings = []
    for i in range(major_seg):
        theta = (2.0 * math.pi * i) / major_seg
        ct, st = math.cos(theta), math.sin(theta)
        loop = []
        for j in range(minor_seg):
            phi = (2.0 * math.pi * j) / minor_seg
            cp, sp = math.cos(phi), math.sin(phi)
            # Ring sits in local Y-Z plane (normal along +X toward driver)
            r_tot = ring_r + tube_r * cp
            vx = tube_r * sp
            vy = r_tot * ct
            vz = r_tot * st
            loop.append(bm.verts.new((vx, vy, vz)))
        rings.append(loop)

    for i in range(major_seg):
        inext = (i + 1) % major_seg
        l0, l1 = rings[i], rings[inext]
        for j in range(minor_seg):
            jnext = (j + 1) % minor_seg
            bm.faces.new((l0[j], l1[j], l1[jnext], l0[jnext]))

    # Center hub
    hub = bmesh.ops.create_cone(
        bm, cap_ends=True, segments=16, radius1=mm(60.0), radius2=mm(52.0), depth=mm(55.0)
    )
    bmesh.ops.rotate(
        bm, cent=Vector((0.0, 0.0, 0.0)),
        matrix=Euler((0.0, math.radians(90.0), 0.0), 'XYZ').to_matrix(),
        verts=hub["verts"],
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Steering_Wheel", mesh)
    obj.location = Vector((mm(x_mm), mm(y_mm), mm(z_mm)))
    obj.rotation_euler = Euler((0.0, math.radians(22.0), 0.0), 'XYZ')
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def create_interior(interior_col: bpy.types.Collection, mats: dict) -> None:
    """Populate simple cabin interior (console, front seats, rear bench, dashboard, steering wheel)."""
    z_floor = DOOR_SILL_Z + 15.0  # 260 mm

    # Center tunnel / armrest console
    add_box_object(
        "Interior_Center_Console",
        center_mm=(120.0, 0.0, z_floor + 165.0),
        size_mm=(1250.0, 240.0, 330.0),
        col=interior_col,
        mat=mats["interior_dark"],
    )

    # Front Left (Driver) & Front Right (Passenger) seats
    create_seat("Seat_FL", 50.0,  380.0, z_floor, 480.0, interior_col, mats["interior_seat"])
    create_seat("Seat_FR", 50.0, -380.0, z_floor, 480.0, interior_col, mats["interior_seat"])

    # Rear bench seat + 2 headrests
    add_box_object(
        "Seat_Rear_Bench",
        center_mm=(-640.0, 0.0, z_floor + 125.0),
        size_mm=(470.0, 1280.0, 160.0),
        col=interior_col,
        mat=mats["interior_seat"],
    )
    add_box_object(
        "Seat_Rear_Backrest",
        center_mm=(-840.0, 0.0, z_floor + 440.0),
        size_mm=(140.0, 1260.0, 540.0),
        col=interior_col,
        mat=mats["interior_seat"],
        rot_deg=(0.0, -18.0, 0.0),
    )

    # Dashboard + wide display binnacle
    add_box_object(
        "Dashboard",
        center_mm=(710.0, 0.0, 760.0),
        size_mm=(410.0, 1460.0, 320.0),
        col=interior_col,
        mat=mats["interior_dark"],
    )
    add_box_object(
        "Dashboard_Display",
        center_mm=(520.0, 160.0, 945.0),
        size_mm=(30.0, 560.0, 130.0),
        col=interior_col,
        mat=mats["handle"],
    )

    # LHD Driver Steering Wheel (+Y = +380 mm)
    create_steering_wheel(435.0, 380.0, 825.0, interior_col, mats["interior_dark"])


# ==============================================================================
# 9. Wheels (Individual Wheel Center Origins + Tire / Rim Separation)
# ==============================================================================
def create_wheel(
    name: str,
    center_mm: tuple,
    wheels_col: bpy.types.Collection,
    mats: dict,
    segments: int = 48,
) -> dict:
    """Create a wheel assembly at `center_mm` with separate Tire and Rim sharing wheel center origin."""
    cx, cy, cz = mm(center_mm[0]), mm(center_mm[1]), mm(center_mm[2])

    wheel_root = create_empty(
        name=name,
        location_m=(cx, cy, cz),
        collection=wheels_col,
        display_type='PLAIN_AXES',
        display_size=0.25,
    )

    # Tire Mesh (245/50R18)
    tire_mesh = bpy.data.meshes.new(f"{name}_Tire_Mesh")
    bm_t = bmesh.new()

    outer_r = mm(TIRE_RADIUS)
    inner_r = mm(RIM_RADIUS)
    half_w = mm(TIRE_WIDTH * 0.5)
    bevel_r = outer_r - mm(10.0)
    inner_half_w = half_w - mm(10.0)

    ring_specs = [
        (inner_r, -inner_half_w),
        (bevel_r, -half_w),
        (outer_r, -inner_half_w),
        (outer_r,  inner_half_w),
        (bevel_r,  half_w),
        (inner_r,  inner_half_w),
    ]

    profile_loops = []
    for rad, y_off in ring_specs:
        loop_verts = []
        for i in range(segments):
            angle = (2.0 * math.pi * i) / segments
            loop_verts.append(bm_t.verts.new((rad * math.cos(angle), y_off, rad * math.sin(angle))))
        profile_loops.append(loop_verts)

    num_rings = len(profile_loops)
    for r_idx in range(num_rings):
        l0 = profile_loops[r_idx]
        l1 = profile_loops[(r_idx + 1) % num_rings]
        for i in range(segments):
            i_next = (i + 1) % segments
            bm_t.faces.new((l0[i], l0[i_next], l1[i_next], l1[i]))

    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    bm_t.to_mesh(tire_mesh)
    bm_t.free()

    tire_obj = bpy.data.objects.new(f"{name}_Tire", tire_mesh)
    tire_obj.parent = wheel_root
    tire_obj.location = Vector((0.0, 0.0, 0.0))
    tire_obj.data.materials.append(mats["tire"])
    wheels_col.objects.link(tire_obj)

    # Smooth tire shading
    for p in tire_obj.data.polygons:
        p.use_smooth = True

    # 18-inch 5-Double-Spoke Diamond-Cut Two-Tone Alloy Rim (open windows between spokes)
    y_sign = 1.0 if center_mm[1] >= 0.0 else -1.0
    rim_mesh = bpy.data.meshes.new(f"{name}_Rim_Mesh")
    rim_mesh.materials.append(mats["rim_diamond"])  # slot 0: bright machined face
    rim_mesh.materials.append(mats["rim_dark"])     # slot 1: dark two-tone inner barrel/pockets

    bm_r = bmesh.new()
    rim_half_w = mm(RIM_WIDTH * 0.5)
    barrel_in_r = mm(200.0)
    barrel_out_r = inner_r  # 228.6 mm

    # 1) Hollow outer rim barrel ring
    barrel_rings = [
        (barrel_in_r,  -rim_half_w),
        (barrel_out_r, -rim_half_w),
        (barrel_out_r,  rim_half_w),
        (barrel_in_r,   rim_half_w),
    ]
    b_loops = []
    for rad, y_off in barrel_rings:
        lv = []
        for i in range(segments):
            ang = (2.0 * math.pi * i) / segments
            lv.append(bm_r.verts.new((rad * math.cos(ang), y_off, rad * math.sin(ang))))
        b_loops.append(lv)
    for r_idx in range(4):
        l0 = b_loops[r_idx]
        l1 = b_loops[(r_idx + 1) % 4]
        for i in range(segments):
            inext = (i + 1) % segments
            f = bm_r.faces.new((l0[i], l0[inext], l1[inext], l1[i]))
            # Outer lip face gets diamond-cut (0), inner barrel gets dark two-tone (1)
            if (y_sign > 0 and r_idx in (2, 3)) or (y_sign < 0 and r_idx in (0, 3)):
                f.material_index = 0
            else:
                f.material_index = 1

    # 2) Center hub
    hub_ret = bmesh.ops.create_cone(
        bm_r, cap_ends=True, cap_tris=False, segments=20, radius1=mm(58.0), radius2=mm(54.0), depth=mm(42.0)
    )
    bmesh.ops.rotate(
        bm_r, cent=Vector((0.0, 0.0, 0.0)),
        matrix=Euler((math.radians(90.0), 0.0, 0.0), 'XYZ').to_matrix(),
        verts=hub_ret["verts"],
    )
    bmesh.ops.translate(
        bm_r, vec=Vector((0.0, y_sign * mm(74.0), 0.0)), verts=hub_ret["verts"]
    )
    for v in hub_ret["verts"]:
        for f in v.link_faces:
            f.material_index = 0 if abs(f.normal.y) > 0.6 else 1

    # 3) Five pairs of double spokes (10 spokes total) with open visibility to brake disc
    y_face_out = y_sign * mm(92.0)
    y_face_in = y_sign * mm(68.0)
    spoke_r_in = mm(46.0)
    spoke_r_out = mm(206.0)
    spoke_half_w = mm(9.5)
    for group_idx in range(5):
        base_ang = (2.0 * math.pi * group_idx) / 5.0
        for sub_offset_deg in (-11.0, 11.0):
            ang = base_ang + math.radians(sub_offset_deg)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, tz = -sa * spoke_half_w, ca * spoke_half_w
            p_in_a = (spoke_r_in * ca - tx, spoke_r_in * sa - tz)
            p_in_b = (spoke_r_in * ca + tx, spoke_r_in * sa + tz)
            p_out_a = (spoke_r_out * ca - tx, spoke_r_out * sa - tz)
            p_out_b = (spoke_r_out * ca + tx, spoke_r_out * sa + tz)

            vo0 = bm_r.verts.new((p_in_a[0],  y_face_out, p_in_a[1]))
            vo1 = bm_r.verts.new((p_in_b[0],  y_face_out, p_in_b[1]))
            vo2 = bm_r.verts.new((p_out_b[0], y_face_out, p_out_b[1]))
            vo3 = bm_r.verts.new((p_out_a[0], y_face_out, p_out_a[1]))

            vi0 = bm_r.verts.new((p_in_a[0],  y_face_in, p_in_a[1]))
            vi1 = bm_r.verts.new((p_in_b[0],  y_face_in, p_in_b[1]))
            vi2 = bm_r.verts.new((p_out_b[0], y_face_in, p_out_b[1]))
            vi3 = bm_r.verts.new((p_out_a[0], y_face_in, p_out_a[1]))

            f_front = bm_r.faces.new((vo0, vo1, vo2, vo3))
            f_front.material_index = 0
            f_back = bm_r.faces.new((vi3, vi2, vi1, vi0))
            f_back.material_index = 1
            for s_face in (
                bm_r.faces.new((vo0, vi0, vi1, vo1)),
                bm_r.faces.new((vo1, vi1, vi2, vo2)),
                bm_r.faces.new((vo2, vi2, vi3, vo3)),
                bm_r.faces.new((vo3, vi3, vi0, vo0)),
            ):
                s_face.material_index = 1

    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    bm_r.to_mesh(rim_mesh)
    bm_r.free()

    rim_obj = bpy.data.objects.new(f"{name}_Rim", rim_mesh)
    rim_obj.parent = wheel_root
    rim_obj.location = Vector((0.0, 0.0, 0.0))
    wheels_col.objects.link(rim_obj)

    # Brake Disc Rotor (visible between the 5 double spokes)
    disc_mesh = bpy.data.meshes.new(f"{name}_Brake_Disc_Mesh")
    bm_d = bmesh.new()
    disc_ret = bmesh.ops.create_cone(
        bm_d, cap_ends=True, cap_tris=False, segments=32, radius1=mm(164.0), radius2=mm(164.0), depth=mm(26.0)
    )
    bmesh.ops.rotate(
        bm_d, cent=Vector((0.0, 0.0, 0.0)),
        matrix=Euler((math.radians(90.0), 0.0, 0.0), 'XYZ').to_matrix(),
        verts=disc_ret["verts"],
    )
    bmesh.ops.translate(bm_d, vec=Vector((0.0, y_sign * mm(-12.0), 0.0)), verts=disc_ret["verts"])
    bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
    bm_d.to_mesh(disc_mesh)
    bm_d.free()
    disc_obj = bpy.data.objects.new(f"{name}_Brake_Disc", disc_mesh)
    disc_obj.parent = wheel_root
    disc_obj.location = Vector((0.0, 0.0, 0.0))
    disc_obj.data.materials.append(mats["brake_disc"])
    wheels_col.objects.link(disc_obj)

    # Brake Caliper
    cal_mesh = bpy.data.meshes.new(f"{name}_Caliper_Mesh")
    bm_c = bmesh.new()
    bmesh.ops.create_cube(bm_c, size=1.0)
    bmesh.ops.scale(bm_c, vec=Vector((mm(75.0), mm(54.0), mm(128.0))), verts=bm_c.verts)
    bmesh.ops.translate(bm_c, vec=Vector((mm(-118.0), y_sign * mm(-8.0), mm(35.0))), verts=bm_c.verts)
    bm_c.to_mesh(cal_mesh)
    bm_c.free()
    cal_obj = bpy.data.objects.new(f"{name}_Caliper", cal_mesh)
    cal_obj.parent = wheel_root
    cal_obj.location = Vector((0.0, 0.0, 0.0))
    cal_obj.data.materials.append(mats["brake_caliper"])
    wheels_col.objects.link(cal_obj)

    return {"root": wheel_root, "tire": tire_obj, "rim": rim_obj, "disc": disc_obj, "caliper": cal_obj}


def create_all_wheels(wheels_col: bpy.types.Collection, mats: dict) -> dict:
    """Create FL, FR, RL, RR wheel assemblies using wheelbase and provisional track widths."""
    wheel_specs = {
        "Wheel_FL": (AXLE_FRONT_X,  TRACK_FRONT * 0.5, WHEEL_CENTER_Z),
        "Wheel_FR": (AXLE_FRONT_X, -TRACK_FRONT * 0.5, WHEEL_CENTER_Z),
        "Wheel_RL": (AXLE_REAR_X,   TRACK_REAR * 0.5,  WHEEL_CENTER_Z),
        "Wheel_RR": (AXLE_REAR_X,  -TRACK_REAR * 0.5,  WHEEL_CENTER_Z),
    }
    return {w_name: create_wheel(w_name, center_mm, wheels_col, mats) for w_name, center_mm in wheel_specs.items()}


# ==============================================================================
# 10. Lighting, Cameras & Rendering (Closed Ortho + Open-Doors 3/4 Views)
# ==============================================================================
def setup_lighting(ref_col: bpy.types.Collection, scene: bpy.types.Scene) -> None:
    """Configure clean studio lighting for orthographic and perspective verification renders."""
    world = bpy.data.worlds.get("G80_World")
    if world is None:
        world = bpy.data.worlds.new("G80_World")
    scene.world = world
    world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg is not None:
        col_sock = _find_socket(bg, "Color")
        str_sock = _find_socket(bg, "Strength")
        if col_sock is not None:
            col_sock.default_value = (0.91, 0.93, 0.95, 1.0)
        if str_sock is not None:
            str_sock.default_value = 0.85

    sun_specs = [
        ("Key_Sun", (math.radians(45.0), math.radians(20.0), math.radians(-35.0)), 2.2),
        ("Fill_Sun", (math.radians(60.0), math.radians(-25.0), math.radians(145.0)), 1.0),
    ]
    for light_name, rot, energy in sun_specs:
        light_data = bpy.data.lights.new(name=light_name, type='SUN')
        light_data.energy = energy
        light_obj = bpy.data.objects.new(name=light_name, object_data=light_data)
        light_obj.rotation_euler = Euler(rot, 'XYZ')
        ref_col.objects.link(light_obj)


def create_camera(
    name: str,
    location_m: tuple,
    rotation_deg: tuple,
    ref_col: bpy.types.Collection,
    cam_type: str = 'ORTHO',
    ortho_scale_m: float = 3.0,
    lens_mm: float = 42.0,
) -> bpy.types.Object:
    """Create a camera in Reference collection."""
    cam_data = bpy.data.cameras.new(name=f"{name}_Data")
    cam_data.type = cam_type
    cam_data.ortho_scale = ortho_scale_m
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0

    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    cam_obj.location = Vector(location_m)
    cam_obj.rotation_euler = Euler(tuple(math.radians(a) for a in rotation_deg), 'XYZ')
    ref_col.objects.link(cam_obj)
    return cam_obj


def configure_render_engine(scene: bpy.types.Scene) -> str:
    """Select an available Blender 4.x render engine cleanly."""
    available_engines = {
        item.identifier
        for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    }
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH", "CYCLES"):
        if candidate in available_engines:
            scene.render.engine = candidate
            return candidate
    return scene.render.engine


def render_verification_views(scene: bpy.types.Scene, ref_col: bpy.types.Collection) -> list:
    """
    Render closed orthographic views (Frame 1) and open-door views (Frame 30) to Output/.
    """
    z_center_m = mm(HEIGHT * 0.5)
    cam_front = create_camera("Cam_Front", (12.0, 0.0, z_center_m), (90.0, 0.0, 90.0), ref_col, 'ORTHO', 3.4)
    cam_open_front = create_camera("Cam_Open_Front", (12.0, 0.0, z_center_m), (90.0, 0.0, 90.0), ref_col, 'ORTHO', 4.8)
    cam_side = create_camera("Cam_Side", (0.0, -12.0, z_center_m), (90.0, 0.0, 0.0), ref_col, 'ORTHO', 6.2)
    cam_rear = create_camera("Cam_Rear", (-12.0, 0.0, z_center_m), (90.0, 0.0, -90.0), ref_col, 'ORTHO', 3.4)
    cam_open34 = create_camera(
        "Cam_Open_34", (6.3, 5.8, 3.1), (66.0, 0.0, 133.0), ref_col, 'PERSP', lens_mm=34.0
    )
    cam_rear34 = create_camera(
        "Cam_Rear_34", (-5.8, -4.8, 2.5), (70.0, 0.0, -52.0), ref_col, 'PERSP', lens_mm=38.0
    )

    engine = configure_render_engine(scene)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100

    render_jobs = [
        (1,  cam_front,      "G80_Front.png",            "Closed_Front_Ortho"),
        (1,  cam_side,       "G80_Side.png",             "Closed_Side_Ortho"),
        (1,  cam_rear,       "G80_Rear.png",             "Closed_Rear_Ortho"),
        (1,  cam_rear34,     "G80_Rear_34.png",          "Closed_Rear_34"),
        (30, cam_open_front, "G80_Doors_Open_Front.png", "Open_Front_Ortho"),
        (30, cam_open34,     "G80_Doors_Open_34.png",    "Open_All4Doors_34"),
    ]

    rendered_files = []
    for frame_num, cam_obj, filename, label in render_jobs:
        scene.frame_set(frame_num)
        bpy.context.view_layer.update()
        scene.camera = cam_obj
        out_path = os.path.join(OUTPUT_DIR, filename)
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        rendered_files.append((label, engine, out_path, os.path.isfile(out_path)))

    # Leave active scene at Frame 1 (closed) by default, with full 1..70 range for playback
    scene.frame_start = 1
    scene.frame_end = 70
    scene.frame_set(1)
    scene.camera = cam_open34
    return rendered_files


# ==============================================================================
# 11. Automated Geometry, Door Opening & Interference Validation
# ==============================================================================
def get_evaluated_world_bounds_mm(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph) -> dict:
    """Compute world-space min/max/span in mm from the evaluated mesh (including modifiers)."""
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    try:
        world_verts = [eval_obj.matrix_world @ v.co for v in mesh.vertices]
    finally:
        eval_obj.to_mesh_clear()

    xs = [to_mm(v.x) for v in world_verts]
    ys = [to_mm(v.y) for v in world_verts]
    zs = [to_mm(v.z) for v in world_verts]

    return {
        "x_min": min(xs), "x_max": max(xs), "x_span": max(xs) - min(xs),
        "y_min": min(ys), "y_max": max(ys), "y_span": max(ys) - min(ys),
        "z_min": min(zs), "z_max": max(zs), "z_span": max(zs) - min(zs),
        "vert_coords_mm": [(to_mm(v.x), to_mm(v.y), to_mm(v.z)) for v in world_verts],
    }


def check_y_symmetry_mm(vert_coords_mm: list, tol_mm: float = 0.5) -> tuple:
    """Verify evaluated vertices have Y-mirrored counterparts across Y=0."""
    max_err = 0.0
    buckets = {}
    for x, y, z in vert_coords_mm:
        key = (round(x, 1), round(z, 1))
        buckets.setdefault(key, []).append((x, y, z))

    for x, y, z in vert_coords_mm:
        if abs(y) <= tol_mm:
            continue
        key = (round(x, 1), round(z, 1))
        candidates = buckets.get(key, [])
        if not candidates:
            return False, float("inf")
        best_dist = min(
            math.sqrt((x - cx) ** 2 + (-y - cy) ** 2 + (z - cz) ** 2)
            for cx, cy, cz in candidates
        )
        max_err = max(max_err, best_dist)

    return max_err <= tol_mm, max_err


def build_bvhtree(obj: bpy.types.Object) -> BVHTree:
    """Build world-space BVHTree from evaluated object mesh for collision checks."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(depsgraph)
    me = ev.to_mesh()
    try:
        verts = [ev.matrix_world @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        return BVHTree.FromPolygons(verts, polys)
    finally:
        ev.to_mesh_clear()


def check_door_interference() -> list:
    """
    Verify zero polygon interference between:
    1) Each door (mesh, glass, handle) and the body across 0%, 25%, 50%, 75%, 100% open angles.
    2) Front and rear doors on the same side when opened simultaneously.
    """
    body_obj = bpy.data.objects["G80_Body_Blockout"]
    body_bvh = build_bvhtree(body_obj)
    issues = []

    def door_parts(did, side):
        n = f"Door_{did}{side}"
        return [
            bpy.data.objects[n],
            bpy.data.objects[f"{n}_Glass"],
            bpy.data.objects[f"{n}_Handle"],
            bpy.data.objects[f"{n}_Window_Trim"],
            bpy.data.objects[f"{n}_Parabolic"],
        ]

    for side in ("L", "R"):
        for did, spec in DOOR_SPECS.items():
            for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
                ang = spec["max_deg"] * frac
                set_door_angle(did, side, ang)
                for part in door_parts(did, side):
                    overlaps = len(build_bvhtree(part).overlap(body_bvh))
                    if overlaps > 0:
                        issues.append(f"{part.name} x Body @{ang:.1f}deg: {overlaps} overlapping faces")
            set_door_angle(did, side, 0.0)

        f_max = DOOR_SPECS["F"]["max_deg"]
        r_max = DOOR_SPECS["R"]["max_deg"]
        for fa, ra in ((f_max, 0.0), (0.0, r_max), (f_max, r_max)):
            set_door_angle("F", side, fa)
            set_door_angle("R", side, ra)
            for pf in door_parts("F", side):
                bvh_f = build_bvhtree(pf)
                for pr in door_parts("R", side):
                    overlaps = len(bvh_f.overlap(build_bvhtree(pr)))
                    if overlaps > 0:
                        issues.append(f"{pf.name} x {pr.name} @F{fa:.0f}/R{ra:.0f}: {overlaps} overlapping faces")
        set_door_angle("F", side, 0.0)
        set_door_angle("R", side, 0.0)

    return issues


def validate_model(scene: bpy.types.Scene) -> tuple:
    """Run automated verification of body, wheels, doors, openings, animation, and collections."""
    scene.frame_set(1)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    results = []
    all_passed = True

    def record(name: str, passed: bool, detail: str) -> None:
        nonlocal all_passed
        if not passed:
            all_passed = False
        status = "PASS" if passed else "FAIL"
        results.append(f"[{status}] {name}: {detail}")

    # 1. Environment & Units
    unit_ok = (
        scene.unit_settings.system == 'METRIC'
        and abs(scene.unit_settings.scale_length - 1.0) < 1e-6
        and scene.unit_settings.length_unit == 'MILLIMETERS'
    )
    record(
        "Blender Environment & Units",
        unit_ok,
        f"Blender {bpy.app.version_string}, system={scene.unit_settings.system}, "
        f"scale_length={scene.unit_settings.scale_length}, length_unit={scene.unit_settings.length_unit}",
    )

    # 2. Collections & Duplicate Check
    missing_cols = [c for c in MANAGED_COLLECTIONS if bpy.data.collections.get(c) is None]
    dup_objs = [o.name for o in bpy.data.objects if o.name.endswith((".001", ".002", ".003"))]
    record(
        "Collection Structure",
        len(missing_cols) == 0 and len(dup_objs) == 0,
        f"collections={list(MANAGED_COLLECTIONS)}, missing={missing_cols}, duplicates={dup_objs}",
    )

    # 3. Vehicle_Origin
    origin_obj = bpy.data.objects.get("Vehicle_Origin")
    origin_ok = origin_obj is not None and origin_obj.location.length < 1e-6
    record(
        "Vehicle_Origin",
        origin_ok,
        f"location={tuple(round(to_mm(c), 3) for c in origin_obj.location) if origin_obj else None} mm",
    )

    # 4. Body Dimensions & Symmetry
    body_obj = bpy.data.objects.get("G80_Body_Blockout")
    if body_obj is None:
        record("G80_Body_Blockout", False, "Object not found")
    else:
        b = get_evaluated_world_bounds_mm(body_obj, depsgraph)
        len_ok = abs(b["x_span"] - LENGTH) <= TOLERANCE_MM
        wid_ok = abs(b["y_span"] - WIDTH) <= TOLERANCE_MM
        top_ok = abs(b["z_max"] - HEIGHT) <= TOLERANCE_MM
        clr_ok = abs(b["z_min"] - GROUND_CLEARANCE) <= TOLERANCE_MM
        sym_ok, sym_err = check_y_symmetry_mm(b["vert_coords_mm"], TOLERANCE_MM)

        record("Body Overall Length (X)", len_ok, f"measured={b['x_span']:.2f} mm (target={LENGTH:.2f} mm)")
        record("Body Overall Width (Y)", wid_ok, f"measured={b['y_span']:.2f} mm (target={WIDTH:.2f} mm)")
        record(
            "Vehicle Overall Height (Roof Z_max from Z=0)",
            top_ok,
            f"measured_Z_max={b['z_max']:.2f} mm (target={HEIGHT:.2f} mm); "
            f"body_shell_Z_span={b['z_span']:.2f} mm with provisional ground_clearance={b['z_min']:.2f} mm",
        )
        record(
            "Provisional Ground Clearance (Z_min)",
            clr_ok,
            f"measured_Z_min={b['z_min']:.2f} mm (provisional target={GROUND_CLEARANCE:.2f} mm)",
        )
        record(
            "Body Left-Right Symmetry (Y=0)",
            sym_ok,
            f"Y_bounds=[{b['y_min']:.2f}, {b['y_max']:.2f}] mm, max_mirror_error={sym_err:.4f} mm",
        )

    # 5. Wheels
    wheel_centers = {}
    for w_name in ("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"):
        w_root = bpy.data.objects.get(w_name)
        w_tire = bpy.data.objects.get(f"{w_name}_Tire")
        w_rim = bpy.data.objects.get(f"{w_name}_Rim")
        if not (w_root and w_tire and w_rim):
            record(f"{w_name} Structure", False, "Missing root/tire/rim object")
            continue

        loc_mm = tuple(to_mm(c) for c in w_root.matrix_world.translation)
        origin_match = (
            (w_root.matrix_world.translation - w_tire.matrix_world.translation).length < 1e-5
            and (w_root.matrix_world.translation - w_rim.matrix_world.translation).length < 1e-5
        )
        tb = get_evaluated_world_bounds_mm(w_tire, depsgraph)
        tire_od = tb["z_span"]
        tire_w = tb["y_span"]
        tire_ok = (
            abs(tire_od - TIRE_RADIUS * 2.0) <= TOLERANCE_MM
            and abs(tire_w - TIRE_WIDTH) <= TOLERANCE_MM
            and abs(tb["z_min"] - 0.0) <= TOLERANCE_MM
            and abs(loc_mm[2] - WHEEL_CENTER_Z) <= TOLERANCE_MM
        )
        wheel_centers[w_name] = loc_mm
        record(
            f"{w_name} Origin & Tire Spec",
            origin_match and tire_ok,
            f"center=({loc_mm[0]:.1f}, {loc_mm[1]:.1f}, {loc_mm[2]:.1f}) mm, "
            f"tire_origin_match={origin_match}, OD={tire_od:.2f} mm, width={tire_w:.2f} mm, Z_min={tb['z_min']:.2f} mm",
        )

    if len(wheel_centers) == 4:
        wb_left = wheel_centers["Wheel_FL"][0] - wheel_centers["Wheel_RL"][0]
        wb_right = wheel_centers["Wheel_FR"][0] - wheel_centers["Wheel_RR"][0]
        wb_ok = abs(wb_left - WHEELBASE) <= TOLERANCE_MM and abs(wb_right - WHEELBASE) <= TOLERANCE_MM
        record(
            "Wheelbase (Front X - Rear X)",
            wb_ok,
            f"Left={wb_left:.2f} mm, Right={wb_right:.2f} mm (target={WHEELBASE:.2f} mm)",
        )

        sym_front_y = abs(wheel_centers["Wheel_FL"][1] + wheel_centers["Wheel_FR"][1])
        sym_rear_y = abs(wheel_centers["Wheel_RL"][1] + wheel_centers["Wheel_RR"][1])
        sym_front_x = abs(wheel_centers["Wheel_FL"][0] - wheel_centers["Wheel_FR"][0])
        sym_rear_x = abs(wheel_centers["Wheel_RL"][0] - wheel_centers["Wheel_RR"][0])
        track_f_meas = wheel_centers["Wheel_FL"][1] - wheel_centers["Wheel_FR"][1]
        track_r_meas = wheel_centers["Wheel_RL"][1] - wheel_centers["Wheel_RR"][1]
        wheel_sym_ok = max(sym_front_y, sym_rear_y, sym_front_x, sym_rear_x) <= TOLERANCE_MM
        record(
            "Wheel Left-Right Symmetry & Provisional Track",
            wheel_sym_ok,
            f"Y_sum_F={sym_front_y:.3f} mm, Y_sum_R={sym_rear_y:.3f} mm, "
            f"Track_F={track_f_meas:.2f} mm [TEMP 20in], Track_R={track_r_meas:.2f} mm [TEMP 20in]",
        )

    # 6. Doors: Independent objects, hinge origin, glass/handle parenting, animation keyframes
    door_names = ("Door_FL", "Door_FR", "Door_RL", "Door_RR")
    for d_name in door_names:
        d_obj = bpy.data.objects.get(d_name)
        g_obj = bpy.data.objects.get(f"{d_name}_Glass")
        h_obj = bpy.data.objects.get(f"{d_name}_Handle")
        did, side = d_name[-2], d_name[-1]
        expected_hx = mm(DOOR_SPECS[did]["x_front"])
        expected_hy = mm(SIDE_SPECS[side]["y_sign"] * HALF_WIDTH)
        hinge_ok = (
            d_obj is not None
            and abs(d_obj.location.x - expected_hx) < 1e-4
            and abs(d_obj.location.y - expected_hy) < 1e-4
        )
        children_ok = (
            g_obj is not None and g_obj.parent == d_obj
            and h_obj is not None and h_obj.parent == d_obj
        )
        anim_ok = (
            d_obj is not None
            and d_obj.animation_data is not None
            and d_obj.animation_data.action is not None
            and len(d_obj.animation_data.action.fcurves) > 0
        )
        record(
            f"{d_name} Rig (Hinge, Glass, Handle, Anim)",
            hinge_ok and children_ok and anim_ok,
            f"hinge=({to_mm(d_obj.location.x):.1f}, {to_mm(d_obj.location.y):.1f}, {to_mm(d_obj.location.z):.1f}) mm, "
            f"children_parented={children_ok}, animated={anim_ok}",
        )

    # Verify Frame 30 open rotation angles on all 4 doors simultaneously
    scene.frame_set(30)
    bpy.context.view_layer.update()
    open_angles_deg = {
        d_name: round(math.degrees(bpy.data.objects[d_name].rotation_euler.z), 2)
        for d_name in door_names
    }
    open_ok = (
        open_angles_deg["Door_FL"] < -60.0
        and open_angles_deg["Door_FR"] > 60.0
        and open_angles_deg["Door_RL"] < -60.0
        and open_angles_deg["Door_RR"] > 60.0
    )
    record(
        "Simultaneous 4-Door Opening (Frame 30)",
        open_ok,
        f"rot_z_deg={open_angles_deg}",
    )

    # Restore Frame 1 and run BVHTree sweep check
    scene.frame_set(1)
    bpy.context.view_layer.update()
    interference_issues = check_door_interference()
    record(
        "Door Swing & Simultaneous Open BVHTree Interference",
        len(interference_issues) == 0,
        "0 overlapping faces across 0..100% swing & F+R open"
        if not interference_issues
        else "; ".join(interference_issues),
    )

    # 7. Interior objects existence check
    interior_expected = ("Interior_Center_Console", "Seat_FL", "Seat_FR", "Seat_Rear_Bench", "Dashboard", "Steering_Wheel")
    missing_int = [n for n in interior_expected if bpy.data.objects.get(n) is None]
    record(
        "Interior Elements",
        len(missing_int) == 0,
        f"present={len(interior_expected) - len(missing_int)}/{len(interior_expected)}, missing={missing_int}",
    )

    # 8. 2026 G80 Base Exterior & 18-inch Wheel/Brake Details
    exterior_expected = (
        "Crest_Grille_Frame", "Crest_Grille_Mesh", "Crest_Grille_Backing",
        "Genesis_Wing_Emblem", "Front_Bumper_Chrome_Line",
        "Headlamp_L_Upper_Front", "Headlamp_L_Lower_Front",
        "Headlamp_R_Upper_Front", "Headlamp_R_Lower_Front",
        "Taillamp_L_Upper_Rear", "Taillamp_L_Lower_Rear",
        "Taillamp_R_Upper_Rear", "Taillamp_R_Lower_Rear",
        "Genesis_Lettering", "Rear_Bumper_V_Chrome",
        "Parabolic_Fender_L", "Parabolic_Quarter_L",
        "Wheel_FL_Brake_Disc", "Wheel_FR_Brake_Disc",
        "Wheel_RL_Brake_Disc", "Wheel_RR_Brake_Disc",
    )
    missing_ext = [n for n in exterior_expected if bpy.data.objects.get(n) is None]
    letter_obj = bpy.data.objects.get("Genesis_Lettering")
    no_g80_badge = (
        letter_obj is not None
        and letter_obj.data.body == "GENESIS"
        and bpy.data.objects.get("G80_Lettering") is None
    )
    record(
        "2026 G80 Base Exterior & Brake Discs",
        len(missing_ext) == 0 and no_g80_badge,
        f"present={len(exterior_expected) - len(missing_ext)}/{len(exterior_expected)}, "
        f"GENESIS_only={no_g80_badge}, missing={missing_ext}",
    )

    return all_passed, results


def write_validation_log(
    all_passed: bool,
    results: list,
    rendered_files: list,
    blend_path: str,
) -> str:
    """Write detailed verification report to Output/validation_log.txt."""
    log_path = os.path.join(OUTPUT_DIR, "validation_log.txt")
    lines = [
        "====================================================================",
        "Genesis G80 2026 Base (2.5T) - Blockout + 4-Door Rig Validation Log",
        f"Timestamp: {datetime.now().isoformat(timespec='seconds')}",
        f"Blender Version: {bpy.app.version_string}",
        f"Overall Validation Status: {'ALL PASSED' if all_passed else 'FAILED'}",
        "====================================================================",
        "",
        "[Provisional / Temporary Parameters - Not Confirmed 18-inch Base Specs]",
        f"  - TRACK_FRONT = {TRACK_FRONT:.1f} mm (20-inch reference placeholder)",
        f"  - TRACK_REAR = {TRACK_REAR:.1f} mm (20-inch reference placeholder)",
        f"  - GROUND_CLEARANCE = {GROUND_CLEARANCE:.1f} mm (provisional)",
        f"  - OVERHANG_OFFSET_X = {OVERHANG_OFFSET_X:.1f} mm (symmetric F/R until blueprint alignment)",
        f"  - RIM_WIDTH = {RIM_WIDTH:.1f} mm (8.0J placeholder)",
        f"  - DOOR_SPECS = {DOOR_SPECS} (provisional sedan door proportions)",
        "",
        "[Automated Geometry, Door Rig & Structure Checks]",
    ]
    lines.extend(f"  {r}" for r in results)
    lines.extend([
        "",
        "[Generated Output Files]",
        f"  - Blend File: {blend_path} (exists={os.path.isfile(blend_path)})",
    ])
    for label, engine, out_path, exists in rendered_files:
        lines.append(f"  - {label} [{engine}]: {out_path} (exists={exists})")
    lines.append("====================================================================")

    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return log_path


# ==============================================================================
# 12. Main Pipeline
# ==============================================================================
def build_g80_blockout() -> None:
    """Execute full Genesis G80 2026 blockout + 4-door opening + interior build, render, validate, save."""
    ensure_directories()
    scene = bpy.context.scene
    setup_units(scene)
    cleanup_managed_scene(scene)

    origin_col = ensure_collection("Vehicle_Origin")
    body_col = ensure_collection("Vehicle_Body")
    doors_col = ensure_collection("Doors")
    interior_col = ensure_collection("Interior")
    wheels_col = ensure_collection("Wheels")
    ref_col = ensure_collection("Reference")

    mats = build_materials()
    create_reference_elements(origin_col, ref_col, mats)
    create_body_blockout(body_col, ref_col, mats)
    build_g80_exterior_details(body_col, mats)
    create_all_doors(doors_col, mats)
    create_interior(interior_col, mats)
    create_all_wheels(wheels_col, mats)
    setup_lighting(ref_col, scene)

    # Validate before/during renders, save .blend, then write log
    all_passed, results = validate_model(scene)
    rendered_files = render_verification_views(scene, ref_col)

    blend_path = os.path.join(OUTPUT_DIR, "G80_2026_Base.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    log_path = write_validation_log(all_passed, results, rendered_files, blend_path)

    print("\n--- Genesis G80 2026 Blockout + 4-Door Rig Validation Summary ---")
    for line in results:
        print(line)
    print(f"Blend saved: {blend_path}")
    print(f"Log saved:   {log_path}")

    if not all_passed:
        raise RuntimeError("Validation checks failed. See validation_log.txt for details.")


if __name__ == "__main__":
    build_g80_blockout()
