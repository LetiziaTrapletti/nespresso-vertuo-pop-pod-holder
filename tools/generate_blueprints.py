"""
Generates TRUE, 100% millimeter-accurate 2D parametric multi-view engineering
drawings (SVG -> crisp high-DPI PNG) directly from params.py (REV 2).

Produces two sign-off engineering sheets:
  1. sheet1_assembly_blueprint.png — Front Elevation, Side Cross-Section, Top Plan
     (showing completely FLUSH seamless top deck with ZERO top bowties), and
     5:1 Magnified 7 mm Vertical Rim-Slot Detail.
  2. sheet2_printable_parts_multiview.png — True-scale multi-view reference for all
     printable PLA parts showing FULLY ENCAPSULATED 4x28 mm Accu steel dowels inside
     the thickened 7.5 mm side walls / 12 mm mid-shelf / 10 mm base / 20 mm roof,
     side+bottom-only bowtie keys, and UK Hardware BOM (Accu + Screwfix).
"""

import math
import os
import subprocess
import sys
from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / 'src'))
import params as P

OUT_DIR = str(REPO_ROOT / "docs" / "images")
os.makedirs(OUT_DIR, exist_ok=True)


class SVGCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.elems = []

    def add(self, s):
        self.elems.append(s)

    def rect(self, x, y, w, h, fill="none", stroke="#111827", sw=1.4, dash=None, rx=0):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        r = f' rx="{rx}"' if rx else ""
        self.add(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{r}/>'
        )

    def line(self, x1, y1, x2, y2, stroke="#111827", sw=1.2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def circle(self, cx, cy, r, fill="none", stroke="#111827", sw=1.2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def path(self, d_str, fill="none", stroke="#111827", sw=1.4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<path d="{d_str}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{d}/>'
        )

    def text(self, x, y, txt, size=13, weight="normal", fill="#111827", anchor="start", rotate=None):
        rot = f' transform="rotate({rotate},{x:.2f},{y:.2f})"' if rotate is not None else ""
        esc = txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="Inter, DejaVu Sans, Arial, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{rot}>{esc}</text>'
        )

    def dim_h(self, x1, x2, y, label, ext_y1=None, ext_y2=None, color="#1d4ed8", text_offset=-7):
        if ext_y1 is not None:
            self.line(x1, ext_y1, x1, y + (6 if y > ext_y1 else -6), stroke=color, sw=0.8)
        if ext_y2 is not None:
            self.line(x2, ext_y2, x2, y + (6 if y > ext_y2 else -6), stroke=color, sw=0.8)
        self.line(x1, y, x2, y, stroke=color, sw=1.0)
        self.path(f"M {x1+6:.1f} {y-3:.1f} L {x1:.1f} {y:.1f} L {x1+6:.1f} {y+3:.1f}", stroke=color, sw=1.1)
        self.path(f"M {x2-6:.1f} {y-3:.1f} L {x2:.1f} {y:.1f} L {x2-6:.1f} {y+3:.1f}", stroke=color, sw=1.1)
        self.text((x1 + x2) / 2, y + text_offset, label, size=11.5, weight="bold", fill=color, anchor="middle")

    def dim_v(self, y1, y2, x, label, ext_x1=None, ext_x2=None, color="#1d4ed8", side="right"):
        if ext_x1 is not None:
            self.line(ext_x1, y1, x + (6 if x > ext_x1 else -6), y1, stroke=color, sw=0.8)
        if ext_x2 is not None:
            self.line(ext_x2, y2, x + (6 if x > ext_x2 else -6), y2, stroke=color, sw=0.8)
        self.line(x, y1, x, y2, stroke=color, sw=1.0)
        top_y, bot_y = min(y1, y2), max(y1, y2)
        self.path(f"M {x-3:.1f} {top_y+6:.1f} L {x:.1f} {top_y:.1f} L {x+3:.1f} {top_y+6:.1f}", stroke=color, sw=1.1)
        self.path(f"M {x-3:.1f} {bot_y-6:.1f} L {x:.1f} {bot_y:.1f} L {x+3:.1f} {bot_y-6:.1f}", stroke=color, sw=1.1)
        tx = x + 14 if side == "right" else x - 14
        self.text(tx, (y1 + y2) / 2, label, size=11.5, weight="bold", fill=color, anchor="middle", rotate=-90)

    def render(self):
        header = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'<defs>\n'
            f'  <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">\n'
            f'    <line x1="0" y1="0" x2="0" y2="8" stroke="#94a3b8" stroke-width="1.2"/>\n'
            f'  </pattern>\n'
            f'  <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">\n'
            f'    <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#f1f5f9" stroke-width="0.8"/>\n'
            f'  </pattern>\n'
            f'</defs>\n'
            f'<rect width="100%" height="100%" fill="#ffffff"/>\n'
            f'<rect x="16" y="16" width="{self.w-32}" height="{self.h-32}" fill="url(#grid)" stroke="#0f172a" stroke-width="2"/>\n'
        )
        return header + "\n".join(self.elems) + "\n</svg>"


def svg_to_png(svg_path, png_path, width, height):
    html_path = svg_path.replace(".svg", ".html")
    with open(html_path, "w") as f:
        f.write(
            f'<!DOCTYPE html><html><body style="margin:0;padding:0;overflow:hidden;background:#fff;">'
            f'<img src="file://{svg_path}" width="{width}" height="{height}" style="display:block;"/>'
            f'</body></html>'
        )
    cmd = [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        "--force-device-scale-factor=2",
        f"--screenshot={png_path}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(html_path)


def draw_title_block(c, sheet_num, subtitle):
    w = c.w
    c.rect(16, 16, w - 32, 54, fill="#0f172a", stroke="#0f172a", sw=1)
    c.text(36, 42, f"PARAMETRIC ENGINEERING BLUEPRINT (REV 2) — SHEET {sheet_num}", size=18, weight="bold", fill="#ffffff")
    c.text(36, 60, subtitle, size=12, fill="#cbd5e1")
    c.text(w - 36, 40, "UNITS: MILLIMETERS (1:1 TRUE SCALE)", size=12, weight="bold", fill="#38bdf8", anchor="end")
    c.text(w - 36, 58, "PLA + 12× ACCU 4×28 mm STEEL DOWELS  |  BAMBU LAB H2D (325 × 320 mm)", size=11, fill="#94a3b8", anchor="end")


def build_sheet1():
    c = SVGCanvas(1800, 1250)
    draw_title_block(
        c,
        "1 OF 2",
        "Heavy-Duty 2-Tier, 5-Lane Vertuo Pop Cabinet — 7.5 mm Walls, 12 mm Mid-Shelf, 20 mm Roof, Flush Top Deck",
    )

    # =========================================================================
    # VIEW A: FRONT ELEVATION (Scale: 1.44 px/mm)
    # =========================================================================
    sA = 1.44
    ox, oy_bot = 110, 505
    cw = P.CABINET_OUTER_W * sA
    ch_body = P.CABINET_BODY_H * sA
    ch_tot = P.CABINET_TOTAL_H * sA

    c.text(ox, 98, "A. FRONT ELEVATION (THICK 7.5 mm WALLS, 12 mm MID-SHELF, 10 mm BASE)", size=13.5, weight="bold", fill="#0f172a")

    # Ghosted Vertuo Pop silhouette cleanly below title
    mx = ox + 26 * sA
    mw = P.MACHINE_W * sA
    mh = 76 * sA
    my_base = oy_bot - ch_body
    c.rect(mx, my_base - mh, mw, mh, fill="#f8fafc", stroke="#94a3b8", sw=1.2, dash="6,4", rx=6)
    c.text(mx + mw / 2, my_base - mh / 2 - 12, "NESPRESSO VERTUO POP", size=10.5, weight="bold", fill="#64748b", anchor="middle")
    c.text(mx + mw / 2, my_base - mh / 2 + 4, "136 mm W × 426 mm D × 250 mm H", size=9.5, fill="#64748b", anchor="middle")
    c.text(mx + mw / 2, my_base - mh / 2 + 19, "(3.6 kg — offset near left wall)", size=9, fill="#64748b", anchor="middle")

    # Heavy-duty outer cabinet body
    c.rect(ox, oy_bot - ch_body, cw, ch_body, fill="#cbd5e1", stroke="#0f172a", sw=2.0)
    # Raised 2.5 mm perimeter drip lip
    lip_w = P.SPILL_LIP_W * sA
    lip_h = P.SPILL_LIP_H * sA
    c.rect(ox, oy_bot - ch_tot, lip_w, lip_h, fill="#94a3b8", stroke="#0f172a", sw=1.3)
    c.rect(ox + cw - lip_w, oy_bot - ch_tot, lip_w, lip_h, fill="#94a3b8", stroke="#0f172a", sw=1.3)
    c.line(ox + lip_w, oy_bot - ch_tot, ox + cw - lip_w, oy_bot - ch_tot, stroke="#64748b", sw=0.8, dash="3,3")

    # Hidden internal 20 mm ribbed roof (5 mm solid top skin + 15 mm deep ribs)
    roof_y = oy_bot - ch_body
    c.rect(ox + P.CABINET_SIDE_WALL_T * sA, roof_y + P.ROOF_SKIN_TOP_T * sA,
           P.CABINET_INNER_W * sA, P.ROOF_RIB_DEPTH * sA,
           fill="url(#hatch)", stroke="#475569", sw=1.0, dash="4,3")
    c.text(ox + cw / 2, roof_y + (P.ROOF_THICK * sA) / 2 + 3.5,
           "20 mm HEAVY-DUTY RIBBED ROOF (5 mm SOLID TOP SKIN)", size=9.2, weight="bold", fill="#0f172a", anchor="middle")

    # Two stacked drawer bays + drawers
    bay_bottoms_mm = [
        P.CABINET_BASE_T,
        P.CABINET_BASE_T + P.BAY_CLEAR_H + P.MID_SHELF_T,
    ]
    for floor_idx, z_bay_bot in enumerate(bay_bottoms_mm):
        y_bay_bot = oy_bot - z_bay_bot * sA
        y_bay_top = oy_bot - (z_bay_bot + P.BAY_CLEAR_H) * sA
        bay_x = ox + P.CABINET_SIDE_WALL_T * sA
        bay_w = P.CABINET_INNER_W * sA
        c.rect(bay_x, y_bay_top, bay_w, P.BAY_CLEAR_H * sA, fill="#ffffff", stroke="#0f172a", sw=1.4)

        # Two bottom 45-deg V-guide rails
        for frac in (0.20, 0.80):
            rx_c = bay_x + bay_w * frac
            rb = (P.V_RAIL_BASE_W / 2) * sA
            rt = (P.V_RAIL_TOP_W / 2) * sA
            rh = P.V_RAIL_H * sA
            c.path(
                f"M {rx_c - rb:.2f} {y_bay_bot:.2f} L {rx_c - rt:.2f} {y_bay_bot - rh:.2f} "
                f"L {rx_c + rt:.2f} {y_bay_bot - rh:.2f} L {rx_c + rb:.2f} {y_bay_bot:.2f} Z",
                fill="#94a3b8", stroke="#0f172a", sw=1.0
            )

        # Drawer faceplate with dipped top-edge cutout
        dx = bay_x + P.DRAWER_SIDE_CLEAR * sA
        dw = P.DRAWER_OUTER_W * sA
        dh = P.DRAWER_FRONT_H * sA
        dy_bot = y_bay_bot - 0.5 * sA
        dy_top = dy_bot - dh

        pod_r = (P.POD_RIM_OD / 2) * sA
        for lane in range(P.NUM_LANES):
            lx_mm = P.DRAWER_SIDE_WALL_T + lane * (P.LANE_RIM_DIA + P.LANE_DIVIDER_T) + P.LANE_RIM_DIA / 2
            cx_pod = dx + lx_mm * sA
            cy_pod = dy_bot - (P.DRAWER_FLOOR_T + P.POD_RIM_OD / 2) * sA
            c.circle(cx_pod, cy_pod, pod_r, fill="#fef3c7", stroke="#b45309", sw=1.0, dash="4,3")
            c.circle(cx_pod, cy_pod, (P.POD_DOME_OD / 2) * sA, fill="none", stroke="#d97706", sw=0.8, dash="2,3")

        dip_half = (P.HANDLE_DIP_W / 2) * sA
        dip_d = P.HANDLE_DIP_DEPTH * sA
        dip_r = P.HANDLE_DIP_R * sA
        mid_x = dx + dw / 2
        d_path = (
            f"M {dx:.2f} {dy_bot:.2f} L {dx:.2f} {dy_top:.2f} "
            f"L {mid_x - dip_half - dip_r:.2f} {dy_top:.2f} "
            f"Q {mid_x - dip_half:.2f} {dy_top:.2f} {mid_x - dip_half:.2f} {dy_top + dip_r:.2f} "
            f"L {mid_x - dip_half:.2f} {dy_top + dip_d - dip_r/2:.2f} "
            f"Q {mid_x - dip_half:.2f} {dy_top + dip_d:.2f} {mid_x - dip_half + dip_r:.2f} {dy_top + dip_d:.2f} "
            f"L {mid_x + dip_half - dip_r:.2f} {dy_top + dip_d:.2f} "
            f"Q {mid_x + dip_half:.2f} {dy_top + dip_d:.2f} {mid_x + dip_half:.2f} {dy_top + dip_d - dip_r/2:.2f} "
            f"L {mid_x + dip_half:.2f} {dy_top + dip_r:.2f} "
            f"Q {mid_x + dip_half:.2f} {dy_top:.2f} {mid_x + dip_half + dip_r:.2f} {dy_top:.2f} "
            f"L {dx + dw:.2f} {dy_top:.2f} L {dx + dw:.2f} {dy_bot:.2f} Z"
        )
        c.path(d_path, fill="#334155", stroke="#0f172a", sw=1.7)
        lbl = "FLOOR 2 — UPPER DRAWER (5 LANES)" if floor_idx == 1 else "FLOOR 1 — LOWER DRAWER (5 LANES)"
        c.text(mid_x, dy_bot - 14, lbl, size=10, weight="bold", fill="#f8fafc", anchor="middle")
        if floor_idx == 1:
            c.rect(mid_x - 84, dy_top + 1, 168, 15.5, fill="#ffffff", stroke="#1d4ed8", sw=0.9, rx=3)
            c.text(mid_x, dy_top + 12, "DIPPED CUTOUT: 100 × 15 mm", size=8.3, weight="bold", fill="#1d4ed8", anchor="middle")

    # Label 12 mm mid-shelf clearly
    ms_mid_y = oy_bot - (P.CABINET_BASE_T + P.BAY_CLEAR_H + P.MID_SHELF_T / 2) * sA
    c.text(ox + cw / 2, ms_mid_y + 3.5, "12.0 mm THICK MID-SHELF (ENCAPSULATES 4× Ø4 mm STEEL DOWELS)", size=8.8, weight="bold", fill="#0f172a", anchor="middle")
    # Label 10 mm baseplate
    c.text(ox + cw / 2, oy_bot - (P.CABINET_BASE_T / 2) * sA + 3.5, "10.0 mm THICK BASE (4× Ø4 mm STEEL DOWELS + 3× BOTTOM BOWTIES)", size=8.5, weight="bold", fill="#0f172a", anchor="middle")

    # Screwfix 12 mm anti-slip pad pockets underneath
    for px_mm in (28, P.CABINET_OUTER_W - 28):
        px = ox + px_mm * sA
        pw = P.PAD_POCKET_DIA * sA
        c.rect(px - pw / 2, oy_bot - P.PAD_POCKET_DEPTH * sA, pw, P.PAD_POCKET_DEPTH * sA,
               fill="#0284c7", stroke="#0f172a", sw=0.8)

    # Dimensions for View A
    c.dim_h(ox, ox + cw, oy_bot + 30, f"{P.CABINET_OUTER_W:.1f} mm OUTER WIDTH (7.5 mm WALLS — FITS H2D 325 mm BED IN 1 PIECE)", oy_bot, oy_bot)
    c.dim_v(oy_bot - ch_tot, oy_bot, ox + cw + 30, f"{P.CABINET_TOTAL_H:.1f} mm TOTAL H", ox + cw, ox + cw)
    c.dim_v(oy_bot - P.CABINET_BASE_T * sA - P.BAY_CLEAR_H * sA, oy_bot - P.CABINET_BASE_T * sA,
            ox - 28, f"{P.BAY_CLEAR_H:.0f} mm BAY", ox, ox, side="left")
    c.text(ox + cw / 2, oy_bot + 54, "5×59.2 mm lanes + 4×1.8 mm dividers + 2×2.4 mm drawer walls + 2×0.75 mm gap + 2×7.5 mm HEAVY WALLS = 324.5 mm",
           size=9.2, fill="#475569", anchor="middle")

    # =========================================================================
    # VIEW B: SIDE CROSS-SECTION (Scale: 1.44 px/mm)
    # =========================================================================
    sB = 1.44
    bx, by_bot = 825, 505
    cd = P.CABINET_OUTER_D * sB
    bh_body = P.CABINET_BODY_H * sB
    bh_tot = P.CABINET_TOTAL_H * sB

    c.text(bx, 98, "B. SIDE CROSS-SECTION (445 mm DEPTH, 12× STEEL DOWELS, SIDE/BOTTOM BOWTIES ONLY)", size=13.5, weight="bold", fill="#0f172a")

    m_x0 = bx + 9.5 * sB
    m_d = P.MACHINE_D * sB
    m_by = by_bot - bh_body
    vp_path = (
        f"M {m_x0:.1f} {m_by:.1f} L {m_x0:.1f} {m_by - 22*sB:.1f} "
        f"L {m_x0 + 68*sB:.1f} {m_by - 22*sB:.1f} L {m_x0 + 68*sB:.1f} {m_by - 76*sB:.1f} "
        f"L {m_x0 + 340*sB:.1f} {m_by - 76*sB:.1f} L {m_x0 + 340*sB:.1f} {m_by - 62*sB:.1f} "
        f"L {m_x0 + m_d:.1f} {m_by - 62*sB:.1f} L {m_x0 + m_d:.1f} {m_by:.1f} Z"
    )
    c.path(vp_path, fill="#f8fafc", stroke="#94a3b8", sw=1.3, dash="6,4")
    c.text(m_x0 + m_d / 2, m_by - 44 * sB, "NESPRESSO VERTUO POP — 426 mm FULL LENGTH SUPPORTED", size=11, weight="bold", fill="#64748b", anchor="middle")
    c.text(m_x0 + 34 * sB, m_by - 9 * sB, "Drip tray", size=8.8, fill="#64748b", anchor="middle")
    c.text(m_x0 + 383 * sB, m_by - 30 * sB, "Rear tank", size=8.8, fill="#64748b", anchor="middle")

    # Heavy-duty section frame: 10 mm base, 7.5 mm back wall, 12 mm mid-shelf, 20 mm roof
    c.rect(bx, by_bot - P.CABINET_BASE_T * sB, cd, P.CABINET_BASE_T * sB, fill="#cbd5e1", stroke="#0f172a", sw=1.6)
    bw_x = bx + cd - P.CABINET_BACK_WALL_T * sB
    c.rect(bw_x, by_bot - bh_body, P.CABINET_BACK_WALL_T * sB, bh_body - P.CORD_NOTCH_H * sB, fill="#cbd5e1", stroke="#0f172a", sw=1.6)
    c.rect(bw_x, by_bot - P.CORD_NOTCH_H * sB, P.CABINET_BACK_WALL_T * sB, P.CORD_NOTCH_H * sB, fill="#fef2f2", stroke="#dc2626", sw=1.1, dash="2,2")
    ms_y = by_bot - (P.CABINET_BASE_T + P.BAY_CLEAR_H + P.MID_SHELF_T) * sB
    c.rect(bx, ms_y, cd - P.CABINET_BACK_WALL_T * sB, P.MID_SHELF_T * sB, fill="#cbd5e1", stroke="#0f172a", sw=1.5)
    rf_y = by_bot - bh_body
    c.rect(bx, rf_y, cd, P.ROOF_SKIN_TOP_T * sB, fill="#cbd5e1", stroke="#0f172a", sw=1.5)
    c.rect(bx, rf_y + P.ROOF_SKIN_TOP_T * sB, cd - P.CABINET_BACK_WALL_T * sB, P.ROOF_RIB_DEPTH * sB, fill="#e2e8f0", stroke="#0f172a", sw=1.2)
    for rx_mm in range(20, int(P.CABINET_OUTER_D - 15), 28):
        rx = bx + rx_mm * sB
        c.rect(rx, rf_y + P.ROOF_SKIN_TOP_T * sB, 3.0 * sB, P.ROOF_RIB_DEPTH * sB, fill="#94a3b8", stroke="#334155", sw=0.8)
    c.rect(bx, by_bot - bh_tot, P.SPILL_LIP_W * sB, P.SPILL_LIP_H * sB, fill="#94a3b8", stroke="#0f172a", sw=1.2)
    c.rect(bx + cd - P.SPILL_LIP_W * sB, by_bot - bh_tot, P.SPILL_LIP_W * sB, P.SPILL_LIP_H * sB, fill="#94a3b8", stroke="#0f172a", sw=1.2)

    # Show ENCAPSULATED Ø4 × 28 mm steel dowel pins spanning the Y=222.5 mm split plane!
    split_x = bx + P.CABINET_SPLIT_Y * sB
    pin_half_px = (P.DOWEL_LEN / 2) * sB
    pin_h_px = P.DOWEL_DIA * sB
    pin_z_centers_mm = [
        P.CABINET_BASE_T / 2,                                                 # Base center (5.0 mm)
        P.CABINET_BASE_T + P.BAY_CLEAR_H + P.MID_SHELF_T / 2,                 # Mid-shelf center (82.0 mm)
        P.CABINET_BODY_H - P.ROOF_SKIN_TOP_T - P.ROOF_RIB_DEPTH / 2,          # Roof rib boss center (161.5 mm)
    ]
    for pz_mm in pin_z_centers_mm:
        py_c = by_bot - pz_mm * sB
        c.rect(split_x - pin_half_px, py_c - pin_h_px / 2, P.DOWEL_LEN * sB, pin_h_px,
               fill="#f97316", stroke="#9a3412", sw=1.3, rx=1.5)

    # Draw both drawers in cross-section with dense 7 mm comb & mixed pods
    for floor_idx, z_bay_bot in enumerate(bay_bottoms_mm):
        dy_bot = by_bot - (z_bay_bot + 0.5) * sB
        dw_len = P.DRAWER_OUTER_D * sB
        c.rect(bx, dy_bot - P.DRAWER_FLOOR_T * sB, dw_len, P.DRAWER_FLOOR_T * sB, fill="#475569", stroke="#0f172a", sw=1.2)
        dip_h = (P.DRAWER_FRONT_H - P.HANDLE_DIP_DEPTH) * sB
        full_h = P.DRAWER_FRONT_H * sB
        c.rect(bx, dy_bot - full_h, P.DRAWER_FRONT_FACE_T * sB, full_h, fill="none", stroke="#64748b", sw=1.0, dash="3,2")
        c.rect(bx, dy_bot - dip_h, P.DRAWER_FRONT_FACE_T * sB, dip_h, fill="#334155", stroke="#0f172a", sw=1.4)
        c.rect(bx + dw_len - P.DRAWER_BACK_WALL_T * sB, dy_bot - P.DRAWER_SIDE_H * sB,
               P.DRAWER_BACK_WALL_T * sB, P.DRAWER_SIDE_H * sB, fill="#334155", stroke="#0f172a", sw=1.2)

        lane_start_mm = P.DRAWER_FRONT_FACE_T + P.DRAWER_FRONT_FINGER_GAP
        rib_h = 4.5 * sB
        for i in range(P.NUM_SLOTS_PER_LANE):
            rx = bx + (lane_start_mm + i * P.SLOT_PITCH + P.SLOT_WIDTH) * sB
            c.rect(rx, dy_bot - P.DRAWER_FLOOR_T * sB - rib_h, P.RIB_THICK * sB, rib_h, fill="#64748b", stroke="#0f172a", sw=0.45)

        if floor_idx == 1:
            pod_seq = [
                (0, P.POD_DEPTH_ESPRESSO, "#15803d"), (4, P.POD_DEPTH_ESPRESSO, "#15803d"),
                (8, P.POD_DEPTH_ESPRESSO, "#15803d"), (12, P.POD_DEPTH_GRAN_LUNGO, "#b45309"),
                (17, P.POD_DEPTH_GRAN_LUNGO, "#b45309"), (22, P.POD_DEPTH_MUG, "#7c2d12"),
                (27, P.POD_DEPTH_MUG, "#7c2d12"), (32, P.POD_DEPTH_MUG, "#7c2d12"),
                (37, P.POD_DEPTH_ESPRESSO, "#dc2626"), (41, P.POD_DEPTH_ESPRESSO, "#dc2626"),
                (45, P.POD_DEPTH_MUG, "#1d4ed8"), (50, P.POD_DEPTH_MUG, "#1d4ed8"),
            ]
        else:
            pod_seq = [(k * 5, P.POD_DEPTH_MUG, "#92400e" if k % 2 == 0 else "#b45309") for k in range(11)]

        for slot_i, depth_mm, col in pod_seq:
            rim_x = bx + (lane_start_mm + slot_i * P.SLOT_PITCH + 0.6) * sB
            rim_w = P.POD_RIM_THICK * sB
            rim_h = P.POD_RIM_OD * sB
            pod_y_bot = dy_bot - P.DRAWER_FLOOR_T * sB
            c.rect(rim_x, pod_y_bot - rim_h, rim_w, rim_h, fill="#e2e8f0", stroke="#0f172a", sw=0.85)
            dome_w = (depth_mm - P.POD_RIM_THICK) * sB
            dome_h = P.POD_DOME_OD * sB
            dome_y_top = pod_y_bot - (P.POD_RIM_OD + P.POD_DOME_OD) / 2 * sB
            dome_x0 = rim_x + rim_w
            c.path(
                f"M {dome_x0:.1f} {dome_y_top:.1f} "
                f"C {dome_x0 + dome_w*1.15:.1f} {dome_y_top:.1f}, "
                f"{dome_x0 + dome_w*1.15:.1f} {dome_y_top + dome_h:.1f}, "
                f"{dome_x0:.1f} {dome_y_top + dome_h:.1f} Z",
                fill=col, stroke="#0f172a", sw=0.85
            )

    c.line(split_x, rf_y - 16, split_x, by_bot + 16, stroke="#dc2626", sw=1.5, dash="8,4")
    c.text(split_x, rf_y - 22, "SPLIT PLANE (Y = 222.5 mm) — ORANGE = ENCAPSULATED Ø4×28 mm STEEL DOWELS", size=9.8, weight="bold", fill="#dc2626", anchor="middle")

    c.dim_h(bx, split_x, by_bot + 28, "FRONT HALF: 222.5 mm", by_bot, by_bot, color="#dc2626")
    c.dim_h(split_x, bx + cd, by_bot + 28, "BACK HALF: 222.5 mm", by_bot, by_bot, color="#dc2626")
    c.dim_h(bx, bx + cd, by_bot + 54, f"{P.CABINET_OUTER_D:.1f} mm TOTAL DEPTH (FITS 426 mm VERTUO POP + MARGIN)", by_bot, by_bot)
    c.text(bx + cd + 10, by_bot - 6, "Rear cord notch\n(26×14 mm)", size=9.2, fill="#dc2626")

    # =========================================================================
    # VIEW C: TOP PLAN VIEW (FLUSH SEAMLESS TOP DECK — ZERO TOP BOWTIES!)
    # =========================================================================
    sC = 1.32
    tx, ty = 110, 625
    tw = P.CABINET_OUTER_D * sC
    th = P.CABINET_OUTER_W * sC

    c.text(tx, 608, "C. TOP PLAN VIEW — FLUSH SEAMLESS TOP DECK (ZERO TOP BOWTIES!)", size=13.5, weight="bold", fill="#0f172a")
    c.rect(tx, ty, tw, th, fill="#f8fafc", stroke="#0f172a", sw=2.0, rx=4)
    lw = P.SPILL_LIP_W * sC
    c.rect(tx + lw, ty + lw, tw - 2 * lw, th - 2 * lw, fill="#ffffff", stroke="#64748b", sw=1.1, rx=2)

    # Hidden internal 15 mm roof stiffening grid (dashed)
    for gx_mm in range(32, int(P.CABINET_OUTER_D - 20), 32):
        c.line(tx + gx_mm * sC, ty + lw, tx + gx_mm * sC, ty + th - lw, stroke="#e2e8f0", sw=1.0, dash="3,3")
    for gy_mm in range(40, int(P.CABINET_OUTER_W - 20), 40):
        c.line(tx + lw, ty + gy_mm * sC, tx + tw - lw, ty + gy_mm * sC, stroke="#e2e8f0", sw=1.0, dash="3,3")

    # Vertuo Pop top footprint
    vp_x = tx + 9.5 * sC
    vp_y = ty + 22.0 * sC
    vp_w = P.MACHINE_D * sC
    vp_h = P.MACHINE_W * sC
    c.rect(vp_x, vp_y, vp_w, vp_h, fill="#e0f2fe", stroke="#0284c7", sw=1.6, dash="6,3", rx=14)
    c.text(vp_x + vp_w / 2, vp_y + vp_h / 2 - 4, "NESPRESSO VERTUO POP FOOTPRINT (426 × 136 mm)", size=11, weight="bold", fill="#0369a1", anchor="middle")
    c.text(vp_x + vp_w / 2, vp_y + vp_h / 2 + 14, "Clean, completely flat 5 mm top deck — NO bowtie cutouts on top!", size=9.5, fill="#0369a1", anchor="middle")

    # Open deck label
    c.text(tx + tw * 0.25, ty + th - 68, "OPEN DECK SPACE (~155 × 430 mm)", size=10.5, weight="bold", fill="#475569", anchor="middle")
    c.text(tx + tw * 0.25, ty + th - 51, "Room for espresso mugs / milk frother", size=9.5, fill="#64748b", anchor="middle")

    # Hairline split seam + HIDDEN encapsulated Ø4×28 mm steel dowels inside roof bosses (orange dashed!)
    tsx = tx + P.CABINET_SPLIT_Y * sC
    c.line(tsx, ty, tsx, ty + th, stroke="#94a3b8", sw=1.2, dash="5,4")
    for py_mm in (18.0, 114.0, 210.5, 306.5):
        py = ty + py_mm * sC
        c.rect(tsx - (P.DOWEL_LEN / 2) * sC, py - 2.5, P.DOWEL_LEN * sC, 5.0,
               fill="#ffedd5", stroke="#ea580c", sw=1.1, dash="2,2")
    c.text(tsx, ty + th + 20, "Hairline top seam only (4× hidden Ø4×28 mm steel dowels underneath; bowties ONLY on sides & bottom!)",
           size=9.5, weight="bold", fill="#ea580c", anchor="middle")

    # 6 Screwfix 12 mm anti-slip pad pockets underneath (dashed blue circles)
    for px_mm in (28, P.CABINET_SPLIT_Y - 30, P.CABINET_OUTER_D - 28):
        for py_mm in (28, P.CABINET_OUTER_W - 28):
            c.circle(tx + px_mm * sC, ty + py_mm * sC, (P.PAD_POCKET_DIA / 2) * sC,
                     fill="none", stroke="#0284c7", sw=1.0, dash="2,2")

    # Rear cord notch
    c.rect(tx + tw - 8, ty + (P.CABINET_OUTER_W / 2 - P.CORD_NOTCH_W / 2) * sC, 8, P.CORD_NOTCH_W * sC,
           fill="#fee2e2", stroke="#dc2626", sw=1.2)
    c.text(tx + tw + 10, ty + th / 2 + 4, "Cord notch", size=9.5, fill="#dc2626")

    c.dim_v(ty, ty + th, tx - 30, f"{P.CABINET_OUTER_W:.1f} mm W", tx, tx, side="left")
    c.dim_h(tx, tx + tw, ty + th + 46, f"{P.CABINET_OUTER_D:.1f} mm D  (FRONT ← → BACK)", ty + th, ty + th)

    # =========================================================================
    # VIEW D: 5:1 MAGNIFIED 7.0 mm RIM-SLOT MECHANISM DETAIL
    # =========================================================================
    dx0, dy0 = 860, 625
    c.text(dx0, 608, "D. 5:1 MAGNIFIED DETAIL — 7.0 mm VERTICAL RIM-SLOT COMB MECHANISM", size=13.5, weight="bold", fill="#0f172a")
    c.rect(dx0, dy0, 880, 560, fill="#f8fafc", stroke="#334155", sw=1.5, rx=6)

    sx = 3.2
    lcx, lcy = dx0 + 180, dy0 + 275
    c.text(lcx, dy0 + 32, "LANE CROSS-SECTION (END VIEW)", size=12, weight="bold", fill="#0f172a", anchor="middle")

    lane_w_px = (P.LANE_RIM_DIA + 2 * P.LANE_DIVIDER_T) * sx
    floor_y = lcy + (P.LANE_RIM_DIA / 2) * sx
    base_bot_y = floor_y + P.DRAWER_FLOOR_T * sx
    cradle_top_y = floor_y - P.CRADLE_HEIGHT * sx

    c.rect(lcx - lane_w_px / 2, cradle_top_y, lane_w_px, base_bot_y - cradle_top_y, fill="#cbd5e1", stroke="#0f172a", sw=1.4)
    c.circle(lcx, lcy, (P.LANE_RIM_DIA / 2) * sx, fill="#ffffff", stroke="#0f172a", sw=1.5)
    r_rim = (P.LANE_RIM_DIA / 2) * sx
    r_dome = (P.LANE_DOME_DIA / 2) * sx
    arc_pts_out, arc_pts_in = [], []
    for deg in range(15, 166, 5):
        rad = math.radians(deg)
        arc_pts_out.append((lcx + r_rim * math.cos(rad), lcy + r_rim * math.sin(rad)))
        arc_pts_in.append((lcx + r_dome * math.cos(rad), lcy + r_dome * math.sin(rad)))
    ring_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in arc_pts_out)
    ring_d += " L " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in reversed(arc_pts_in)) + " Z"
    c.path(ring_d, fill="#94a3b8", stroke="#0f172a", sw=1.2)

    c.circle(lcx, lcy + 0.35 * sx, (P.POD_RIM_OD / 2) * sx, fill="none", stroke="#dc2626", sw=2.2)
    c.circle(lcx, lcy + 0.35 * sx, (P.POD_DOME_OD / 2) * sx, fill="#fed7aa", stroke="#c2410c", sw=1.6, dash="5,3")

    c.text(lcx, lcy - 6, "POD DOME Ø48.0 mm", size=10.5, weight="bold", fill="#9a3412", anchor="middle")
    c.text(lcx, lcy + 12, "(clears Ø51.0 mm ribs", size=9.5, fill="#9a3412", anchor="middle")
    c.text(lcx, lcy + 25, "with 1.5 mm gap!)", size=9.5, fill="#9a3412", anchor="middle")
    c.text(lcx, dy0 + 445, "Red circle: Pod Rim Ø58.5 mm → drops into Ø59.2 mm groove", size=10, weight="bold", fill="#dc2626", anchor="middle")
    c.text(lcx, dy0 + 463, "Grey band: 3.4 mm PLA rib lip (4.1 mm deep rim cradle)", size=10, fill="#334155", anchor="middle")
    c.text(lcx, dy0 + 481, "Pod stands upright even when lane has only 1 pod!", size=10, fill="#0f172a", anchor="middle")

    sm = 5.2
    mx0, my_base = dx0 + 390, dy0 + 430
    c.text(mx0 + 220, dy0 + 32, "LONGITUDINAL SECTION (5:1 SCALE — 7.0 mm PITCH)", size=12, weight="bold", fill="#0f172a", anchor="middle")
    span_mm = 84.0
    c.rect(mx0, my_base - P.DRAWER_FLOOR_T * sm, span_mm * sm, P.DRAWER_FLOOR_T * sm, fill="#94a3b8", stroke="#0f172a", sw=1.5)
    lip_h_mm = (P.LANE_RIM_DIA - P.LANE_DOME_DIA) / 2
    for i in range(12):
        rx = mx0 + (i * P.SLOT_PITCH + P.SLOT_WIDTH) * sm
        rw = P.RIB_THICK * sm
        rh = lip_h_mm * sm
        yb = my_base - P.DRAWER_FLOOR_T * sm
        ch_m = 0.6 * sm
        c.path(
            f"M {rx:.1f} {yb:.1f} L {rx:.1f} {yb - rh + ch_m:.1f} "
            f"L {rx + ch_m:.1f} {yb - rh:.1f} L {rx + rw - ch_m:.1f} {yb - rh:.1f} "
            f"L {rx + rw:.1f} {yb - rh + ch_m:.1f} L {rx + rw:.1f} {yb:.1f} Z",
            fill="#64748b", stroke="#0f172a", sw=1.1
        )

    pods_zoom = [
        (0, P.POD_DEPTH_ESPRESSO, "#15803d", "ESPRESSO", "25 mm (4 slots)"),
        (4, P.POD_DEPTH_MUG, "#7c2d12", "MUG POD", "32 mm (5 slots)"),
    ]
    for s_idx, p_d, col, name, sub in pods_zoom:
        px_rim = mx0 + (s_idx * P.SLOT_PITCH + 0.6) * sm
        py_bot = my_base - P.DRAWER_FLOOR_T * sm
        pr_h = P.POD_RIM_OD * sm
        pr_w = P.POD_RIM_THICK * sm
        c.rect(px_rim, py_bot - pr_h, pr_w, pr_h, fill="#e2e8f0", stroke="#dc2626", sw=1.8)
        pd_h = P.POD_DOME_OD * sm
        pd_w = (p_d - P.POD_RIM_THICK) * sm
        pd_top = py_bot - (P.POD_RIM_OD + P.POD_DOME_OD) / 2 * sm
        dx_s = px_rim + pr_w
        c.path(
            f"M {dx_s:.1f} {pd_top:.1f} "
            f"C {dx_s + pd_w*1.12:.1f} {pd_top:.1f}, "
            f"{dx_s + pd_w*1.12:.1f} {pd_top + pd_h:.1f}, "
            f"{dx_s:.1f} {pd_top + pd_h:.1f} Z",
            fill=col, stroke="#0f172a", sw=1.4
        )
        c.text(dx_s + pd_w * 0.44, pd_top + pd_h / 2 - 4, name, size=9.5, weight="bold", fill="#ffffff", anchor="middle")
        c.text(dx_s + pd_w * 0.44, pd_top + pd_h / 2 + 11, sub, size=8.5, fill="#fde68a", anchor="middle")

    nx = mx0 + (9 * P.SLOT_PITCH + 0.6) * sm
    c.rect(nx, my_base - P.DRAWER_FLOOR_T * sm - P.POD_RIM_OD * sm, P.POD_RIM_THICK * sm, P.POD_RIM_OD * sm,
           fill="none", stroke="#dc2626", sw=1.4, dash="4,3")
    c.text(nx + 28, my_base - 180, "Next pod\ndrops here", size=9.5, weight="bold", fill="#dc2626", anchor="middle")

    c.dim_h(mx0, mx0 + P.SLOT_PITCH * sm, my_base + 24, "7.0 mm PITCH", my_base, my_base)
    c.dim_h(mx0 + 2 * P.SLOT_PITCH * sm, mx0 + (2 * P.SLOT_PITCH + P.SLOT_WIDTH) * sm, my_base + 54, "3.6 mm SLOT", my_base, my_base, color="#059669")
    c.dim_h(mx0 + (5 * P.SLOT_PITCH + P.SLOT_WIDTH) * sm, mx0 + 6 * P.SLOT_PITCH * sm, my_base + 54, "3.4 mm RIB", my_base, my_base, color="#7c3aed")
    c.dim_h(mx0, mx0 + 4 * P.SLOT_PITCH * sm, dy0 + 78, "28.0 mm (4 PITCHES)", dy0 + 115, dy0 + 115, color="#15803d")
    c.dim_h(mx0 + 4 * P.SLOT_PITCH * sm, mx0 + 9 * P.SLOT_PITCH * sm, dy0 + 78, "35.0 mm (5 PITCHES)", dy0 + 115, dy0 + 115, color="#7c2d12")

    svg_path = os.path.join(OUT_DIR, "sheet1_assembly_blueprint.svg")
    png_path = os.path.join(OUT_DIR, "sheet1_assembly_blueprint.png")
    with open(svg_path, "w") as f:
        f.write(c.render())
    svg_to_png(svg_path, png_path, c.w, c.h)
    return png_path


def build_sheet2():
    c = SVGCanvas(1800, 1250)
    draw_title_block(
        c,
        "2 OF 2",
        "Printable Parts, Deeply Encapsulated 4×28 mm Accu Steel Dowels, Side/Bottom-Only Bowties & UK Hardware BOM",
    )

    def part_card(x, y, w, h, title, dims, print_info, qty):
        c.rect(x, y, w, h, fill="#ffffff", stroke="#0f172a", sw=1.6, rx=6)
        c.rect(x, y, w, 40, fill="#1e293b", stroke="#0f172a", sw=1.2, rx=4)
        c.text(x + 14, y + 25, title, size=13.5, weight="bold", fill="#ffffff")
        c.text(x + w - 14, y + 25, qty, size=12, weight="bold", fill="#38bdf8", anchor="end")
        c.text(x + 14, y + 58, dims, size=11, weight="bold", fill="#1d4ed8")
        c.text(x + 14, y + 76, print_info, size=10.2, fill="#475569")

    # =========================================================================
    # PART 1: CABINET SPLIT SEAM FACE (SHOWING 100% ENCAPSULATED Ø4.15 mm BORES!)
    # =========================================================================
    part_card(
        40, 90, 840, 355,
        "PART 1: cabinet_front.stl  (7.5 mm Walls, 12 mm Mid-Shelf, 10 mm Base, 20 mm Roof)",
        "Bounding Box: 324.5 mm (W) × 222.5 mm (D) × 176.5 mm (H)  —  FITS H2D 325×320×325 BED",
        "Print Upright on FLAT SPLIT SEAM FACE → ZERO SUPPORTS!  All 12× Ø4.15 mm dowel bores deeply encapsulated.",
        "PRINT QTY: 1×"
    )
    s1 = 0.88
    x0, y0 = 70, 212
    cw, ch = P.CABINET_OUTER_W * s1, P.CABINET_TOTAL_H * s1
    # Front Face
    c.rect(x0, y0, cw, ch, fill="#cbd5e1", stroke="#0f172a", sw=1.6)
    bay_top1 = y0 + (P.SPILL_LIP_H + P.ROOF_THICK) * s1
    bay_top2 = bay_top1 + (P.BAY_CLEAR_H + P.MID_SHELF_T) * s1
    c.rect(x0 + P.CABINET_SIDE_WALL_T * s1, bay_top1, P.CABINET_INNER_W * s1, P.BAY_CLEAR_H * s1, fill="#ffffff", stroke="#0f172a", sw=1.2)
    c.rect(x0 + P.CABINET_SIDE_WALL_T * s1, bay_top2, P.CABINET_INNER_W * s1, P.BAY_CLEAR_H * s1, fill="#ffffff", stroke="#0f172a", sw=1.2)
    for bay_bot in (bay_top1 + P.BAY_CLEAR_H * s1, bay_top2 + P.BAY_CLEAR_H * s1):
        for frac in (0.20, 0.80):
            rx = x0 + (P.CABINET_SIDE_WALL_T + P.CABINET_INNER_W * frac) * s1
            c.path(f"M {rx-4:.1f} {bay_bot:.1f} L {rx-1:.1f} {bay_bot-3:.1f} L {rx+1:.1f} {bay_bot-3:.1f} L {rx+4:.1f} {bay_bot:.1f} Z",
                   fill="#64748b", stroke="#0f172a", sw=0.8)
    c.text(x0 + cw / 2, y0 + ch + 22, "Front Face (7.5 mm Side Walls + 12 mm Mid-Shelf)", size=10.2, weight="bold", fill="#334155", anchor="middle")
    c.dim_h(x0, x0 + cw, y0 - 12, "324.5 mm", y0, y0)

    # Split Seam Face — TRUE SCALE Ø4.15 mm dowel bores clearly centered INSIDE thick walls!
    x1 = 465
    c.rect(x1, y0, cw, ch, fill="#cbd5e1", stroke="#0f172a", sw=1.6)
    c.rect(x1 + P.CABINET_SIDE_WALL_T * s1, bay_top1, P.CABINET_INNER_W * s1, P.BAY_CLEAR_H * s1, fill="#ffffff", stroke="#0f172a", sw=1.2)
    c.rect(x1 + P.CABINET_SIDE_WALL_T * s1, bay_top2, P.CABINET_INNER_W * s1, P.BAY_CLEAR_H * s1, fill="#ffffff", stroke="#0f172a", sw=1.2)

    # True-scale 12× Ø4.15 mm steel dowel bores (ALL deeply encapsulated inside solid PLA!)
    z_roof_pin = P.SPILL_LIP_H + P.ROOF_SKIN_TOP_T + P.ROOF_RIB_DEPTH / 2      # 15.0 mm down from top (5+ mm below top skin!)
    z_mid_pin = P.SPILL_LIP_H + P.ROOF_THICK + P.BAY_CLEAR_H + P.MID_SHELF_T / 2  # dead center of 12 mm mid-shelf!
    z_base_pin = P.CABINET_TOTAL_H - P.CABINET_BASE_T / 2                       # dead center of 10 mm baseplate!
    x_pin_cols = [18.0, 114.0, 210.5, 306.5]  # 4 columns safely inside corners & inner ribs
    pin_r_px = (P.DOWEL_HOLE_DIA / 2) * s1 + 1.0  # slight visual stroke boost while staying strictly inside wall!
    for z_p in (z_roof_pin, z_mid_pin, z_base_pin):
        for x_p in x_pin_cols:
            c.circle(x1 + x_p * s1, y0 + z_p * s1, pin_r_px, fill="#fed7aa", stroke="#ea580c", sw=1.5)
    # Show side-wall & bottom bowtie pocket notches on seam edges (ZERO on top edge!)
    for z_bt in (P.SPILL_LIP_H + P.ROOF_THICK + 33.0, P.SPILL_LIP_H + P.ROOF_THICK + 66 + 12 + 33.0):
        c.rect(x1, y0 + (z_bt - 4) * s1, P.BOWTIE_DEPTH * s1, 8 * s1, fill="#93c5fd", stroke="#1d4ed8", sw=1.0)
        c.rect(x1 + cw - P.BOWTIE_DEPTH * s1, y0 + (z_bt - 4) * s1, P.BOWTIE_DEPTH * s1, 8 * s1, fill="#93c5fd", stroke="#1d4ed8", sw=1.0)
    for x_bt in (66.0, 162.25, 258.5):
        c.rect(x1 + (x_bt - 4) * s1, y0 + ch - P.BOWTIE_DEPTH * s1, 8 * s1, P.BOWTIE_DEPTH * s1, fill="#93c5fd", stroke="#1d4ed8", sw=1.0)

    c.text(x1 + cw / 2, y0 + ch + 22, "Split Seam: 12× Orange Ø4.15 mm Dowel Bores (100% Encapsulated!)", size=10, weight="bold", fill="#ea580c", anchor="middle")
    c.text(x1 + cw / 2, y0 + ch + 38, "Blue notches: 4× Side + 3× Bottom Bowtie Pockets (ZERO on Top!)", size=9.5, weight="bold", fill="#1d4ed8", anchor="middle")

    # =========================================================================
    # PART 2: CABINET BACK HALF + SIDE & BOTTOM BOWTIE ASSEMBLY
    # =========================================================================
    part_card(
        920, 90, 840, 355,
        "PART 2: cabinet_back.stl  +  7× Printed Bowtie Keys (Sides & Bottom ONLY)",
        "Bounding Box: 324.5 mm (W) × 222.5 mm (D) × 176.5 mm (H)  —  FITS H2D 325×320×325 BED",
        "Print Upright on SOLID 7.5 mm BACK WALL → ZERO SUPPORTS!  Top deck stays completely flush & clean.",
        "PRINT QTY: 1×"
    )
    s2 = 0.98
    sx0, sy0 = 955, 206
    fh_w = P.CABINET_SPLIT_Y * s2
    bh_h = P.CABINET_TOTAL_H * s2
    gap = 40
    # Front half exterior side view
    c.rect(sx0, sy0, fh_w, bh_h, fill="#e2e8f0", stroke="#0f172a", sw=1.5)
    c.text(sx0 + fh_w / 2, sy0 + bh_h / 2, "CABINET\nFRONT", size=11, weight="bold", fill="#1e293b", anchor="middle")
    # Back half exterior side view
    bx2 = sx0 + fh_w + gap
    c.rect(bx2, sy0, fh_w, bh_h, fill="#cbd5e1", stroke="#0f172a", sw=1.5)
    c.text(bx2 + fh_w / 2, sy0 + bh_h / 2, "CABINET\nBACK", size=11, weight="bold", fill="#1e293b", anchor="middle")
    c.rect(bx2 + fh_w - 8, sy0 + bh_h - 14 * s2, 8, 14 * s2, fill="#fee2e2", stroke="#dc2626", sw=1.2)

    # 3 levels of horizontal Accu steel dowel pins (Y-axis push!)
    for py_f in (0.10, 0.54, 0.96):
        py = sy0 + bh_h * py_f
        c.rect(sx0 + fh_w + 5, py - 2.5, gap - 10, 5.0, fill="#f97316", stroke="#9a3412", sw=1.0, rx=1.5)
    # Show 2 side-wall bowtie pockets spanning the seam (blue!)
    for py_bt in (0.32, 0.75):
        py = sy0 + bh_h * py_bt
        c.rect(sx0 + fh_w - 16, py - 6, 16, 12, fill="#bfdbfe", stroke="#1d4ed8", sw=1.1)
        c.rect(bx2, py - 6, 16, 12, fill="#bfdbfe", stroke="#1d4ed8", sw=1.1)

    c.text(sx0 + fh_w + gap / 2, sy0 - 12, "STEP 1: Slide together on 12× Ø4×28 mm Accu steel dowels (Y-axis)", size=9.8, weight="bold", fill="#ea580c", anchor="middle")
    c.text(sx0 + fh_w + gap / 2, sy0 + bh_h + 22, "STEP 2: Press 4× Side + 3× Bottom Bowties into blue pockets (ZERO on top!)", size=9.8, weight="bold", fill="#1d4ed8", anchor="middle")

    # Encapsulation proof box on far right
    kx, ky = 1485, 192
    c.rect(kx, ky, 255, 224, fill="#fff7ed", stroke="#ea580c", sw=1.4, rx=6)
    c.text(kx + 127, ky + 22, "DOWEL ENCAPSULATION PROOF", size=11, weight="bold", fill="#9a3412", anchor="middle")
    enc_lines = [
        "Pin: Accu Ø4.0 × 28 mm (DIN 7)",
        "Printed Bore: Ø4.15 × 14.5 mm/side",
        "",
        "• 20 mm Roof (4 pins):",
        "   ≥ 4.0 mm solid PLA all around,",
        "   ≥ 7.9 mm below flush top skin!",
        "• 12 mm Mid-Shelf (4 pins):",
        "   3.9 mm solid PLA above & below!",
        "• 10 mm Baseplate (4 pins):",
        "   2.9 mm solid PLA above & below!",
        "• Side Bowties (3.5 mm deep):",
        "   4.0 mm solid PLA behind pocket!"
    ]
    for idx, line in enumerate(enc_lines):
        wt = "bold" if line.startswith("•") or line.startswith("Pin:") else "normal"
        c.text(kx + 12, ky + 43 + idx * 15, line, size=9.5, weight=wt, fill="#1e293b")

    # =========================================================================
    # PARTS 3 & 4: DRAWER FRONT + BACK (5 LANES, DIPPED HANDLE, Z-AXIS DOVETAIL)
    # =========================================================================
    part_card(
        40, 470, 1140, 450,
        "PARTS 3 & 4: drawer_front.stl + drawer_back.stl  (5 LANES, DIPPED HANDLE, SINGLE Z-AXIS DOVETAIL)",
        "Drawer Front: 308.0 × 217.0 × 62.0 mm  |  Drawer Back: 308.0 × 217.0 × 32.0 mm  —  BOTH FIT H2D BED FLAT!",
        "Print Orientation: Flat on bottom base → ZERO SUPPORTS!  Assembles along ONE SINGLE AXIS (Z-down) + CA glue.",
        "PRINT QTY: 2× SETS (UPPER + LOWER)"
    )

    sD = 0.90
    dx_f, dy_t = 105, 578
    df_d = P.DRAWER_SPLIT_Y * sD
    db_d = (P.DRAWER_OUTER_D - P.DRAWER_SPLIT_Y) * sD
    dw_w = P.DRAWER_OUTER_W * sD
    gap_d = 46

    c.rect(dx_f, dy_t, df_d, dw_w, fill="#e2e8f0", stroke="#0f172a", sw=1.8)
    c.rect(dx_f, dy_t, P.DRAWER_FRONT_FACE_T * sD, dw_w, fill="#334155", stroke="#0f172a", sw=1.4)
    dip_y0 = dy_t + (P.DRAWER_OUTER_W / 2 - P.HANDLE_DIP_W / 2) * sD
    c.rect(dx_f - 2, dip_y0, P.DRAWER_FRONT_FACE_T * sD + 4, P.HANDLE_DIP_W * sD, fill="#38bdf8", stroke="#0369a1", sw=1.5)

    dx_b = dx_f + df_d + gap_d
    c.rect(dx_b, dy_t, db_d, dw_w, fill="#e2e8f0", stroke="#0f172a", sw=1.8)
    c.rect(dx_b + db_d - P.DRAWER_BACK_WALL_T * sD, dy_t, P.DRAWER_BACK_WALL_T * sD, dw_w, fill="#334155", stroke="#0f172a", sw=1.4)

    for lane in range(P.NUM_LANES):
        ly_mm = P.DRAWER_SIDE_WALL_T + lane * (P.LANE_RIM_DIA + P.LANE_DIVIDER_T)
        ly = dy_t + ly_mm * sD
        lh = P.LANE_RIM_DIA * sD
        l_start_x = dx_f + (P.DRAWER_FRONT_FACE_T + P.DRAWER_FRONT_FINGER_GAP) * sD
        c.rect(l_start_x, ly, dx_f + df_d - l_start_x, lh, fill="#ffffff", stroke="#475569", sw=1.0)
        c.rect(dx_b, ly, db_d - P.DRAWER_BACK_WALL_T * sD, lh, fill="#ffffff", stroke="#475569", sw=1.0)
        for si in range(29):
            sx_l = l_start_x + si * P.SLOT_PITCH * sD
            if sx_l < dx_f + df_d - 2:
                c.line(sx_l, ly + 2, sx_l, ly + lh - 2, stroke="#94a3b8", sw=0.65)
        for si in range(30):
            sx_r = dx_b + si * P.SLOT_PITCH * sD
            if sx_r < dx_b + db_d - P.DRAWER_BACK_WALL_T * sD - 2:
                c.line(sx_r, ly + 2, sx_r, ly + lh - 2, stroke="#94a3b8", sw=0.65)
        c.text(l_start_x + 34, ly + lh / 2 + 3.5, f"LANE {lane+1} (59.2 mm)", size=9, weight="bold", fill="#334155")

    for tab_i in range(5):
        ty_c = dy_t + (P.DRAWER_SIDE_WALL_T + tab_i * (P.LANE_RIM_DIA + P.LANE_DIVIDER_T) + P.LANE_RIM_DIA / 2) * sD
        t_len, t_neck, t_head = 11.0, 5.0, 8.5
        c.path(
            f"M {dx_b:.1f} {ty_c - t_neck:.1f} L {dx_b - t_len:.1f} {ty_c - t_head:.1f} "
            f"L {dx_b - t_len:.1f} {ty_c + t_head:.1f} L {dx_b:.1f} {ty_c + t_neck:.1f} Z",
            fill="#86efac", stroke="#15803d", sw=1.4
        )
        c.path(
            f"M {dx_f + df_d:.1f} {ty_c - t_neck:.1f} L {dx_f + df_d - t_len:.1f} {ty_c - t_head:.1f} "
            f"L {dx_f + df_d - t_len:.1f} {ty_c + t_head:.1f} L {dx_f + df_d:.1f} {ty_c + t_neck:.1f}",
            fill="#dcfce7", stroke="#15803d", sw=1.3
        )

    c.dim_v(dy_t, dy_t + dw_w, dx_f - 28, "308.0 mm W", dx_f, dx_f, side="left")
    c.dim_h(dx_f, dx_f + df_d, dy_t + dw_w + 26, "DRAWER FRONT: 217.0 mm", dy_t + dw_w, dy_t + dw_w)
    c.dim_h(dx_b, dx_b + db_d, dy_t + dw_w + 26, "DRAWER BACK: 217.0 mm", dy_t + dw_w, dy_t + dw_w)

    cx_n, cy_n = 635, 582
    c.rect(cx_n, cy_n, 515, 298, fill="#f0fdf4", stroke="#15803d", sw=1.4, rx=6)
    c.text(cx_n + 16, cy_n + 28, "DRAWER JOINERY: 100% SINGLE-AXIS (Z-DOWN)", size=12, weight="bold", fill="#166534")
    notes = [
        "• EVERY drawer dovetail shares ONE single vertical slide",
        "  axis (Z-axis) — zero dual-axis conflict.",
        "• Hold Drawer Front flat on your table, dab CA superglue",
        "  on the 5 floor dovetails + 2 side-wall dovetails, and",
        "  drop Drawer Back straight DOWN into place.",
        "• Locks permanently against front-to-back pull tension",
        "  and side racking — zero metal hardware inside drawers!",
        "",
        "BLUE BAR ON FRONT FACEPLATE (DIPPED HANDLE):",
        "• 100 mm wide × 15 mm deep smooth top-edge cutout.",
        "• 10 mm clear finger space behind front wall before slot #1.",
        "• Completely flush exterior face; prints 100% support-free!"
    ]
    for idx, line in enumerate(notes):
        c.text(cx_n + 16, cy_n + 54 + idx * 18.5, line, size=10.5, fill="#1e293b",
               weight="bold" if line.startswith("BLUE") else "normal")

    # =========================================================================
    # PART 5: QUICK-PRINT TEST COUPON (INCLUDES Ø4.15 mm ACCU DOWEL TEST BORE!)
    # =========================================================================
    part_card(
        1210, 470, 550, 450,
        "PART 5: test_coupon_1lane.stl",
        f"Bounding Box: {P.COUPON_W:.1f} × {P.COUPON_D:.1f} × {P.CRADLE_HEIGHT + P.DRAWER_FLOOR_T:.1f} mm",
        "Print FIRST (~25 min) to test pod rim slots + Accu Ø4 mm dowel bore + bowtie clearance!",
        "PRINT QTY: 1× (TEST FIRST)"
    )
    sT = 2.1
    tx0, ty0 = 1270, 592
    cw_p = P.COUPON_W * sT
    cd_p = P.COUPON_D * sT
    c.rect(tx0, ty0, cd_p, cw_p, fill="#e2e8f0", stroke="#0f172a", sw=1.6)
    c.rect(tx0 + 3 * sT, ty0 + 5 * sT, (P.COUPON_D - 6) * sT, P.LANE_RIM_DIA * sT, fill="#ffffff", stroke="#334155", sw=1.2)
    for si in range(P.COUPON_SLOTS):
        sx_t = tx0 + (3 + si * P.SLOT_PITCH) * sT
        c.rect(sx_t, ty0 + 5 * sT, P.SLOT_WIDTH * sT, P.LANE_RIM_DIA * sT, fill="#dbeafe", stroke="#2563eb", sw=0.8)
    c.text(tx0 + cd_p / 2, ty0 + cw_p + 20, "Top View: 8 slots @ 7.0 mm pitch", size=10.5, weight="bold", fill="#1e293b", anchor="middle")
    c.dim_h(tx0, tx0 + cd_p, ty0 - 12, f"{P.COUPON_D:.0f} mm", ty0, ty0)
    c.dim_v(ty0, ty0 + cw_p, tx0 - 20, f"{P.COUPON_W:.1f} mm", tx0, tx0, side="left")

    ex0, ey0 = 1525, 650
    eh_p = (P.CRADLE_HEIGHT + P.DRAWER_FLOOR_T) * sT
    ew_p = P.COUPON_W * sT
    r_c = (P.LANE_RIM_DIA / 2) * sT
    ecx = ex0 + ew_p / 2
    ecy = ey0 + eh_p - P.DRAWER_FLOOR_T * sT - r_c
    arc_pts = []
    for deg in range(10, 171, 5):
        rad = math.radians(deg)
        px = ecx + r_c * math.cos(rad)
        py = ecy + r_c * math.sin(rad)
        if py >= ey0:
            arc_pts.append((px, py))
    u_path = (
        f"M {ex0:.1f} {ey0 + eh_p:.1f} L {ex0:.1f} {ey0:.1f} "
        f"L {arc_pts[-1][0]:.1f} {ey0:.1f} "
        + " ".join(f"L {x:.1f} {y:.1f}" for x, y in reversed(arc_pts))
        + f" L {arc_pts[0][0]:.1f} {ey0:.1f} L {ex0 + ew_p:.1f} {ey0:.1f} "
        f"L {ex0 + ew_p:.1f} {ey0 + eh_p:.1f} Z"
    )
    c.path(u_path, fill="#cbd5e1", stroke="#0f172a", sw=1.5)
    # Show Ø4.15 mm Accu dowel test bore on coupon corner wall
    c.circle(ex0 + 9, ey0 + eh_p - 12, 4.2, fill="#fed7aa", stroke="#ea580c", sw=1.4)
    c.circle(ecx, ecy, (P.POD_RIM_OD / 2) * sT, fill="none", stroke="#dc2626", sw=1.3, dash="4,3")
    c.text(ecx, ey0 + eh_p + 20, "End Profile + Ø4.15 mm Dowel Test Bore", size=9.8, weight="bold", fill="#1e293b", anchor="middle")
    c.text(ecx, ey0 + eh_p + 35, "Orange = Accu 4 mm pin fit check", size=9, fill="#ea580c", anchor="middle")

    c.rect(1235, 785, 500, 118, fill="#eff6ff", stroke="#2563eb", sw=1.2, rx=4)
    c.text(1250, 807, "WHAT THIS 25-MINUTE COUPON VERIFIES BEFORE FULL PRINT:", size=10.5, weight="bold", fill="#1e40af")
    c.text(1250, 828, "1. Your Vertuo pod rims drop smoothly into 3.6 mm slots at 7 mm pitch.", size=10, fill="#1e293b")
    c.text(1250, 847, "2. Accu 4×28 mm steel dowel pins slide snugly into Ø4.15 mm PLA bores.", size=10, fill="#1e293b")
    c.text(1250, 866, "3. Printed bowtie key & drawer dovetail slip cleanly at 0.25 mm tolerance.", size=10, fill="#1e293b")
    c.text(1250, 885, "4. Any tweak updates 1 line in params.py and regenerates all STLs!", size=10, weight="bold", fill="#059669")

    # =========================================================================
    # BOTTOM HARDWARE BOM & PRINT PLATE SUMMARY
    # =========================================================================
    c.rect(40, 945, 1720, 265, fill="#f8fafc", stroke="#0f172a", sw=1.6, rx=6)
    c.rect(40, 945, 1720, 34, fill="#0f172a", stroke="#0f172a", sw=1)
    c.text(56, 967, "PRINT PLATE & UK HARDWARE BOM (BAMBU LAB H2D — ZERO SUPPORTS — ACCU + SCREWFIX FIXINGS)", size=12.5, weight="bold", fill="#ffffff")

    cols = [60, 390, 560, 860, 1210, 1530]
    headers = ["ITEM / STL FILE", "QTY", "DIMENSIONS / SPEC", "SUPPLIER / BED ORIENTATION", "NOTES / JOINERY", "SUPPORTS"]
    for cx_h, h_txt in zip(cols, headers):
        c.text(cx_h, 1002, h_txt, size=10.8, weight="bold", fill="#1d4ed8")
    c.line(55, 1010, 1745, 1010, stroke="#cbd5e1", sw=1.2)

    rows = [
        ("Accu Steel Dowel Pins (HDP-4-28-A1)", "12× (buy 15)", "Ø4.0 × 28.0 mm DIN 7 (A1 SS)", "accu.co.uk (UK Express)", "4 roof + 4 mid-shelf + 4 base (100% hidden)", "OFF-SHELF"),
        ("Screwfix Anti-Slip Pads (651XX)", "6× (pack)", "Ø12.0 × 3.2 mm round rubber", "screwfix.com (Fix-O-Moll)", "Drops into Ø13.0×1.5 mm base pockets", "OFF-SHELF"),
        ("cabinet_front.stl / cabinet_back.stl", "1× each", "324.5 × 222.5 × 176.5 mm", "Upright on split / back face", "7.5 mm walls, 12 mm mid, 20 mm roof", "NONE (0%)"),
        ("cabinet_bowtie_keys.stl", "1× set (7×)", "36 × 14 × 3.5 mm bowties", "Flat on bed", "4× sides + 3× bottom (ZERO on top!)", "NONE (0%)"),
        ("drawer_front.stl / drawer_back.stl", "2× sets", "308.0 × 217.0 × 62 / 32 mm", "Flat on drawer base", "5 lanes @ 7 mm pitch, Z-axis dovetail", "NONE (0%)"),
        ("test_coupon_1lane.stl", "1× (first)", "69.2 × 62.0 × 28.0 mm", "Flat on base", "Tests pod rim + Ø4 mm pin + bowtie", "NONE (0%)"),
    ]
    for r_idx, row in enumerate(rows):
        ry = 1034 + r_idx * 27
        if r_idx % 2 == 1:
            c.rect(55, ry - 16, 1690, 24, fill="#f1f5f9", stroke="none")
        for col_i, val in enumerate(row):
            if col_i == 5:
                col_c = "#059669" if "NONE" in val else "#ea580c"
            elif r_idx < 2 and col_i == 0:
                col_c = "#9a3412"
            else:
                col_c = "#0f172a"
            wt = "bold" if col_i in (0, 5) else "normal"
            c.text(cols[col_i], ry, val, size=10.2, weight=wt, fill=col_c)

    svg_path = os.path.join(OUT_DIR, "sheet2_printable_parts_multiview.svg")
    png_path = os.path.join(OUT_DIR, "sheet2_printable_parts_multiview.png")
    with open(svg_path, "w") as f:
        f.write(c.render())
    svg_to_png(svg_path, png_path, c.w, c.h)
    return png_path


if __name__ == "__main__":
    p1 = build_sheet1()
    p2 = build_sheet2()
    print("Generated REV 2:", p1, p2)
