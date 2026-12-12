# Nespresso Vertuo Pop — 2-Tier, 5-Lane Under-Machine Pod Holder (`v1.0.2`)

A parametric, **100% support-free 3D-printable** under-machine coffee pod drawer cabinet designed specifically for the **Standard Nespresso Vertuo Pop** (`136 × 426 × 250 mm`) and printed in **PLA on a Bambu Lab H2D** (`325 × 320 × 325 mm` single-nozzle build volume).

> **Want to print right away?** Download the ready-to-slice `.STL` files (or the all-in-one zip) directly from [**GitHub Releases (`v1.0.2`)**](https://github.com/LetiziaTrapletti/nespresso-vertuo-pop-pod-holder/releases/tag/v1.0.2).

![Visual Concept Overview](docs/images/concept_overview.jpg)

---

## Key Features

* **Ultra-Dense Vertical Rim-Slot Comb (`7.0 mm` pitch):** All standard Vertuo pods share a `~58.5 mm` outer rim (`~2.4 mm` thick) and `~48 mm` dome diameter. Each lane uses a `Ø 59.0 mm` circular rim groove with `3.6 mm` wide slots spaced every `7.0 mm` over a `Ø 51.0 mm` dome-clearance saddle — letting you pack Espresso (`28 mm` = 4 slots), Double Espresso / Gran Lungo / Mug (`35 mm` = 5 slots), and XL pods shoulder-to-shoulder in any mix!
* **2 Full-Width Stacked Floors × 5 Lanes (`590` slots total):** Holds roughly **110–140 Vertuo pods** across both drawers (`59` slots per lane × `5` lanes × `2` drawers).
* **Sized for the Standard Vertuo Pop & Single-Nozzle H2D Fit:** Outer cabinet dimensions **`316.6 mm (W) × 445.0 mm (D) × 176.5 mm (H)`** — leaves **`8.4 mm` spare** inside the Bambu Lab H2D's `325 mm` single-nozzle X-zone (enough for a `3–4 mm` outer brim on 1 spool!) **and** also fits rotated `90°` along the `320 mm` Y-axis. Supports the full `426 mm` depth of the Vertuo Pop inside a `2.5 mm` raised spill lip, clearing standard UK kitchen wall cabinets (`~426.5 mm` combined height).
* **Heavy-Duty Anti-Sag Structure (Zero Top Bowties):**
  * `20.0 mm` internally cellular ribbed roof with a seamless `5.0 mm` solid top deck (**no visible top bowties**).
  * `12.0 mm` thick mid-shelf, `10.0 mm` thick baseplate, `4.0 mm` solid cabinet side walls (`9 mm` Bay-2 corner gussets), `7.5 mm` solid back wall.
  * Split front-to-back into two halves (`222.5 mm` each) aligned on **`12×` deeply encapsulated Accu `Ø 4 × 28 mm` stainless steel dowel pins** and locked with `7×` unified bowtie keys (`4×` through-slot side bowties + `3×` blind underside bowties).
* **Reinforced Bowtie-Locked Drawers & Sturdy Pull-Out Stops:** `3.0 × 34.0 mm` drawer side walls with **`6×` unified bowtie keys per drawer** (`4×` blind underside between each of the 5 rows + `2×` flush through-slot side walls), reinforced **`5.5 mm` thick rear wall** with chunky **`12.0 × 5.5 mm` vertical pull-out stop posts** (`45°` base shoulder gussets, inset to `X = ±135 mm` for `4.3 mm` clearance from Bay 2's `45°` corner gussets), and minimalist `100 × 15 mm` smooth dipped top-edge cutout handles.
* **100% Support-Free on Bambu Lab H2D:** Every `.STL` is pre-oriented flat on `Z = 0` (`0%` supports required) and fits strictly within the `325 × 320 × 325 mm` single-nozzle build volume.

---

## Actual 3D CAD Renders & Blueprints

| Assembled & Exploded `.STL` Solids | All 6 Print-Ready `.STL` Parts (H2D Bed Orientation) |
| :---: | :---: |
| ![Actual 3D CAD Assembly Renders](docs/images/cad_render_assembled.png) | ![All 6 Print-Ready STL Parts](docs/images/cad_render_all_parts.png) |

| Sheet 1 — Full Assembly & 5:1 Rim-Slot Detail | Sheet 2 — Printable Parts & Encapsulation Blueprint |
| :---: | :---: |
| ![Sheet 1 Blueprint](docs/images/blueprint_sheet1_assembly.png) | ![Sheet 2 Blueprint](docs/images/blueprint_sheet2_parts.png) |

---

## Print Order & Bambu Studio Settings (Bambu Lab H2D, PLA)

**Always print `01_test_coupon_1lane_v1.0.2.stl` FIRST (~25 min, ~73 g PLA)** to verify pod rim drop-in fit, Accu `Ø 4 mm` steel dowel fit, and unified bowtie slip clearance before printing the full cabinet!

| # | Release STL File | Qty | Bed Footprint (`X × Y × Z` mm) | Est. PLA (`15%` Gyroid) | Recommended Settings |
| :-: | :--- | :-: | :---: | :---: | :--- |
| **1** | `01_test_coupon_1lane_v1.0.2.stl` | `1×` *(first!)* | `69.0 × 82.0 × 28.0` | `~73 g` | `0.20 mm`, 4 walls, 25% gyroid, **0% supports** |
| **2** | `02_cabinet_front_v1.0.2.stl` | `1×` | `316.6 × 176.5 × 222.5` | `~1,240 g` | `0.20 mm`, **4 walls**, 15% gyroid, **3–4 mm outer brim** *(or inner/mouse-ear brim)*, **0% supports** |
| **3** | `03_cabinet_back_v1.0.2.stl` | `1×` | `316.6 × 176.5 × 222.5` | `~1,367 g` | `0.20 mm`, **4 walls**, 15% gyroid, **3–4 mm outer brim** *(or inner/mouse-ear brim)*, **0% supports** |
| **4** | `04_bowtie_keys_20x_v1.0.2.stl` | `1×` *(20 keys)* | `200.0 × 63.0 × 2.8` | `~20 g` | `0.20 mm`, 4 walls, **100% infill**, **0% supports** |
| **5** | `05_drawer_front_x2_v1.0.2.stl` | **`2×`** | `307.4 × 217.0 × 62.0` | `~647 g` ea | `0.20 mm`, **4 walls**, 15% gyroid, **0% supports** |
| **6** | `06_drawer_back_x2_v1.0.2.stl` | **`2×`** | `307.4 × 217.0 × 64.5` | `~635 g` ea | `0.20 mm`, **4 walls**, 15% gyroid, **0% supports** |

*Estimated total PLA for the full build (excluding test coupon): `~5.19 kg` (recommended: Bambu PLA Matte Charcoal/Black). On the H2D, shift the cabinet slightly toward the active nozzle's side (left or right `325 mm` zone) or rotate `90°` along the `320 mm` Y-axis!*

---

## UK Hardware Bill of Materials (BOM)

| Component | Qty Needed | Exact Spec | UK Supplier / SKU |
| :--- | :---: | :--- | :--- |
| **Stainless Steel Dowel Pins** | **12×** *(order 15)* | `Ø 4.0 × 28.0 mm`, DIN 7, A1 Stainless (`m6`) | **Accu** — [`HDP-4-28-A1`](https://www.accu.co.uk/dowel-pins/72661-HDP-4-28-A1) |
| **Self-Adhesive Anti-Slip Pads** | **6×** *(1 pack)* | `Ø 12.0 × 3.2 mm` clear round rubber | **Screwfix** — [`651XX`](https://www.screwfix.com/p/fix-o-moll-transparent-round-self-adhesive-anti-slip-pads-12mm-x-12mm-262-pack/651xx) |
| **Adhesive** | `1×` | Medium-viscosity CA superglue or 2-part epoxy | Screwfix / Toolstation |

---

## Assembly Instructions

1. **Dry-fit everything first** before applying glue.
2. **Cabinet:** Insert all `12×` Accu `4 × 28 mm` dowels halfway into `cabinet_back`, apply CA glue to the bores and flat split seam, slide `cabinet_front` straight on along the Y-axis until the top seam closes flush, then glue and press in the **`3×` bottom bowties** and **`4×` through-slot side bowties** (flush with the outer faces).
3. **Both Drawers (repeat `2×`):** Place `drawer_front` and `drawer_back` upside-down flat on a table, apply CA glue along the seam and the **`4×` underside inter-row bowtie pockets**, press in 4 unified bowties flush, then flip upright and glue/press in the **`2×` through-slot side-wall bowties** flush with both inner & outer drawer faces.
4. **Anti-slip feet:** Stick the `6×` Screwfix `12 mm` rubber pads into the underside circular pockets (`Ø 13.0 × 1.5 mm`).
5. **Insert drawers:** Tilt each drawer front slightly upward (~5°) to clear the front ceiling stop nubs as you slide it onto the `45°` bottom V-guide rails (`X = ±103.5 mm`). Place the **Vertuo Pop** on top (slightly toward one side wall for minimal PLA creep).

---

## Regenerating CAD Models Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Edit any millimeter parameter in src/params.py (e.g. SLOT_WIDTH, DOWEL_HOLE_DIA)
# 2. Generate all watertight .STL and .STEP files into dist/
python src/build_cad.py

# 3. Run watertightness + H2D bed-fit audit & render 3D inspection sheets
python tools/verify_and_render_cad.py
```

Open [`tools/viewer.html`](tools/viewer.html) in any browser for an interactive 60 FPS WebGL 3D explorer (no build step or internet required).

---

## Repository Layout

* [`src/params.py`](src/params.py) — Single source of truth for all millimeter dimensions & tolerances.
* [`src/build_cad.py`](src/build_cad.py) — Parametric `build123d` / OpenCASCADE solid generator.
* [`tools/`](tools/) — Blueprint generator, automated mesh audit & WebGL renderer, and interactive 3D viewer.
* [`docs/DESIGN_LOG.md`](docs/DESIGN_LOG.md) — Complete engineering decision & iteration log (`REV 1 → REV 3`).
* [`AGENTS.md`](AGENTS.md) — Instructions for AI agents contributing future revisions or releases.
