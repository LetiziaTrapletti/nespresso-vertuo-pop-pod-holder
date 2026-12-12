# AGENTS.md — Guide for AI Agents Working on This Project

This repository contains the parametric Python CAD source (`build123d` / OpenCASCADE), verification tools, and engineering docs for a **3D-printable 2-tier, 5-lane Nespresso Vertuo Pop under-machine pod drawer cabinet**.

Follow these engineering invariants and workflows whenever modifying parameters, fixing tolerances, or cutting a new release.

---

## 1. Architecture & Single Source of Truth

* **`src/params.py` is the ONLY place where dimensions, clearances, and hardware specs live.** Never hardcode millimeter offsets in `src/build_cad.py` or `tools/`.
* **`src/build_cad.py`** reads `src/params.py` and exports:
  * Print-ready, support-free oriented `.STL` files → `dist/stl_print_ready/`
  * Exact B-Rep `.STEP` files → `dist/step/`
  * Assembled-coordinate `.STL` files → `dist/assembly_meshes/`
* **`tools/verify_and_render_cad.py`** audits every exported `.STL` with `trimesh` (watertightness, `Z_MIN == 0.00`, Bambu Lab H2D bed fit, PLA mass estimate) and renders `docs/images/cad_render_assembled.png` and `docs/images/cad_render_all_parts.png` directly from the exported STL triangles.
* **`tools/generate_blueprints.py`** generates 1:1 millimeter parametric 2D orthographic blueprints from `src/params.py` into `docs/images/`.
* **`tools/viewer.html`** is a self-contained offline WebGL 3D explorer (sync its `const P = {...}` constants if you change major dimensions).

---

## 2. Hard Physical & Manufacturing Invariants (DO NOT BREAK)

1. **Printer Build Volume (Bambu Lab H2D single-nozzle):**
   * Max part bounding box MUST stay strictly within **`325.0 × 320.0 × 325.0 mm`** (with **≥ 8 mm X-margin** so a `3–4 mm` outer brim fits inside a single H2D nozzle zone without needing dual-nozzle filament matching!).
   * Outer cabinet width (`CABINET_OUTER_W`, currently **`316.6 mm`**) fits in **one single piece** across the X-axis (8.4 mm spare on H2D's 325 mm single-nozzle X, AND fits rotated 90° along the 320 mm Y-axis!).
   * Depth (`CABINET_OUTER_D = 445.0 mm`) is split front-to-back into `222.5 mm` halves (`cabinet_front`, `cabinet_back`) and `217.0 mm` drawer halves (`drawer_front`, `drawer_back`).
2. **100% Support-Free Printing (`0%` supports):**
   * `cabinet_front` MUST be exported rotated `-90°` around `X` so its flat split seam face (`Y = 222.5 mm`) lies flat at `Z = 0`.
   * `cabinet_back` MUST be exported rotated `-90°` around `X` so its solid `7.5 mm` back wall (`Y = 445.0 mm`) lies flat at `Z = 0`.
   * `drawer_front`, `drawer_back`, `bowtie_keys_20x`, and `test_coupon_1lane` print flat on their bottom base (`Z = 0`).
   * Roof lightening tunnels MUST run longitudinally along `Y` (never transverse floating ribs across `X`), so they grow vertically with zero overhangs during upright printing.
3. **Flush Top Deck & Through-Slot Side Bowties:**
   * **NEVER place bowtie dovetail pockets on the top deck.** Bowties belong strictly on the cabinet's left/right `4.0 mm` side walls (`4×` through-slots), cabinet underside (`3×` blind pockets), and drawer undersides (`4×` blind inter-row pockets) + `3.0 mm` drawer side walls (`2×` flush through-slots).
4. **Full Encapsulation of Accu `4 × 28 mm` Steel Dowels (`HDP-4-28-A1`):**
   * Every `Ø 4.15 mm` dowel bore MUST maintain **`≥ 2.5 mm` of solid PLA wall around it in all directions** (`20 mm` roof, `12 mm` mid-shelf, `10 mm` baseplate). Never place dowels in thin walls or intersect them with bottom bowties or anti-slip pad pockets.
5. **Zero Collision Between Drawer Underside Bowties & Bottom V-Guide Grooves:**
   * Inter-row bowties sit at `X = ±30.3, ±90.9 mm` (half-width `6.0 mm` → outer edge `±96.9 mm`).
   * `45°` V-guide rails/grooves sit at `X = ±103.5 mm` (half-width `4.4 mm` → inner edge `±99.1 mm`), leaving `≥ 2.2 mm` solid PLA separation. If you change `LANE_RIM_DIA`, `BOWTIE_END_W`, or `V_RAIL_BASE_W`, re-verify this clearance mathematically and visually!

---

## 3. Known `build123d` Pitfalls

* **Pre-built sketches ignore outer `with Locations(...)` in `extrude()`:** Always translate the sketch object explicitly (`extrude(sketch.translate((0, r0, 0)), amount=...)`) rather than wrapping `extrude(sketch)` inside `with Locations(...)`.
* **Always inspect triangle counts AND visual STL renders after every edit:** If `drawer_front` drops below ~40,000 triangles, the 59 curved rim-slot ribs did not translate along `Y`!
* **Verify `Plane.XZ` extrusion sign:** `Plane.XZ` has normal `-Y`, so `amount=-L` extrudes in `+Y`.

---

## 4. Verification & Release Workflow

Keep Git history lean — **NEVER commit `dist/` or `.step` files** (they are gitignored). Versioned print-ready `.STL` bundles (~5–6 MB total, well under GitHub's 50 MB warning) live cleanly under `releases/vX.Y.Z/` so every GitHub Release tag links directly to its exact frozen `.STL` files and zip!

```bash
# 1. Regenerate all STLs & STEPs
python src/build_cad.py

# 2. Audit watertightness, Z_MIN == 0, H2D bed fit, and update renders
python tools/verify_and_render_cad.py

# 3. Visually inspect docs/images/cad_render_assembled.png & cad_render_all_parts.png!

# 4. Copy numbered release STLs + zip into releases/vX.Y.Z/, commit, tag, push & create GitHub Release:
git add src/ tools/ docs/ releases/vX.Y.Z/ README.md CHANGELOG.md AGENTS.md
git commit -m "release: vX.Y.Z — <summary of tolerance or geometry update>"
git tag -a vX.Y.Z -m "Release vX.Y.Z"
git push origin main --tags
gh release create vX.Y.Z --title "Coffee Machine Vertuo Pod Holder vX.Y.Z" --notes-file release_notes.md
```
