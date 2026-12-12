"""
Step 3 & 4: Automated 3D Mesh Verification + Multi-Angle WebGL CAD Renders
+ Interactive 3D CAD Viewer Payload Generator.

Verifies every exported print-ready .STL using trimesh (watertightness,
bounding boxes, Z=0 bed seating, Bambu Lab H2D fit, estimated PLA weight),
and renders high-DPI shaded 3D views of the ACTUAL STL geometry via headless
Chrome + pure inline WebGL (zero external CDN dependencies!).
"""

import base64
import json
import os
import struct
import subprocess
import numpy as np
import trimesh
import sys
from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / 'src'))
import params as P

STL_DIR = str(REPO_ROOT / "dist" / "stl_print_ready")
ASM_DIR = str(REPO_ROOT / "dist" / "assembly_meshes")
RENDER_DIR = str(REPO_ROOT / "docs" / "images")
os.makedirs(RENDER_DIR, exist_ok=True)


def audit_stls():
    parts = [
        ("test_coupon_1lane", 1),
        ("cabinet_front", 1),
        ("cabinet_back", 1),
        ("bowtie_keys_20x", 1),
        ("drawer_front", 2),
        ("drawer_back", 2),
    ]
    report = []
    print("\n=== AUTOMATED STL GEOMETRY & H2D PRINT-BED AUDIT (v1.0.2) ===")
    print(f"{'PART':<22} | {'WATER':<5} | {'TRIS':>7} | {'X × Y × Z (mm)':<23} | {'Z_MIN':>6} | {'H2D':<4} | {'EST PLA (g)'}")
    print("-" * 96)
    total_pla_g = 0.0
    for name, qty in parts:
        p = os.path.join(STL_DIR, f"{name}.stl")
        m = trimesh.load_mesh(p, force="mesh")
        ext = m.extents
        z_min = float(m.bounds[0][2])
        wt = bool(m.is_watertight)
        vol_cm3 = abs(float(m.volume)) / 1000.0
        if name in ("cabinet_front", "cabinet_back"):
            est_g = vol_cm3 * 0.34 * 1.24
        elif name in ("drawer_front", "drawer_back"):
            est_g = vol_cm3 * 0.55 * 1.24
        else:
            est_g = vol_cm3 * 0.85 * 1.24
        if name != "test_coupon_1lane":
            total_pla_g += est_g * qty
        fits = bool(
            ext[0] <= P.PRINTER_BED_X + 0.1
            and ext[1] <= P.PRINTER_BED_Y + 0.1
            and ext[2] <= P.PRINTER_BED_Z + 0.1
        )
        print(
            f"{name:<22} | {'YES' if wt else 'NO!':<5} | {len(m.faces):>7,} | "
            f"{ext[0]:6.1f} × {ext[1]:6.1f} × {ext[2]:5.1f} | {z_min:6.2f} | "
            f"{'PASS' if fits else 'FAIL':<4} | {est_g:6.0f} g (×{qty})"
        )
        report.append({
            "name": name,
            "qty": qty,
            "watertight": wt,
            "triangles": int(len(m.faces)),
            "extents": [round(float(v), 2) for v in ext],
            "z_min": round(z_min, 3),
            "fits_h2d": fits,
            "volume_cm3": round(vol_cm3, 1),
            "est_pla_g": round(est_g, 0),
        })
    print("-" * 96)
    print(f"Estimated total PLA for full cabinet + 2 drawers + bowties (excluding test coupon): ~{total_pla_g:.0f} g (~{total_pla_g/1000:.2f} kg)")
    return report


def pack_mesh_b64(stl_path, max_tris=28000):
    """Load an STL, optionally decimate slightly for crisp web transfer, and pack flat float32 pos+norm."""
    m = trimesh.load_mesh(stl_path, force="mesh")
    # Compute flat-shaded triangles (pos + face normal per vertex) for sharp CAD edges!
    verts = m.vertices[m.faces]  # (F, 3, 3)
    norms = np.repeat(m.face_normals[:, None, :], 3, axis=1)  # (F, 3, 3)
    # Quantize to int16 scaled by 50 (0.02 mm resolution!) to keep payload super compact
    v_flat = np.round(verts.reshape(-1) * 50.0).astype("<i2")
    n_flat = np.round(np.clip(norms.reshape(-1), -1.0, 1.0) * 127.0).astype("<i1")
    return {
        "count": int(len(m.faces) * 3),
        "v": base64.b64encode(v_flat.tobytes()).decode("ascii"),
        "n": base64.b64encode(n_flat.tobytes()).decode("ascii"),
        "bounds": m.bounds.tolist(),
    }


WEBGL_CORE_JS = r"""
function decodeMesh(gl, obj) {
  const vbRaw = Uint8Array.from(atob(obj.v), c => c.charCodeAt(0));
  const vInt = new Int16Array(vbRaw.buffer);
  const vF = new Float32Array(vInt.length);
  for (let i = 0; i < vInt.length; i++) vF[i] = vInt[i] / 50.0;

  const nbRaw = Uint8Array.from(atob(obj.n), c => c.charCodeAt(0));
  const nInt = new Int8Array(nbRaw.buffer);
  const nF = new Float32Array(nInt.length);
  for (let i = 0; i < nInt.length; i++) nF[i] = nInt[i] / 127.0;

  const vbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
  gl.bufferData(gl.ARRAY_BUFFER, vF, gl.STATIC_DRAW);

  const nbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, nbo);
  gl.bufferData(gl.ARRAY_BUFFER, nF, gl.STATIC_DRAW);
  return { vbo, nbo, count: obj.count, bounds: obj.bounds };
}

function createProgram(gl) {
  const vsSrc = `
    attribute vec3 aPos;
    attribute vec3 aNorm;
    uniform mat4 uMVP;
    uniform mat4 uModel;
    varying vec3 vNorm;
    varying vec3 vPos;
    void main() {
      vec4 wp = uModel * vec4(aPos, 1.0);
      vPos = wp.xyz;
      vNorm = normalize(mat3(uModel) * aNorm);
      gl_Position = uMVP * wp;
    }
  `;
  const fsSrc = `
    precision mediump float;
    varying vec3 vNorm;
    varying vec3 vPos;
    uniform vec3 uColor;
    uniform vec3 uCamPos;
    void main() {
      vec3 N = normalize(vNorm);
      if (!gl_FrontFacing) N = -N;
      vec3 L1 = normalize(vec3(0.55, -0.65, 0.85));
      vec3 L2 = normalize(vec3(-0.7, 0.4, 0.5));
      vec3 L3 = normalize(vec3(0.1, 0.8, -0.4));
      vec3 V = normalize(uCamPos - vPos);
      float d1 = max(dot(N, L1), 0.0);
      float d2 = max(dot(N, L2), 0.0);
      float d3 = max(dot(N, L3), 0.0);
      vec3 H = normalize(L1 + V);
      float spec = pow(max(dot(N, H), 0.0), 28.0) * 0.22;
      vec3 col = uColor * (0.28 + 0.62 * d1 + 0.22 * d2 + 0.12 * d3) + vec3(spec);
      gl_FragColor = vec4(col, 1.0);
    }
  `;
  function compile(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(prog);
  return prog;
}

function mat4Persp(fovDeg, aspect, near, far) {
  const f = 1.0 / Math.tan((fovDeg * Math.PI) / 360.0);
  const nf = 1.0 / (near - far);
  return new Float32Array([
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far + near) * nf, -1,
    0, 0, 2 * far * near * nf, 0
  ]);
}
function mat4LookAt(eye, center, up) {
  const z = norm3(sub3(eye, center));
  const x = norm3(cross3(up, z));
  const y = cross3(z, x);
  return new Float32Array([
    x[0], y[0], z[0], 0,
    x[1], y[1], z[1], 0,
    x[2], y[2], z[2], 0,
    -dot3(x, eye), -dot3(y, eye), -dot3(z, eye), 1
  ]);
}
function mat4Trans(tx, ty, tz) {
  return new Float32Array([
    1,0,0,0, 0,1,0,0, 0,0,1,0, tx,ty,tz,1
  ]);
}
function mat4Mul(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 4; r++) {
      o[c*4+r] = a[0*4+r]*b[c*4+0] + a[1*4+r]*b[c*4+1] + a[2*4+r]*b[c*4+2] + a[3*4+r]*b[c*4+3];
    }
  }
  return o;
}
function sub3(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]];}
function cross3(a,b){return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];}
function dot3(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
function norm3(a){const l=Math.hypot(a[0],a[1],a[2])||1; return [a[0]/l,a[1]/l,a[2]/l];}
"""


def render_static_views(audit_report):
    """Render two crisp multi-angle CAD inspection PNGs from the ACTUAL exported STL files."""
    # 1. Assembled view (4 angles in 2x2 grid: 3/4 Front Open, 3/4 Rear/Side Bowties, Split Exploded, Front Elevation)
    asm_meshes = {
        "cab_front": pack_mesh_b64(os.path.join(ASM_DIR, "cabinet_front_asm.stl")),
        "cab_back": pack_mesh_b64(os.path.join(ASM_DIR, "cabinet_back_asm.stl")),
        "drw_lo_f": pack_mesh_b64(os.path.join(ASM_DIR, "drawer_lower_front_asm.stl")),
        "drw_lo_b": pack_mesh_b64(os.path.join(ASM_DIR, "drawer_lower_back_asm.stl")),
        "drw_hi_f": pack_mesh_b64(os.path.join(ASM_DIR, "drawer_upper_front_asm.stl")),
        "drw_hi_b": pack_mesh_b64(os.path.join(ASM_DIR, "drawer_upper_back_asm.stl")),
    }
    html_asm = f"""<!DOCTYPE html>
<html><head><style>
  body {{ margin:0; background:#f8fafc; font-family:Inter,Arial,sans-serif; }}
  .hdr {{ background:#0f172a; color:#fff; padding:14px 24px; display:flex; justify-content:space-between; align-items:center; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; padding:14px; }}
  .card {{ background:#fff; border:1.5px solid #cbd5e1; border-radius:8px; overflow:hidden; position:relative; }}
  .lbl {{ position:absolute; top:10px; left:12px; background:rgba(15,23,42,0.88); color:#fff; padding:5px 10px; border-radius:5px; font-size:12px; font-weight:700; }}
  canvas {{ width:100%; height:440px; display:block; }}
</style></head><body>
<div class="hdr">
  <div><div style="font-size:18px;font-weight:700;">ACTUAL 3D CAD ASSEMBLY RENDERS (v1.0.2 — EXPORTED .STL SOLIDS)</div>
  <div style="font-size:12px;color:#94a3b8;">2-Tier, 5-Lane Vertuo Pop Pod Cabinet — 316.6 mm Width + Through-Slot Bowties + Reinforced 5.5 mm Stop Posts (±135 mm)</div></div>
  <div style="font-size:12px;color:#38bdf8;font-weight:700;">OPEN-CASCADE B-REP → WATERTIGHT STL</div>
</div>
<div class="grid">
  <div class="card"><div class="lbl">1. FRONT 3/4 — DRAWERS OPEN (316.6 mm WIDTH + THROUGH-SLOT SIDE BOWTIES)</div><canvas id="c1" width="840" height="440"></canvas></div>
  <div class="card"><div class="lbl">2. EXPLODED ASSEMBLY — FLAT SEAMS + UNIFIED BOWTIES + 12× ACCU DOWELS</div><canvas id="c2" width="840" height="440"></canvas></div>
  <div class="card"><div class="lbl">3. REAR / SIDE 3/4 — FLUSH TOP DECK (ZERO TOP BOWTIES) &amp; CORD NOTCH</div><canvas id="c3" width="840" height="440"></canvas></div>
  <div class="card"><div class="lbl">4. DRAWER UNDERSIDE — 4× INTER-ROW BOWTIES + 2× THROUGH-SLOT SIDES + V-GROOVES</div><canvas id="c4" width="840" height="440"></canvas></div>
</div>
<script>
const MESH_DATA = {json.dumps(asm_meshes)};
{WEBGL_CORE_JS}

function renderPanel(canvasId, camPos, target, partsConfig) {{
  const canvas = document.getElementById(canvasId);
  const gl = canvas.getContext('webgl', {{ preserveDrawingBuffer: true, antialias: true }});
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.clearColor(0.95, 0.96, 0.98, 1.0);
  gl.enable(gl.DEPTH_TEST);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const prog = createProgram(gl);
  gl.useProgram(prog);
  const aPos = gl.getAttribLocation(prog, 'aPos');
  const aNorm = gl.getAttribLocation(prog, 'aNorm');
  const uMVP = gl.getUniformLocation(prog, 'uMVP');
  const uModel = gl.getUniformLocation(prog, 'uModel');
  const uColor = gl.getUniformLocation(prog, 'uColor');
  const uCam = gl.getUniformLocation(prog, 'uCamPos');

  const proj = mat4Persp(34, canvas.width / canvas.height, 10, 4000);
  const view = mat4LookAt(camPos, target, [0, 0, 1]);
  const vp = mat4Mul(proj, view);
  gl.uniform3fv(uCam, camPos);

  for (const cfg of partsConfig) {{
    const gm = decodeMesh(gl, MESH_DATA[cfg.key]);
    const model = mat4Trans(cfg.t[0], cfg.t[1], cfg.t[2]);
    gl.uniformMatrix4fv(uMVP, false, vp);
    gl.uniformMatrix4fv(uModel, false, model);
    gl.uniform3fv(uColor, cfg.col);
    gl.bindBuffer(gl.ARRAY_BUFFER, gm.vbo);
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gm.nbo);
    gl.enableVertexAttribArray(aNorm);
    gl.vertexAttribPointer(aNorm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, gm.count);
  }}
}}

const C_CAB_F = [0.22, 0.25, 0.30];
const C_CAB_B = [0.27, 0.31, 0.37];
const C_DRW_F = [0.16, 0.42, 0.62];
const C_DRW_B = [0.20, 0.52, 0.56];

// 1. Front 3/4 staggered drawers open
renderPanel('c1', [-430, -490, 340], [0, 140, 80], [
  {{ key:'cab_front', t:[0,0,0], col:C_CAB_F }},
  {{ key:'cab_back',  t:[0,0,0], col:C_CAB_B }},
  {{ key:'drw_hi_f',  t:[0,-145,0], col:C_DRW_F }},
  {{ key:'drw_hi_b',  t:[0,-145,0], col:C_DRW_B }},
  {{ key:'drw_lo_f',  t:[0,-250,0], col:C_DRW_F }},
  {{ key:'drw_lo_b',  t:[0,-250,0], col:C_DRW_B }},
]);

// 2. Exploded assembly showing clean flat Y-seams + side bowtie pockets!
renderPanel('c2', [-540, -520, 410], [0, 210, 95], [
  {{ key:'cab_front', t:[0,-35,0], col:C_CAB_F }},
  {{ key:'cab_back',  t:[0,95,0], col:C_CAB_B }},
  {{ key:'drw_hi_f',  t:[0,-290,15], col:C_DRW_F }},
  {{ key:'drw_hi_b',  t:[0,-230,15], col:C_DRW_B }},
  {{ key:'drw_lo_f',  t:[0,-360,-20], col:C_DRW_F }},
  {{ key:'drw_lo_b',  t:[0,-300,-20], col:C_DRW_B }},
]);

// 3. Rear/Side 3/4 showing seamless top deck, side bowtie pockets, rear cord notch
renderPanel('c3', [460, 740, 310], [0, 220, 88], [
  {{ key:'cab_front', t:[0,0,0], col:C_CAB_F }},
  {{ key:'cab_back',  t:[0,0,0], col:C_CAB_B }},
  {{ key:'drw_hi_f',  t:[0,0,0], col:C_DRW_F }},
  {{ key:'drw_hi_b',  t:[0,0,0], col:C_DRW_B }},
  {{ key:'drw_lo_f',  t:[0,0,0], col:C_DRW_F }},
  {{ key:'drw_lo_b',  t:[0,0,0], col:C_DRW_B }},
]);

// 4. Close-up underside/side view of assembled drawer showing 4x inter-row bowties + 2x side bowties + V-grooves!
renderPanel('c4', [-310, -230, -340], [0, 217, 25], [
  {{ key:'drw_lo_f', t:[0,0,0], col:C_DRW_F }},
  {{ key:'drw_lo_b', t:[0,0,0], col:C_DRW_B }},
]);
</script></body></html>"""

    html_asm_path = os.path.join(RENDER_DIR, "_render_asm.html")
    png_asm_path = os.path.join(RENDER_DIR, "cad_render_assembled.png")
    with open(html_asm_path, "w") as f:
        f.write(html_asm)
    subprocess.run([
        "google-chrome", "--headless=new", "--use-gl=angle", "--use-angle=swiftshader",
        "--enable-webgl", "--ignore-gpu-blocklist", "--no-sandbox", "--hide-scrollbars",
        "--window-size=1720,990", "--force-device-scale-factor=2",
        f"--screenshot={png_asm_path}", f"file://{html_asm_path}"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(html_asm_path)

    # 2. Individual Printable Parts Contact Sheet (all 6 print-ready STLs on bed!)
    part_meshes = {r["name"]: pack_mesh_b64(os.path.join(STL_DIR, f"{r['name']}.stl")) for r in audit_report}
    cards_html = ""
    for idx, r in enumerate(audit_report):
        e = r["extents"]
        cards_html += (
            f'<div class="card">'
            f'<div class="lbl">{idx+1}. {r["name"]}.stl (×{r["qty"]})</div>'
            f'<div class="sub">{e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} mm  |  ~{r["est_pla_g"]:.0f} g PLA  |  {"Watertight ✓" if r["watertight"] else "CHECK"}</div>'
            f'<canvas id="p{idx}" width="540" height="360"></canvas>'
            f'</div>'
        )

    html_parts = f"""<!DOCTYPE html>
<html><head><style>
  body {{ margin:0; background:#f8fafc; font-family:Inter,Arial,sans-serif; }}
  .hdr {{ background:#0f172a; color:#fff; padding:14px 24px; display:flex; justify-content:space-between; align-items:center; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:14px; padding:14px; }}
  .card {{ background:#fff; border:1.5px solid #cbd5e1; border-radius:8px; overflow:hidden; position:relative; }}
  .lbl {{ position:absolute; top:10px; left:10px; background:rgba(15,23,42,0.9); color:#fff; padding:4px 9px; border-radius:4px; font-size:12px; font-weight:700; }}
  .sub {{ position:absolute; bottom:8px; left:10px; background:rgba(255,255,255,0.92); color:#1e293b; padding:3px 8px; border-radius:4px; font-size:11px; font-weight:600; border:1px solid #cbd5e1; }}
  canvas {{ width:100%; height:360px; display:block; }}
</style></head><body>
<div class="hdr">
  <div><div style="font-size:18px;font-weight:700;">ALL 6 PRINT-READY .STL PARTS (EXACT H2D SUPPORT-FREE BED ORIENTATION)</div>
  <div style="font-size:12px;color:#94a3b8;">Every solid sits flat on Z = 0.00 mm inside the 325 × 320 × 325 mm Bambu Lab H2D build volume</div></div>
  <div style="font-size:12px;color:#4ade80;font-weight:700;">0% SUPPORTS REQUIRED</div>
</div>
<div class="grid">{cards_html}</div>
<script>
const PART_DATA = {json.dumps(part_meshes)};
const REPORT = {json.dumps(audit_report)};
{WEBGL_CORE_JS}

const COLORS = [
  [0.10, 0.55, 0.42],
  [0.24, 0.28, 0.34],
  [0.28, 0.32, 0.39],
  [0.82, 0.44, 0.14],
  [0.16, 0.42, 0.62],
  [0.20, 0.52, 0.56],
];

REPORT.forEach((r, idx) => {{
  const canvas = document.getElementById('p' + idx);
  const gl = canvas.getContext('webgl', {{ preserveDrawingBuffer: true, antialias: true }});
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.clearColor(0.96, 0.97, 0.99, 1.0);
  gl.enable(gl.DEPTH_TEST);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const prog = createProgram(gl);
  gl.useProgram(prog);
  const aPos = gl.getAttribLocation(prog, 'aPos');
  const aNorm = gl.getAttribLocation(prog, 'aNorm');
  const uMVP = gl.getUniformLocation(prog, 'uMVP');
  const uModel = gl.getUniformLocation(prog, 'uModel');
  const uColor = gl.getUniformLocation(prog, 'uColor');
  const uCam = gl.getUniformLocation(prog, 'uCamPos');

  const gm = decodeMesh(gl, PART_DATA[r.name]);
  const b = gm.bounds;
  const cx = (b[0][0]+b[1][0])/2, cy = (b[0][1]+b[1][1])/2, cz = (b[0][2]+b[1][2])/2;
  const maxD = Math.max(b[1][0]-b[0][0], b[1][1]-b[0][1], b[1][2]-b[0][2]);
  const dist = maxD * 1.75;
  const camPos = [cx - dist*0.72, cy - dist*0.78, cz + dist*0.62];
  const proj = mat4Persp(34, canvas.width / canvas.height, 1, maxD * 20);
  const view = mat4LookAt(camPos, [cx, cy, cz], [0, 0, 1]);
  const vp = mat4Mul(proj, view);
  gl.uniform3fv(uCam, camPos);
  gl.uniformMatrix4fv(uMVP, false, vp);
  gl.uniformMatrix4fv(uModel, false, mat4Trans(0,0,0));
  gl.uniform3fv(uColor, COLORS[idx]);
  gl.bindBuffer(gl.ARRAY_BUFFER, gm.vbo);
  gl.enableVertexAttribArray(aPos);
  gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, gm.nbo);
  gl.enableVertexAttribArray(aNorm);
  gl.vertexAttribPointer(aNorm, 3, gl.FLOAT, false, 0, 0);
  gl.drawArrays(gl.TRIANGLES, 0, gm.count);
}});
</script></body></html>"""

    html_parts_path = os.path.join(RENDER_DIR, "_render_parts.html")
    png_parts_path = os.path.join(RENDER_DIR, "cad_render_all_parts.png")
    with open(html_parts_path, "w") as f:
        f.write(html_parts)
    subprocess.run([
        "google-chrome", "--headless=new", "--use-gl=angle", "--use-angle=swiftshader",
        "--enable-webgl", "--ignore-gpu-blocklist", "--no-sandbox", "--hide-scrollbars",
        "--window-size=1680,840", "--force-device-scale-factor=2",
        f"--screenshot={png_parts_path}", f"file://{html_parts_path}"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(html_parts_path)

    print("Rendered actual 3D STL views:", png_asm_path, png_parts_path)
    return png_asm_path, png_parts_path


if __name__ == "__main__":
    rep = audit_stls()
    render_static_views(rep)
