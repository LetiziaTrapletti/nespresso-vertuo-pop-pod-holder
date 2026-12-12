# Changelog

All notable revisions to the **Nespresso Vertuo Pop 2-Tier Pod Holder** are documented here.
Binary `.STL` and `.STEP` files for each version are attached as downloadable assets on the corresponding [GitHub Release](https://github.com/LetiziaTrapletti/nespresso-vertuo-pop-pod-holder/releases).

## [v1.0.2] — 2026-12-12 (Reinforced Pull-Out Stop Posts & Bay-2 Gusset Clearance)

Resolved a conflict between the Bay 2 internal `45°` roof-corner gussets (`X = ±145.3..154.3 mm`) and the rear drawer pull-out stop posts, and significantly thickened the drawer back wall so the vertical stop posts cannot snap.

### Changed
* **Shifted pull-out stop posts & ceiling nubs inward to `X = ±135.0 mm`** (`~13 mm` inward from the original outer corner position), giving **`4.3 mm` clear horizontal separation** from the Bay 2 `45°` top-corner gussets while still clearing all Vertuo pod rims in Lanes 1 & 5 by `≥ 1.8 mm` vertically.
* **Thickened drawer back wall (`4.0 mm → 5.5 mm`):** Both vertical rear stop posts are now chunky **`12.0 × 5.5 mm × 64.5 mm`** posts with **`45°` base shoulder gussets** (`20 mm` wide at the base tapering to `12 mm`), printing 100% support-free while eliminating any brittle stress riser.
* **Kept all `59` rim slots per lane** (`295`/drawer, `590` total) and the exact `316.6 mm` H2D single-nozzle cabinet width.

---

## [v1.0.1] — 2026-12-12 (Bambu Lab H2D Single-Nozzle Bed-Fit Fix)

Slimmed the cabinet by **`-8.1 mm`** (`324.7 mm → 316.6 mm`) so both cabinet halves fit comfortably inside the **Bambu Lab H2D's `325 × 320 mm` single-nozzle print zone** with room for an outer brim (`3–4 mm`) on a single spool — **or** rotated `90°` along the `320 mm` Y-axis!

### Changed
* **Cabinet outer width:** `324.7 mm → 316.6 mm` (`8.4 mm` spare inside H2D single-nozzle X!).
* **Drawer outer width:** `311.4 mm → 307.4 mm` (all 5 pod lanes retain full `59.0 mm` diameter clearance!).
* **Through-slot side bowties:** Converted the `4×` cabinet side bowties (`4.0 mm` wall) and `2×`/drawer side bowties (`3.0 mm` wall) to clean **through-slots** — the unified `2.85 mm` bowtie keys now drop straight through and sit flush on both faces!
* **Pull-out stop & dowel refinement:** Shifted outer Accu `4 × 28 mm` steel dowels inward to `X = ±140.0, ±47.0 mm` (maintaining deep encapsulation), and shifted front ceiling stop nubs & rear stop lugs (`64.5 mm` tall) to `X = ±138.0 mm` for crisp stop engagement clear of Bay 2's `9 mm` corner gussets.

---

## [v1.0.0] — 2026-12-12 (REV 3 Production Release)

Initial production-ready parametric CAD release for **Bambu Lab H2D** (`325 × 320 × 325 mm`, PLA, **0% supports**).

### Added
* Parametric `build123d` / OpenCASCADE solid generator (`src/build_cad.py`) driven by a single dimension file (`src/params.py`).
* **6 watertight print-ready `.STL` + `.STEP` parts** (`01_test_coupon_1lane_v1.stl` through `06_drawer_back_x2_v1.stl`).
* **2-tier, 5-lane dense vertical rim-slot drawers:** `59` slots/lane (`295` slots/drawer, `590` total) at `7.0 mm` pitch (`3.6 mm` rim slot + `3.4 mm` curved PLA rib, `Ø 59.0 mm` rim groove, `Ø 51.0 mm` dome clearance).
* **Heavy-duty anti-sag cabinet (`324.7 × 445.0 × 176.5 mm`):** `20.0 mm` cellular box-beam roof (`5.0 mm` seamless flush top deck + `2.5 mm` drip lip), `12.0 mm` mid-shelf, `10.0 mm` baseplate, `6.0 mm` side walls, `7.5 mm` rear wall with power-cord notch, and `6×` underside pockets for Screwfix `12 × 3.2 mm` rubber pads (`651XX`).
* **Encapsulated steel dowel + unified bowtie joinery:**
  * `12×` Accu `Ø 4 × 28 mm` DIN 7 stainless steel dowel pins (`HDP-4-28-A1`) across the cabinet split seam (`≥ 2.9–5.4 mm` solid PLA encapsulation all around).
  * `19×` unified `36 × 12 × 2.85 mm` bowtie dovetail keys (`4` cabinet sides + `3` cabinet bottom + `6` per drawer: `4` underside inter-row + `2` thickened `5.0 mm` drawer side walls; **zero bowties on top deck**).
* Minimalist smooth `100 × 15 mm` dipped top-edge cutout drawer handles with `10 mm` finger clearance behind the faceplate.
* Support-free `45°` bottom V-guide rails (`X = ±103.5 mm`, cleanly clear of inter-row bowties) and rear corner pull-out stop lugs.
* 1:1 millimeter engineering blueprint generator (`tools/generate_blueprints.py`), automated mesh auditor & STL renderer (`tools/verify_and_render_cad.py`), and offline interactive 3D WebGL viewer (`tools/viewer.html`).
