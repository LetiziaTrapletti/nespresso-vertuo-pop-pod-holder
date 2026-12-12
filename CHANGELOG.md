# Changelog

All notable revisions to the **Nespresso Vertuo Pop 2-Tier Pod Holder** are documented here.
Binary `.STL` and `.STEP` files for each version are attached as downloadable assets on the corresponding [GitHub Release](https://github.com/LetiziaTrapletti/nespresso-vertuo-pop-pod-holder/releases).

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
