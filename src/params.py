"""
Single source of truth for all millimeter dimensions of the
2-Tier, 5-Lane Nespresso Vertuo Pop Pod Cabinet (Bambu Lab H2D, PLA + Accu Steel Dowels).

v1.0.1 (Bambu Lab H2D Single-Nozzle Bed-Fit Upgrade):
  - Slimmed total cabinet width from 324.7 mm -> 316.6 mm (-8.1 mm!) so the cabinet
    fits cleanly inside the Bambu Lab H2D 325 mm single-nozzle print zone WITH room
    for a 3-4 mm outer brim (or 90-deg rotated along the 320 mm Y-axis), without
    requiring dual-nozzle filament matching!
  - Achieved zero loss in pod lane clearance (all 5 lanes stay full 59.0 mm!) by
    converting the 4x cabinet side bowties and 2x/drawer side bowties to clean
    THROUGH-SLOTS (no blind backing wall needed on the side walls):
      * Drawer side walls: 5.0 mm -> 3.0 mm (2.85 mm bowtie sits flush on both faces!)
      * Drawer-to-cabinet side clearance: 0.65 mm -> 0.60 mm per side
      * Cabinet side walls: 6.0 mm -> 4.0 mm (through-slot bowties + 9 mm Bay-2 gussets)
  - Retained 6x interlocking unified bowtie keys (36 x 12 x 2.85 mm) per drawer
    (4x between each of the 5 rows + 2x on left/right side walls) + 7x on cabinet
    (4x sides + 3x base underside, ZERO on top deck).
  - Retained 12x deeply encapsulated Accu 4x28 mm DIN 7 stainless steel dowels (HDP-4-28-A1).
  - V-guide rails remain at X = ±103.5 mm (2.2 mm clear of ±90.9 mm inter-row bowties).
"""

# ---------------------------------------------------------------------------
# Printer constraints (Bambu Lab H2D — single-nozzle build volume)
# ---------------------------------------------------------------------------
PRINTER_BED_X = 325.0
PRINTER_BED_Y = 320.0
PRINTER_BED_Z = 325.0

# ---------------------------------------------------------------------------
# Reference hardware: Standard Nespresso Vertuo Pop (rear water tank)
# ---------------------------------------------------------------------------
MACHINE_W = 136.0
MACHINE_D = 426.0
MACHINE_H = 250.0

# Reference Vertuo pod geometry (all standard sizes share outer rim)
POD_RIM_OD = 58.5          # Actual pod outer rim diameter (mm)
POD_RIM_THICK = 2.4        # Actual crimped rim thickness (mm)
POD_DOME_OD = 48.0         # Dome diameter near rim (mm)
POD_DEPTH_ESPRESSO = 25.0
POD_DEPTH_GRAN_LUNGO = 29.0
POD_DEPTH_MUG = 32.0
POD_DEPTH_XL = 37.0

# ---------------------------------------------------------------------------
# Dense vertical rim-slot lane geometry
# ---------------------------------------------------------------------------
NUM_LANES = 5
NUM_FLOORS = 2

LANE_RIM_DIA = 59.0        # Rim groove circular diameter (+0.5 to +1.85 mm clearance)
LANE_DOME_DIA = 51.0       # Rib saddle inner diameter (+3.0 mm dome clearance)
LANE_DIVIDER_T = 1.6       # Internal wall thickness between adjacent lanes (4 nozzle walls)
SLOT_PITCH = 7.0           # Ultra-dense vertical rim-slot spacing (mm)
SLOT_WIDTH = 3.6           # Rim groove width (+1.2 mm clearance over 2.4 mm rim)
RIB_THICK = SLOT_PITCH - SLOT_WIDTH  # 3.4 mm sturdy curved PLA ribs
CRADLE_HEIGHT = 24.0       # Height of curved cradle dividers above slot floor
DRAWER_FLOOR_T = 4.0       # Solid base thickness under deepest rim groove

# ---------------------------------------------------------------------------
# Width stack-up (X-axis) -> 316.6 mm total (8.4 mm spare on H2D 325 mm single-nozzle X!)
# ---------------------------------------------------------------------------
DRAWER_INNER_W = NUM_LANES * LANE_RIM_DIA + (NUM_LANES - 1) * LANE_DIVIDER_T  # 301.4 mm
DRAWER_SIDE_WALL_T = 3.0   # 3.0 mm solid walls with flush through-slot side bowties!
DRAWER_OUTER_W = DRAWER_INNER_W + 2 * DRAWER_SIDE_WALL_T                      # 307.4 mm
DRAWER_SIDE_CLEAR = 0.60                                                       # per side
CABINET_INNER_W = DRAWER_OUTER_W + 2 * DRAWER_SIDE_CLEAR                      # 308.6 mm
CABINET_SIDE_WALL_T = 4.0  # 4.0 mm solid cabinet walls with through-slot side bowties!
CABINET_OUTER_W = CABINET_INNER_W + 2 * CABINET_SIDE_WALL_T                   # 316.6 mm

# ---------------------------------------------------------------------------
# Depth stack-up (Y-axis) -> 445.0 mm total (split into Front & Back halves)
# ---------------------------------------------------------------------------
CABINET_OUTER_D = 445.0
CABINET_BACK_WALL_T = 7.5  # Solid rear wall for box rigidity
CABINET_SPLIT_Y = 222.5    # Front half = 222.5 mm, Back half = 222.5 mm

DRAWER_FRONT_FACE_T = 5.0
DRAWER_BACK_WALL_T = 5.5   # Reinforced 5.5 mm thick rear wall + chunky 12x5.5 mm stop posts!
DRAWER_FRONT_FINGER_GAP = 10.0  # Clear grip space behind dipped front cutout
DRAWER_REAR_CLEAR = 3.5         # Gap behind drawer before cabinet back wall
DRAWER_OUTER_D = CABINET_OUTER_D - CABINET_BACK_WALL_T - DRAWER_REAR_CLEAR    # 434.0 mm
DRAWER_USABLE_LANE_D = (
    DRAWER_OUTER_D - DRAWER_FRONT_FACE_T - DRAWER_FRONT_FINGER_GAP - DRAWER_BACK_WALL_T
)  # 413.5 mm
NUM_SLOTS_PER_LANE = int(DRAWER_USABLE_LANE_D // SLOT_PITCH)
DRAWER_SPLIT_Y = 217.0     # Clean flat seam: Drawer Front = 217.0 mm, Drawer Back = 217.0 mm

# ---------------------------------------------------------------------------
# Height stack-up (Z-axis) -> 176.5 mm total (~426.5 mm with Vertuo Pop)
# ---------------------------------------------------------------------------
CABINET_BASE_T = 10.0      # Heavy-duty 10 mm base (deeply encapsulates 4 mm steel dowels!)
V_RAIL_H = 3.0             # Support-free 45-deg bottom V-guide rail height
V_RAIL_BASE_W = 8.0
V_RAIL_TOP_W = 2.0
V_RAIL_CLEAR = 0.4         # Running clearance in drawer underside groove

BAY_CLEAR_H = 66.0         # Internal bay height
MID_SHELF_T = 12.0         # Heavy-duty 12 mm divider shelf between Floor 1 & 2!
ROOF_THICK = 20.0          # Heavy-duty 20 mm internally ribbed anti-sag PLA roof
ROOF_SKIN_TOP_T = 5.0      # Thick 5 mm solid seamless top deck (ZERO top bowties!)
ROOF_RIB_DEPTH = ROOF_THICK - ROOF_SKIN_TOP_T  # 15.0 mm deep internal grid ribs
SPILL_LIP_H = 2.5          # Raised perimeter drip lip around top deck
SPILL_LIP_W = 4.5

CABINET_BODY_H = (
    CABINET_BASE_T + BAY_CLEAR_H + MID_SHELF_T + BAY_CLEAR_H + ROOF_THICK
)  # 174.0 mm
CABINET_TOTAL_H = CABINET_BODY_H + SPILL_LIP_H  # 176.5 mm

# Drawer front, side & reinforced pull-out stop posts
DRAWER_FRONT_H = 62.0      # Covers pods cleanly inside 66 mm bay
DRAWER_SIDE_H = 34.0       # Tall 3.0 x 34.0 mm side beams with flush through-slot side bowties!
DRAWER_STOP_X = 135.0      # Shifted ~13 mm inward from outer edge -> 4.3 mm clear of Bay 2 45-deg roof gussets!
DRAWER_STOP_POST_W = 12.0  # Sturdy 12.0 x 5.5 mm vertical posts with 45-deg base shoulder gussets
DRAWER_STOP_POST_H = 64.5  # Engages Z=63.5..66.0 mm ceiling stop nub by 1.0 mm
# Minimalist dipped top-edge cutout handle (matching rim_slot_closeup)
HANDLE_DIP_W = 100.0
HANDLE_DIP_DEPTH = 15.0
HANDLE_DIP_R = 12.0

# ---------------------------------------------------------------------------
# Off-the-shelf UK hardware (Accu & Screwfix) + Unified Bowtie Joinery
# ---------------------------------------------------------------------------
# 1) Steel Dowel Pins: Accu DIN 7 Stainless Steel (A1) 4 mm x 28 mm (SKU: HDP-4-28-A1)
DOWEL_SKU = "Accu HDP-4-28-A1"
DOWEL_DIA = 4.0
DOWEL_HOLE_DIA = 4.15
DOWEL_LEN = 28.0
DOWEL_COUNT = 12

# 2) ONE UNIFIED Drop-In Printed Bowtie Dovetail Key (36 x 12 x 2.85 mm) across BOTH Cabinet & Drawers!
#    - Cabinet (7x): 2x Left side (through-slot) + 2x Right side (through-slot) + 3x Base underside (blind), ZERO on top deck!
#    - Lower Drawer (6x): 4x Underside between each of the 5 rows (blind) + 2x Left/Right sides (through-slot)!
#    - Upper Drawer (6x): 4x Underside between each of the 5 rows (blind) + 2x Left/Right sides (through-slot)!
#    Total = 19 keys needed (print plate includes 20 keys = 19 + 1 spare!)
BOWTIE_LEN = 36.0          # Spans 18 mm into each half across split seam
BOWTIE_NECK_W = 7.0        # 7 x 2.85 mm = 20 mm^2 PLA neck (~100 kg tensile strength each!)
BOWTIE_END_W = 12.0        # Fits cleanly between lanes with 2.2 mm gap to V-grooves!
BOWTIE_DEPTH = 3.0         # Pocket depth on blind underside slots; side walls use full through-slots!
BOWTIE_CABINET_COUNT = 7
BOWTIE_DRAWER_COUNT = 6    # Per drawer (4 inter-row + 2 through-slot side walls)
BOWTIE_TOTAL_NEEDED = BOWTIE_CABINET_COUNT + 2 * BOWTIE_DRAWER_COUNT  # 19 keys!
BOWTIE_PLATE_COUNT = 20    # 19 needed + 1 spare

# 3) Anti-Slip Rubber Pads: Screwfix Fix-O-Moll 12 mm x 3.2 mm (SKU: 651XX)
PAD_SKU = "Screwfix 651XX"
PAD_POCKET_DIA = 13.0
PAD_POCKET_DEPTH = 1.5
PAD_COUNT = 6

# Rear power-cord pass-through notch
CORD_NOTCH_W = 26.0
CORD_NOTCH_H = 14.0

PRINT_TOLERANCE = 0.25     # Per-side slip/glue clearance for Bambu PLA

# Quick-print test coupon (tests pod rim slots + Accu 4 mm pin + universal bowtie key!)
COUPON_LANES = 1
COUPON_SLOTS = 8
COUPON_D = COUPON_SLOTS * SLOT_PITCH + 6.0   # 62.0 mm
COUPON_W = LANE_RIM_DIA + 2 * 5.0            # 69.0 mm (keeps 5.0 mm walls on coupon for corner 4 mm dowel test bore)
