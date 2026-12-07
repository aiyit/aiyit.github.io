"""
Genesis G80 2026 Base (2.5T) - Fast Finalization on G80_2026_Base_v2.blend
Adds directly onto existing G80_2026_Base_v2.blend without rebuilding from scratch:
  1. Transparent Windshield_Glass & Rear_Window_Glass with real Boolean openings
  2. Continuous wrapped Two-Line Headlamps (fixes corner tip overhang)
  3. Individual + Simultaneous 4-Door open/close & child-tracking verification
  4. Updated interior camera view showing dashboard, steering wheel, seats, console & door panels
"""

import math
import os
import sys
from datetime import datetime

import bmesh
import bpy
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import g80_refine_v2 as v2

mm = v2.mm
to_mm = v2.to_mm
OUTPUT_DIR = v2.OUTPUT_DIR


def build_window_cutter_and_glass(
    name_prefix: str,
    x_stations: list,
    y_margin_mm: float,
    thickness_mm: float,
    body_obj: bpy.types.Object,
    body_col: bpy.types.Collection,
    ref_col: bpy.types.Collection,
    glass_mat: bpy.types.Material,
) -> tuple:
    """
    Create a curved windshield/rear-window Boolean cutter through the outer skin
    into Cabin_Void_Cutter, plus a matching flush curved transparent glass pane.
    """
    for suffix in ("_Cutter", "_Glass"):
        old = bpy.data.objects.get(f"{name_prefix}{suffix}")
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)

    old_mod = body_obj.modifiers.get(f"Cut_{name_prefix}")
    if old_mod is not None:
        body_obj.modifiers.remove(old_mod)

    def crown_z(x_mm: float, y_mm: float) -> float:
        p = v2.body_profile_at_x(x_mm)
        yt = max(p["y_top"], 1.0)
        frac = min(1.0, abs(y_mm) / yt)
        return p["z_top"] - 14.0 * (frac ** 2.0)

    y_fracs = (-1.0, -0.5, 0.0, 0.5, 1.0)

    # 1. Cutter mesh (thick vertical slab piercing roof skin cleanly into cabin void)
    c_mesh = bpy.data.meshes.new(f"{name_prefix}_Cutter_Mesh")
    bm_c = bmesh.new()
    top_grid, bot_grid = [], []
    for x_mm in x_stations:
        p = v2.body_profile_at_x(x_mm)
        y_half = max(100.0, p["y_top"] - y_margin_mm)
        t_row, b_row = [], []
        for yf in y_fracs:
            ym = yf * y_half
            zt = crown_z(x_mm, ym)
            t_row.append(bm_c.verts.new((mm(x_mm), mm(ym), mm(zt + 40.0))))
            b_row.append(bm_c.verts.new((mm(x_mm), mm(ym), mm(zt - 75.0))))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    nx, ny = len(x_stations), len(y_fracs)
    for ix in range(nx - 1):
        for iy in range(ny - 1):
            bm_c.faces.new((top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]))
            bm_c.faces.new((bot_grid[ix][iy + 1], bot_grid[ix + 1][iy + 1], bot_grid[ix + 1][iy], bot_grid[ix][iy]))
    for ix in range(nx - 1):
        bm_c.faces.new((top_grid[ix][0], bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0]))
        bm_c.faces.new((top_grid[ix + 1][-1], bot_grid[ix + 1][-1], bot_grid[ix][-1], top_grid[ix][-1]))
    for iy in range(ny - 1):
        bm_c.faces.new((top_grid[0][iy + 1], bot_grid[0][iy + 1], bot_grid[0][iy], top_grid[0][iy]))
        bm_c.faces.new((top_grid[-1][iy], bot_grid[-1][iy], bot_grid[-1][iy + 1], top_grid[-1][iy + 1]))

    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    bm_c.to_mesh(c_mesh)
    bm_c.free()
    c_obj = bpy.data.objects.new(f"{name_prefix}_Cutter", c_mesh)
    c_obj.display_type = 'WIRE'
    c_obj.hide_render = True
    ref_col.objects.link(c_obj)
    bpy.context.view_layer.update()
    c_obj.hide_set(True)

    b_mod = body_obj.modifiers.new(name=f"Cut_{name_prefix}", type='BOOLEAN')
    b_mod.operation = 'DIFFERENCE'
    b_mod.solver = 'EXACT'
    b_mod.object = c_obj

    # Keep EdgeSplit_Body last on stack
    es = body_obj.modifiers.get("EdgeSplit_Body")
    if es is not None:
        idx = list(body_obj.modifiers).index(es)
        while idx < len(body_obj.modifiers) - 1:
            with bpy.context.temp_override(object=body_obj):
                bpy.ops.object.modifier_move_down(modifier=es.name)
            idx += 1

    # 2. Curved Glass Pane seated cleanly inside aperture
    g_mesh = bpy.data.meshes.new(f"{name_prefix}_Glass_Mesh")
    bm_g = bmesh.new()
    gt_grid, gb_grid = [], []
    for i_x, x_mm in enumerate(x_stations):
        p = v2.body_profile_at_x(x_mm)
        y_half = max(100.0, p["y_top"] - y_margin_mm + 8.0)
        t_row, b_row = [], []
        for yf in y_fracs:
            ym = yf * y_half
            zt = crown_z(x_mm, ym) - 2.0
            t_row.append(bm_g.verts.new((mm(x_mm), mm(ym), mm(zt))))
            b_row.append(bm_g.verts.new((mm(x_mm), mm(ym), mm(zt - thickness_mm))))
        gt_grid.append(t_row)
        gb_grid.append(b_row)

    for ix in range(nx - 1):
        for iy in range(ny - 1):
            bm_g.faces.new((gt_grid[ix][iy], gt_grid[ix + 1][iy], gt_grid[ix + 1][iy + 1], gt_grid[ix][iy + 1]))
            bm_g.faces.new((gb_grid[ix][iy + 1], gb_grid[ix + 1][iy + 1], gb_grid[ix + 1][iy], gb_grid[ix][iy]))
    for ix in range(nx - 1):
        bm_g.faces.new((gt_grid[ix][0], gb_grid[ix][0], gb_grid[ix + 1][0], gt_grid[ix + 1][0]))
        bm_g.faces.new((gt_grid[ix + 1][-1], gb_grid[ix + 1][-1], gb_grid[ix][-1], gt_grid[ix][-1]))
    for iy in range(ny - 1):
        bm_g.faces.new((gt_grid[0][iy + 1], gb_grid[0][iy + 1], gb_grid[0][iy], gt_grid[0][iy]))
        bm_g.faces.new((gt_grid[-1][iy], gb_grid[-1][iy], gb_grid[-1][iy + 1], gt_grid[-1][iy + 1]))

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    for f in bm_g.faces:
        f.smooth = True
    bm_g.to_mesh(g_mesh)
    bm_g.free()
    g_obj = bpy.data.objects.new(f"{name_prefix}_Glass", g_mesh)
    g_obj.data.materials.append(glass_mat)
    body_col.objects.link(g_obj)
    return c_obj, g_obj


def refine_continuous_headlamps(body_col: bpy.types.Collection, mats: dict) -> None:
    """Replace separated front/side headlamp segments with continuous flush corner-wrapped strips."""
    for obj in list(bpy.data.objects):
        if obj.name.startswith("Headlamp_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    for side_lbl, ys in (("L", 1.0), ("R", -1.0)):
        # Build angled extruded housing + LED bars cleanly along curve tangent
        for obj_name, z_c, h_z, thick, mat in (
            (f"Headlamp_{side_lbl}_Housing", 656.0, 84.0, 5.0, mats["lamp_housing"]),
            (f"Headlamp_{side_lbl}_Upper",   682.0, 15.0, 8.0, mats["headlamp_led"]),
            (f"Headlamp_{side_lbl}_Lower",   630.0, 15.0, 8.0, mats["headlamp_led"]),
        ):
            curve_pts = [
                (v2.front_x_at_y(ys * 490.0), ys * 490.0, z_c),
                (v2.front_x_at_y(ys * 645.0), ys * 645.0, z_c),
                (2405.0, ys * v2.outer_y_at_xz(2405.0, z_c), z_c),
                (2240.0, ys * v2.outer_y_at_xz(2240.0, z_c), z_c),
                (1985.0, ys * v2.outer_y_at_xz(1985.0, z_c), z_c),
            ]
            mesh = bpy.data.meshes.new(f"{obj_name}_Mesh")
            bm = bmesh.new()
            rings = []
            for idx, (px, py, pz) in enumerate(curve_pts):
                if idx <= 1:
                    nx_dir, ny_dir = 1.0, 0.25 * ys
                elif idx >= 3:
                    nx_dir, ny_dir = 0.08, ys
                else:
                    nx_dir, ny_dir = 0.55, 0.83 * ys
                nl = math.hypot(nx_dir, ny_dir)
                nx_dir /= nl
                ny_dir /= nl

                hz = h_z * 0.5
                vt0 = bm.verts.new((mm(px - nx_dir * 2.0),   mm(py - ny_dir * 2.0),   mm(pz - hz)))
                vt1 = bm.verts.new((mm(px - nx_dir * 2.0),   mm(py - ny_dir * 2.0),   mm(pz + hz)))
                vt2 = bm.verts.new((mm(px + nx_dir * thick), mm(py + ny_dir * thick), mm(pz + hz)))
                vt3 = bm.verts.new((mm(px + nx_dir * thick), mm(py + ny_dir * thick), mm(pz - hz)))
                rings.append([vt0, vt1, vt2, vt3])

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
            obj = bpy.data.objects.new(obj_name, mesh)
            obj.data.materials.append(mat)
            body_col.objects.link(obj)


def test_independent_and_simultaneous_doors(scene: bpy.types.Scene) -> list:
    """Explicitly test each of the 4 doors opening independently AND all 4 opening together."""
    door_names = ("Door_FL", "Door_FR", "Door_RL", "Door_RR")
    results = []
    all_ok = True

    def rec(label, ok, detail):
        nonlocal all_ok
        if not ok:
            all_ok = False
        results.append(f"[{'PASS' if ok else 'FAIL'}] {label}: {detail}")

    # 1. Individual door open/close check (each door opens while other 3 remain at 0 deg)
    for target in door_names:
        for d in door_names:
            v2.set_door_angle(d[-2], d[-1], 0.0)
        did, side = target[-2], target[-1]
        test_deg = v2.DOOR_SPECS[did]["max_deg"]
        d_obj = bpy.data.objects[target]
        g_obj = bpy.data.objects[f"{target}_Glass"]
        h_obj = bpy.data.objects[f"{target}_Handle"]
        ip_obj = bpy.data.objects[f"{target}_Interior_Panel"]

        v_local = g_obj.data.vertices[0].co.copy()
        g_pos_closed = g_obj.matrix_world @ v_local
        v2.set_door_angle(did, side, test_deg)
        g_pos_open = g_obj.matrix_world @ v_local

        others_zero = all(
            abs(bpy.data.objects[o].rotation_euler.z) < 1e-4 for o in door_names if o != target
        )
        moved_dist = (g_pos_open - g_pos_closed).length
        children_ok = (
            g_obj.parent == d_obj and h_obj.parent == d_obj and ip_obj.parent == d_obj and moved_dist > 0.1
        )
        rec(
            f"Independent Door Test ({target})",
            others_zero and children_ok,
            f"opened={math.degrees(d_obj.rotation_euler.z):.1f}deg, others_closed={others_zero}, "
            f"glass_displacement={to_mm(moved_dist):.1f}mm",
        )
        v2.set_door_angle(did, side, 0.0)

    # 2. Simultaneous Frame 30 + BVHTree check
    scene.frame_set(30)
    bpy.context.view_layer.update()
    angs = {d: round(math.degrees(bpy.data.objects[d].rotation_euler.z), 2) for d in door_names}
    sim_ok = angs["Door_FL"] < -60 and angs["Door_FR"] > 60 and angs["Door_RL"] < -60 and angs["Door_RR"] > 60
    rec("Simultaneous 4-Door Opening (Frame 30)", sim_ok, f"{angs}")

    scene.frame_set(1)
    bpy.context.view_layer.update()
    issues = v2.check_v2_door_interference()
    rec("BVHTree Zero-Collision (Doors + Glass + Mirrors + Inner Panels)", len(issues) == 0, "0 overlapping faces" if not issues else "; ".join(issues))

    return all_ok, results


def finalize_v2() -> None:
    scene = bpy.context.scene
    mats = v2.get_v2_materials()
    body_col = v2.ensure_collection("Vehicle_Body")
    ref_col = v2.ensure_collection("Reference")
    body_obj = bpy.data.objects["G80_Body_Blockout"]

    # 1. Transparent Front Windshield & Rear Window with real openings into cabin
    build_window_cutter_and_glass(
        "Windshield",
        x_stations=[470.0, 620.0, 780.0, 965.0],
        y_margin_mm=65.0,
        thickness_mm=8.0,
        body_obj=body_obj,
        body_col=body_col,
        ref_col=ref_col,
        glass_mat=mats["glass"],
    )
    build_window_cutter_and_glass(
        "Rear_Window",
        x_stations=[-1730.0, -1440.0, -1120.0, -810.0],
        y_margin_mm=75.0,
        thickness_mm=8.0,
        body_obj=body_obj,
        body_col=body_col,
        ref_col=ref_col,
        glass_mat=mats["glass"],
    )

    # 2. Continuous wrapped headlamps (no corner tip poke)
    refine_continuous_headlamps(body_col, mats)

    # 3. Run full v2 bounds + independent & simultaneous door tests
    v2_ok, v2_results = v2.validate_v2(scene)
    door_ok, door_results = test_independent_and_simultaneous_doors(scene)
    all_ok = v2_ok and door_ok

    rendered = v2.render_v2_views(scene)
    blend_v2 = os.path.join(OUTPUT_DIR, "G80_2026_Base_v2.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_v2)

    log_v2 = os.path.join(OUTPUT_DIR, "validation_log_v2.txt")
    lines = [
        "====================================================================",
        "Genesis G80 2026 Base (2.5T) - Finalized v2 Validation Log",
        f"Timestamp: {datetime.now().isoformat(timespec='seconds')}",
        f"Blender Version: {bpy.app.version_string}",
        f"Overall Status: {'ALL PASSED' if all_ok else 'FAILED'}",
        "====================================================================",
    ]
    lines.extend(f"  {r}" for r in (v2_results + door_results))
    lines.append("")
    lines.append(f"  Blend v2: {blend_v2} (exists={os.path.isfile(blend_v2)})")
    for lbl, eng, p, ex in rendered:
        lines.append(f"  {lbl} [{eng}]: {p} (exists={ex})")
    with open(log_v2, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n--- Finalized v2 Validation Summary ---")
    for r in (v2_results + door_results):
        print(r)
    print(f"Saved: {blend_v2}")
    if not all_ok:
        raise RuntimeError("Finalized v2 validation failed! See validation_log_v2.txt")


if __name__ == "__main__":
    finalize_v2()
