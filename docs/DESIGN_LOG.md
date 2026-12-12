# Engineering & Design Decision Log

This log captures every requirement, trade-off, hardware selection, and design revision (`REV 1 → REV 3`) that led to **`v1.0.0`**.

---

## 1. Original User Requirements & Reference Goals

* **Target Machine:** Standard **Nespresso Vertuo Pop** (rear water tank variant): `136 mm (W) × 426 mm (D) × 250 mm (H)`, weight `~3.6 kg`. The cabinet must support the **entire depth** of the Vertuo Pop on top.
* **Pod Storage Mechanism (Core Innovation):**
  * Nespresso Vertuo pods come in 4+ different cup depths (Espresso `~25 mm`, Double Espresso / Gran Lungo `~29 mm`, Mug `~32 mm`, XL `~37 mm`), **all sharing the same `~58.5 mm` outer circular aluminum rim (`~2.4 mm` thick) and `~48 mm` dome base diameter**.
  * Instead of fixed pod pockets sized for one capsule length, each lane is a curved saddle (`Ø 51.0 mm` inner dome clearance) intersected by a **dense repeating comb of narrow vertical rim slots (`3.6 mm` wide, `Ø 59.0 mm` outer diameter) every `7.0 mm`**.
  * Each pod's thin circular rim drops vertically into any slot while its dome overhangs neighboring unused slots — letting mixed pod sizes pack shoulder-to-shoulder with zero wasted space (Espresso = 4 pitches = `28 mm`; Mug = 5 pitches = `35 mm`).
* **Layout:** **5 parallel front-to-back lanes × 2 stacked full-width drawers (2 floors)** = `10` lanes total (~110–140 pods capacity, solving the small capacity limitation of single-layer commercial holders).
* **Manufacturing:** Amateur-friendly **3D-printed PLA** on a **Bambu Lab H2D** (`325 × 320 × 325 mm` single-nozzle build volume), conservative off-the-shelf UK hardware (no tricky metal drawer slides).

---

## 2. Iterative Design Decisions (`grill-me` & Visual/CAD Reviews)

| Topic | Decision | Engineering Rationale |
| :--- | :--- | :--- |
| **CAD Toolchain** | **Python `build123d` (OpenCASCADE B-Rep)** over Blender / image-to-3D | Image generators hallucinate lane counts, rib locations, and impossible dual-axis dovetails; precision `3.6 mm` slots (`295/drawer`) and `0.25 mm` clearances require parametric B-Rep CAD where editing 1 parameter regenerates every STL cleanly. |
| **Print-Bed Split Strategy** | Full cabinet width (`324.7 mm`) in **1 piece**; split front-to-back into **2 halves** (`222.5 mm` each) | Eliminates any weak left-to-right seam across the load-bearing roof while fitting comfortably inside the H2D's `325 × 320 × 325 mm` volume. |
| **Support-Free Orientation** | Cabinet halves print **upright** on flat split seam (`cabinet_front`) and solid back wall (`cabinet_back`); drawers print **flat** on base | Eliminates massive internal support blocks inside both drawer bays, aligns continuous PLA layer lines around the load-bearing frame, and keeps all 12 steel dowel bores vertical for clean circularity. |
| **Drawer Handles** | **Minimalist `100 × 15 mm` smooth dipped top-edge cutout** (replacing protruding bars and recessed oval slots) | Matches the clean minimalist look from `concept_rim_slot_closeup.jpg`, prints 100% support-free, zero counter snagging, with `10 mm` finger clearance behind the front faceplate. |
| **Countertop Extras** | `2.5 mm` raised top perimeter drip lip, `6×` underside anti-slip pad pockets, rear `26 × 14 mm` power-cord notch, and 25-min test coupon | Catches coffee drips, adds perimeter roof stiffness, prevents cabinet sliding when opening loaded drawers, allows flush placement against kitchen backsplash, and validates all 3 tolerances before printing ~5.4 kg PLA. |

---

## 3. Revision History (`REV 1 → REV 3`)

### REV 1 — Initial Blueprint
* `320.0 × 445.0 × 165.5 mm`, `4.0 mm` cabinet walls, `8.0 mm` mid-shelf, `5.0 mm` base, `18.0 mm` roof, printed `Ø 6 mm` dowels, recessed oval finger-pull handles, top + side bowties.
* **Issues caught in review:**
  1. Recessed oval pull wasn't the desired minimalist dipped top-edge cutout.
  2. `Ø 6 mm` dowels weren't fully encapsulated in `4 mm` side walls / `5 mm` base.
  3. Thin walls risked long-term PLA creep/sag under the `3.6 kg` Vertuo Pop.
  4. Top bowties marred the flush top deck aesthetic.

### REV 2 — Heavy-Duty Cabinet, Accu Steel Dowels & Flush Top Deck
* Thickened cabinet walls (`7.5 mm`), mid-shelf (`12.0 mm`), baseplate (`10.0 mm`), and cellular box-beam roof (`20.0 mm` with `5.0 mm` solid seamless top skin).
* Switched to **`12×` Accu `Ø 4 × 28 mm` DIN 7 stainless steel dowel pins (`HDP-4-28-A1`)** (`4` roof, `4` mid-shelf, `4` base), all `100%` deeply encapsulated (`2.9–5.4 mm` solid PLA in every direction).
* Sized underside pad pockets (`Ø 13.0 × 1.5 mm`) for **Screwfix Fix-O-Moll `12 × 3.2 mm` rubber pads (`651XX`)**.
* Removed all top bowties — moved bowties strictly to cabinet sides (`4×`) and underside (`3×`).
* Caught & fixed a `build123d` sketch-extrusion bug during mesh triangle-count verification (`extrude(sketch.translate(...))` required instead of outer `with Locations(...)`).
* **Issue caught in CAD review:**
  * Drawers used 5 Z-axis floor dovetail blocks across the split seam with `2.4 mm` thin side walls — risked snapping along the `434 mm` length when fully loaded with pods.

### REV 3 (`v1.0.0` Production Release) — Reinforced Bowtie-Locked Drawers
* Removed drawer floor block tabs completely; replaced with a clean flat seam at `Y = 217.0 mm` locked by **`6×` interlocking bowtie keys per drawer**:
  * **`4×` underside inter-row bowties** directly between each pair of the 5 rows (`X = ±30.3, ±90.9 mm`, backed by `13.8 mm` solid inter-lane PLA above).
  * **`2×` flush side-wall bowties** (`3.0 mm` deep) recessed into **thickened `5.0 × 34.0 mm` drawer side walls** (`2.0 mm` solid PLA backing).
* Adjusted cabinet side walls to `6.0 mm` (`3.0 mm` solid backing behind side bowties) so total cabinet outer width stays at **`324.7 mm`** (still fits H2D `325 mm` bed in one piece!).
* Shifted bottom `45°` V-guide rails & drawer grooves cleanly to `X = ±103.5 mm` (`2.2 mm` clear of the inter-row bowties, zero collision).
* Unified all bowties across the entire build to **one single `36 × 12 × 2.85 mm` key** (`19` needed → exported as `20×` plate `bowtie_keys_20x.stl` + `1` test key on `test_coupon_1lane.stl`).
* Gained `+3` extra rim slots per lane (**`59` slots/lane = `295` slots/drawer, `590` slots total**).
* Verified **100% watertightness (`trimesh`)**, `Z_MIN == 0.00`, H2D fit, and visual `.STL` renders on all 6 parts.

### `v1.0.1` — Bambu Lab H2D Single-Nozzle Bed-Fit Slim-Down (`316.6 mm`)
* **Trigger (real slicer feedback on Bambu Lab H2D):** On the H2D dual-extruder (`350 × 320 mm` bed), each individual nozzle reaches `325 × 320 mm` (`25 mm` left-only + `300 mm` shared center + `25 mm` right-only). At `324.7 mm` wide (`0.3 mm` spare), adding an outer brim pushed `cabinet_front` and `cabinet_back` ~`2–3 mm` outside the single-nozzle print zone.
* **Fix (`-8.1 mm` narrower with ZERO loss in pod clearance):**
  * Converted all **`4×` cabinet side bowties** and **`2×`/drawer side bowties** from blind recessed pockets to clean **through-slots** (eliminating the unused `2–3 mm` blind backing wall on each side!).
  * Slimmed drawer side walls `5.0 mm → 3.0 mm` (`2.85 mm` bowtie sits completely flush on both inner and outer faces!), drawer-to-cabinet side clearance `0.65 → 0.60 mm`/side, and cabinet side walls `6.0 mm → 4.0 mm`.
  * **New total outer width = `316.6 mm`** (`8.4 mm` spare inside H2D's `325 mm` single-nozzle X — fits a **`3–4 mm` outer brim** on 1 spool, **AND** fits rotated `90°` along the `320 mm` Y-axis!).
  * All 5 pod lanes stay full `59.0 mm`, all 4 inter-row bowties (`±30.3, ±90.9 mm`) and V-guide rails (`±103.5 mm`) remain untouched.
  * Shifted outer steel dowels slightly inward to `±140.0, ±47.0 mm` and aligned pull-out stop nubs & rear stop lugs to `±138.0 mm` (`64.5 mm` tall lug engaging the `63.5 mm` ceiling nub cleanly while clearing Bay 2's `9 mm` corner gussets).

### `v1.0.2` — Reinforced `5.5 mm` Drawer Back Wall & Inward Pull-Out Stop Posts (`±135 mm`)
* **Trigger (user CAD review):** Spotted that the rear vertical stop posts near the outer corners could conflict with Bay 2's internal `45°` top-corner roof gussets (`X = ±145.3..154.3 mm`), and the original thin (`4 mm`) rear wall made the upright posts vulnerable to snapping under strong pull-out force.
* **Fix:**
  * Shifted both the **rear drawer stop posts** and the **cabinet front ceiling stop nubs** inward to **`X = ±135.0 mm`** (`12.0 mm` wide → `X = ±129..141 mm`, giving **`4.3 mm` clear horizontal air gap** away from the Bay 2 `45°` gussets AND `≥ 1.8 mm` vertical clearance above all Vertuo pod rims in Lanes 1 & 5).
  * Thickened `DRAWER_BACK_WALL_T` from `4.0 mm → 5.5 mm` and upgraded both stop lugs into sturdy **`12.0 × 5.5 × 64.5 mm`** vertical posts with **`45°` base shoulder gussets** (`20 mm` wide base tapering smoothly to `12 mm`), keeping all `59` slots per lane (`590` total) and `0%` supports.


