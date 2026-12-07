"""
Genesis G80 2026 Base - Exterior v3 patch  (UNTESTED in Blender: pure-math parts were stub-tested only)

Run inside Blender 4.5 with G80_2026_Base_v2.blend open, from the same folder as
g80_refine_v2.py and g80_finalize_v2.py  (this file only monkeypatches them, originals stay untouched).
Outputs go to  <project>/Output_v3/  - v2 files are NOT overwritten.

Changes (see G80_exterior_v3_spec.md for evidence):
  P1 silhouette : roof/windshield/rear-deck profile re-fit to reference side view
  P1 doors      : B-pillar moved rearward, rear door longer (+hinge relocation), mirror rounded + moved
  P0 look       : glass noise fix, neutral clear-coat paint, graphite wheels with thicker spokes, studio light
  P0 add-ons    : panoramic sunroof (2 panels), front-fender 3-line garnish, rear exhaust tips (optional)
"""
import math
import os
import sys
import inspect
from datetime import datetime

import bmesh
import bpy
from mathutils import Euler, Vector

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _HERE = os.getcwd()
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import g80_refine_v2 as v2
import g80_finalize_v2 as fin

mm = v2.mm
to_mm = v2.to_mm

# =============================== PARAMETERS ===============================
# Reference side-view readings (x_mm, z_top_mm). Source: user reference image, scale ~3.30 mm/px,
# reading error ~ +/-50 mm. Only the section between the axles + rear overhang is trusted
# (the reference draws the FRONT overhang ~20 % short, so the hood curve is kept from v2 shape).
Z_CTRL = [
    (-2502.5, 1015.0), (-2289.0, 1040.0), (-2025.0, 1106.0), (-1596.0, 1255.0),
    (-1233.0, 1380.0), (-903.0, 1438.0), (-507.0, 1465.0), (-111.0, 1438.0),
    (203.0, 1366.0), (549.0, 1190.0), (896.0, 1025.0),
]
HOOD_NOSE_Z = 775.0          # unchanged from v2
HOOD_EXP = 0.455             # v2 used 0.72 (hood rose too late / too steeply near cowl)
COWL_X = 896.0               # v2: 1045
# new-x -> old-x knots, so v2's width/belt curves follow the moved cowl / header / C-pillar
X_NEW = [-2502.5, -2025.0, -903.0, 203.0, 896.0, 2502.5]
X_OLD = [-2502.5, -1880.0, -700.0, 420.0, 1045.0, 2502.5]

DOOR_SPECS_V3 = {   # mm, 75 mm B-pillar kept; rear door end stays ahead of rear arch (x=-1090) by 30 mm
    "F": {"x_front": 860.0, "x_rear": -230.0, "max_deg": 65.0},
    "R": {"x_front": -305.0, "x_rear": -1060.0, "max_deg": 68.0},
}
MIRROR_X, MIRROR_Z = 540.0, 1010.0       # v2: 765, 972

WIND_STATIONS = [260.0, 430.0, 620.0, 830.0]            # v2: [470,620,780,965]
REAR_STATIONS = [-1650.0, -1450.0, -1250.0, -1050.0]    # v2: [-1730,-1440,-1120,-810]
SUNROOF_F = [-440.0, -300.0, -150.0, 0.0, 90.0]
SUNROOF_R = [-1010.0, -880.0, -740.0, -600.0, -470.0]
SUNROOF_Y_MARGIN = 285.0                                # -> panel half width ~440 mm

PAINT = {                       # linear RGB. choose one (customer decision)
    "silver":   ((0.46, 0.48, 0.51, 1.0), 0.70, 0.30),  # (color, metallic, roughness)
    "white":    ((0.78, 0.78, 0.76, 1.0), 0.15, 0.28),
    "graphite": ((0.06, 0.065, 0.075, 1.0), 0.65, 0.30),
}
PAINT_CHOICE = "silver"
ADD_EXHAUST_TIPS = True          # reference rear view shows tips; real 2.5T exposure = UNVERIFIED
V3_PREFIXES = ("Fender_Garnish_", "Exhaust_Tip_", "Sunroof_F", "Sunroof_R", "G80_Key", "G80_Rim", "G80_Light")


# =============================== PURE MATH ===============================
def _pchip_slopes(xs, ys):
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0.0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def end(h0, h1, d0, d1):
        s = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
        if s * d0 <= 0.0:
            return 0.0
        if d0 * d1 <= 0.0 and abs(s) > 3 * abs(d0):
            return 3 * d0
        return s

    m[0] = end(h[0], h[1], d[0], d[1])
    m[-1] = end(h[-1], h[-2], d[-1], d[-2])
    return m


_ZX = [p[0] for p in Z_CTRL]
_ZY = [p[1] for p in Z_CTRL]
_ZM = _pchip_slopes(_ZX, _ZY)


def z_top_v3(x):
    if x >= COWL_X:
        t = (2502.5 - x) / (2502.5 - COWL_X)
        return HOOD_NOSE_Z + (Z_CTRL[-1][1] - HOOD_NOSE_Z) * (max(0.0, t) ** HOOD_EXP)
    x = max(_ZX[0], x)
    for i in range(len(_ZX) - 1):
        if x <= _ZX[i + 1]:
            h = _ZX[i + 1] - _ZX[i]
            t = (x - _ZX[i]) / h
            h00, h10 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t
            h01, h11 = -2 * t**3 + 3 * t**2, t**3 - t**2
            z = h00 * _ZY[i] + h10 * h * _ZM[i] + h01 * _ZY[i + 1] + h11 * h * _ZM[i + 1]
            if x < -2025.0:   # subtle ducktail lip kept from v2
                z += 10.0 * math.sin(math.pi * (-2025.0 - x) / 477.5)
            return z
    return _ZY[-1]


def x_old(x):
    if x <= X_NEW[0]:
        return X_OLD[0]
    for i in range(len(X_NEW) - 1):
        if x <= X_NEW[i + 1]:
            t = (x - X_NEW[i]) / (X_NEW[i + 1] - X_NEW[i])
            return X_OLD[i] + t * (X_OLD[i + 1] - X_OLD[i])
    return X_OLD[-1]


_ORIG_PROFILE = v2.body_profile_at_x


def body_profile_v3(x_mm):
    p = dict(_ORIG_PROFILE(x_mm))            # z_bot (arches), widths at real x
    q = _ORIG_PROFILE(x_old(x_mm))           # belt + tumblehome follow the moved greenhouse
    p["z_top"] = z_top_v3(x_mm)
    p["z_belt"] = q["z_belt"]
    p["y_top"] = q["y_top"]
    return p


# =============================== PATCH APPLICATION ===============================
def _patch_source(func_name, replacements):
    func = getattr(v2, func_name)
    src = inspect.getsource(func)
    new = src
    for old, rep in replacements:
        if old not in new:
            raise RuntimeError(f"patch anchor not found in {func_name}: {old!r}")
        new = new.replace(old, rep)
    exec(compile(new, f"<v3 patched {func_name}>", "exec"), v2.__dict__)


def apply_code_patches():
    if getattr(v2, "_V3_PATCHED", False):
        return
    v2.body_profile_at_x = body_profile_v3
    for did, spec in DOOR_SPECS_V3.items():
        v2.DOOR_SPECS[did].update(spec)
    # cabin void must reach the new, longer rear glass area
    _patch_source("upgrade_body_and_cutters", [
        ("v_xs = (-985.0, -700.0, -450.0, 0.0, 420.0, 700.0, 960.0)",
         "v_xs = (-1700.0, -1400.0, -1100.0, -700.0, -450.0, 0.0, 420.0, 700.0, 960.0)"),
    ])
    # spokes ~1.8x thicker (v2: 8.0 / 11.5 mm half-width)
    _patch_source("upgrade_wheels_v2", [("mm(8.0), mm(11.5)", "mm(13.0), mm(21.0)")])

    orig_mats = v2.get_v2_materials

    def mats_v3():
        m = orig_mats()
        tweak_materials(m)
        return m

    v2.get_v2_materials = mats_v3
    v2._V3_PATCHED = True


def _set(bsdf, names, value):
    for n in names:
        s = bsdf.inputs.get(n)
        if s is not None:
            s.default_value = value
            return True
    return False


def _bsdf(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def tweak_materials(m):
    col, metal, rough = PAINT[PAINT_CHOICE]
    for key in ("body", "door", "handle"):
        b = _bsdf(m[key])
        _set(b, ("Base Color",), col)
        _set(b, ("Metallic",), metal)
        _set(b, ("Roughness",), rough)
        _set(b, ("Coat Weight", "Clearcoat"), 0.8)
        _set(b, ("Coat Roughness", "Clearcoat Roughness"), 0.05)
    # glass: remove dithered-alpha noise (EEVEE Next), darker tint
    g = m["glass"]
    b = _bsdf(g)
    _set(b, ("Base Color",), (0.05, 0.07, 0.09, 1.0))
    _set(b, ("Roughness",), 0.02)
    _set(b, ("Transmission Weight", "Transmission"), 0.0)
    _set(b, ("Alpha",), 0.28)
    if hasattr(g, "surface_render_method"):
        g.surface_render_method = "BLENDED"
    elif hasattr(g, "blend_method"):
        g.blend_method = "BLEND"
    # wheels: graphite face + dark inner (reference: dark 5-spoke)
    _set(_bsdf(m["rim_diamond"]), ("Base Color",), (0.10, 0.105, 0.115, 1.0))
    _set(_bsdf(m["rim_diamond"]), ("Metallic",), 1.0)
    _set(_bsdf(m["rim_diamond"]), ("Roughness",), 0.30)
    _set(_bsdf(m["rim_dark"]), ("Base Color",), (0.03, 0.03, 0.035, 1.0))


# =============================== ADD-ONS ===============================
def cleanup_v3_items():
    for o in list(bpy.data.objects):
        if o.name.startswith(V3_PREFIXES):
            bpy.data.objects.remove(o, do_unlink=True)


def relocate_door_hinges():
    for did in ("F", "R"):
        for side in ("L", "R"):
            d = bpy.data.objects[f"Door_{did}{side}"]
            d.location.x = mm(v2.DOOR_SPECS[did]["x_front"])
    bpy.context.view_layer.update()


def rebuild_side_mirrors(mats):
    for side in ("L", "R"):
        s = v2.SIDE_SPECS[side]["y_sign"]
        door = bpy.data.objects[f"Door_F{side}"]
        mir = bpy.data.objects[f"Side_Mirror_{side}"]
        hx, hy, hz = (to_mm(c) for c in door.location)
        oy = v2.outer_y_at_xz(MIRROR_X, MIRROR_Z)
        bm = bmesh.new()

        def local(wx, wy, wz):
            return Vector((mm(wx - hx), mm(wy - hy), mm(wz - hz)))

        def ellipsoid(center, radii, mat_i):
            g = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
            vs = g["verts"]
            bmesh.ops.scale(bm, vec=Vector((mm(radii[0]), mm(radii[1]), mm(radii[2]))), verts=vs)
            bmesh.ops.translate(bm, vec=local(*center), verts=vs)
            for v in vs:
                for f in v.link_faces:
                    f.material_index = mat_i

        cy = s * (oy + 95.0)
        ellipsoid((MIRROR_X, cy, MIRROR_Z), (70.0, 82.0, 50.0), 0)            # painted housing
        ellipsoid((MIRROR_X - 64.0, cy, MIRROR_Z), (8.0, 66.0, 38.0), 2)      # glass
        st = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((mm(80.0), mm(60.0), mm(26.0))), verts=st["verts"])
        bmesh.ops.translate(bm, vec=local(MIRROR_X + 20.0, s * (oy + 22.0), MIRROR_Z - 36.0), verts=st["verts"])
        for v in st["verts"]:
            for f in v.link_faces:
                f.material_index = 1
        v2.replace_mesh_from_bmesh(mir, bm, smooth=True)


def add_fender_garnish(body_col, mats):
    for lbl, ys in (("L", 1.0), ("R", -1.0)):
        ndir = "+Y" if ys > 0 else "-Y"
        for i, z in enumerate((655.0, 693.0, 731.0)):
            pts = [(x, ys * (v2.outer_y_at_xz(x, z) + 1.5), z) for x in (905.0, 960.0, 1020.0, 1075.0, 1120.0)]
            v2.add_strip(f"Fender_Garnish_{lbl}_{i}", pts, 12.0, 4.0, ndir, body_col, mats["lamp_housing"])


def add_exhaust_tips(body_col, mats):
    for lbl, ys in (("L", 1.0), ("R", -1.0)):
        y = ys * 560.0
        xr = v2.rear_x_at_y(y)
        me = bpy.data.meshes.new(f"Exhaust_Tip_{lbl}_Mesh")
        me.materials.append(mats["chrome"])
        me.materials.append(mats["grille_black"])
        bm = bmesh.new()
        rot = Euler((0.0, math.radians(90.0), 0.0), "XYZ").to_matrix()
        outer = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                                      radius1=mm(36.0), radius2=mm(36.0), depth=mm(70.0))
        inner = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                                      radius1=mm(29.0), radius2=mm(29.0), depth=mm(3.0))
        for grp, cx, mi in ((outer["verts"], xr - 25.0, 0), (inner["verts"], xr - 61.5, 1)):
            bmesh.ops.rotate(bm, cent=Vector((0, 0, 0)), matrix=rot, verts=grp)
            bmesh.ops.translate(bm, vec=Vector((mm(cx), mm(y), mm(246.0))), verts=grp)
            for v in grp:
                for f in v.link_faces:
                    f.material_index = mi
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(f"Exhaust_Tip_{lbl}", me)
        body_col.objects.link(ob)


def setup_studio(scene):
    w = scene.world or bpy.data.worlds.new("G80_World")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.62, 0.66, 0.72, 1.0)
        bg.inputs[1].default_value = 0.9
    ref_col = v2.ensure_collection("Reference")
    tgt = bpy.data.objects.new("G80_Light_Target", None)
    tgt.location = (0.0, 0.0, 0.6)
    ref_col.objects.link(tgt)
    for name, loc, energy, size in (("G80_Key", (3.5, -4.5, 4.5), 1800.0, 4.0),
                                    ("G80_Rim", (-4.0, 3.5, 3.0), 900.0, 3.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size = energy, size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        c = lo.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
        ref_col.objects.link(lo)
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 128


# =============================== VALIDATION (v3 extras) ===============================
REF_CHECK = [(1407.0, 997.0), (549.0, 1188.0), (203.0, 1366.0), (-1233.0, 1379.0),
             (-1596.0, 1254.0), (-2025.0, 1106.0), (-2289.0, 1040.0)]   # outside sunroof span


def validate_v3():
    out, ok_all = [], True

    def rec(name, ok, detail):
        nonlocal ok_all
        ok_all &= bool(ok)
        out.append(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    body = bpy.data.objects["G80_Body_Blockout"]
    tree = v2.build_bvhtree(body)
    errs = []
    for x, zref in REF_CHECK:
        hit = tree.ray_cast(Vector((mm(x), 0.0, 3.0)), Vector((0.0, 0.0, -1.0)))
        z = to_mm(hit[0].z) if hit and hit[0] is not None else float("nan")
        errs.append((x, zref, z))
    worst = max(abs(z - zr) for _, zr, z in errs if z == z) if errs else 999
    rec("Roofline vs reference (<=60 mm)", worst <= 60.0, "worst=%.1f mm  %s" % (worst, [(int(x), round(z)) for x, _, z in errs]))
    b = v2.eval_bounds_mm(body)
    rec("Roof max height", abs(b["z_max"] - v2.HEIGHT) <= 0.5, f"z_max={b['z_max']:.2f}")
    fl = DOOR_SPECS_V3["F"]["x_front"] - DOOR_SPECS_V3["F"]["x_rear"]
    rl = DOOR_SPECS_V3["R"]["x_front"] - DOOR_SPECS_V3["R"]["x_rear"]
    rec("Door lengths", fl > 1000 and rl > 740, f"front={fl:.0f}, rear={-rl:.0f} mm")
    need = ["Sunroof_F_Glass", "Sunroof_R_Glass", "Side_Mirror_L", "Side_Mirror_R", "Fender_Garnish_L_0", "Fender_Garnish_R_2"]
    miss = [n for n in need if n not in bpy.data.objects]
    rec("V3 objects present", not miss, f"missing={miss}")
    return ok_all, out


# =============================== PIPELINE ===============================
def run_v3():
    scene = bpy.context.scene
    out_dir = os.path.join(v2.PROJECT_ROOT, "Output_v3")
    os.makedirs(out_dir, exist_ok=True)
    v2.OUTPUT_DIR = out_dir
    fin.OUTPUT_DIR = out_dir
    blend_v3 = os.path.join(out_dir, "G80_2026_Base_v3.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_v3)          # protect v2 first

    apply_code_patches()
    cleanup_v3_items()
    mats = v2.get_v2_materials()
    body_col = v2.ensure_collection("Vehicle_Body")
    ref_col = v2.ensure_collection("Reference")
    doors_col = v2.ensure_collection("Doors")
    interior_col = v2.ensure_collection("Interior")

    relocate_door_hinges()
    v2.cleanup_previous_exterior_and_v2_items()
    body_obj = v2.upgrade_body_and_cutters(mats)
    for did in ("F", "R"):
        for side in ("L", "R"):
            v2.upgrade_single_door(did, side, doors_col, mats)
    v2.build_v2_exterior_details(body_col, mats)
    v2.upgrade_wheels_v2(mats)
    v2.upgrade_interior_v2(interior_col, mats)

    # glass: new stations + sunroof
    for prefix, xs, margin in (("Windshield", WIND_STATIONS, 65.0), ("Rear_Window", REAR_STATIONS, 75.0)):
        fin.build_window_cutter_and_glass(prefix, xs, margin, 8.0, body_obj, body_col, ref_col, mats["glass"])
    sun = v2.get_or_create_material("Mat_G80_SunroofGlass", (0.012, 0.014, 0.018, 1.0), roughness=0.03)
    fin.build_window_cutter_and_glass("Sunroof_F", SUNROOF_F, SUNROOF_Y_MARGIN, 8.0, body_obj, body_col, ref_col, sun)
    fin.build_window_cutter_and_glass("Sunroof_R", SUNROOF_R, SUNROOF_Y_MARGIN, 8.0, body_obj, body_col, ref_col, sun)

    fin.refine_continuous_headlamps(body_col, mats)
    rebuild_side_mirrors(mats)
    add_fender_garnish(body_col, mats)
    if ADD_EXHAUST_TIPS:
        add_exhaust_tips(body_col, mats)
    setup_studio(scene)

    ok2, r2 = v2.validate_v2(scene)
    ok3, r3 = fin.test_independent_and_simultaneous_doors(scene)
    ok4, r4 = validate_v3()
    all_ok = ok2 and ok3 and ok4
    rendered = v2.render_v2_views(scene)
    bpy.ops.wm.save_as_mainfile(filepath=blend_v3)

    lines = ["=" * 68, "Genesis G80 2026 Base - Exterior v3 Validation Log",
             f"Timestamp: {datetime.now().isoformat(timespec='seconds')}",
             f"Blender: {bpy.app.version_string}", f"Overall: {'ALL PASSED' if all_ok else 'FAILED'}", "=" * 68]
    lines += [f"  {r}" for r in (r2 + r3 + r4)]
    lines += [f"  {lbl} [{eng}]: {p} (exists={ex})" for lbl, eng, p, ex in rendered]
    with open(os.path.join(out_dir, "validation_log_v3.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    if not all_ok:
        raise RuntimeError("v3 validation failed - see Output_v3/validation_log_v3.txt")


if __name__ == "__main__":
    run_v3()
