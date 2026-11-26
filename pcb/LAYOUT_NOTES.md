# 48V_Supply layout notes: stage 1 (placement + critical power copper) and stage 2 (routing, planes, silk, export)

Stage 2 (routed, DRC-clean, exported) and the review fixes (LAYOUT_REVIEW.md) are at the end of this file; the
review-fix section supersedes earlier numbers where they differ. The stage-1 text below describes the placement
and power copper; where stage 2 changed something it says so in the stage-2 section ("Placement changes").

Status 2026-11-26. Board: `pcb.kicad_pcb` (copy: `route_job/stage1.kicad_pcb`). Built without the GUI from the
schematic of 2026-11-26 (PLAN net names, J1.2 = VIN_RAW, R6 2512, R16 4.7k, R24 2.2k, R32 4.7k).

## Rebuild (re-runnable, KiCad closed)

`gen/make_stage1.sh` = netlist export → `gen/netclasses.py` (writes `pcb.kicad_pro`) → `gen/build_board.py`
(footprints, fields, DNP/BOM/pos flags, sheet paths, pad nets) → `gen/place.py` (positions from
`gen/placement.py`, outline, keep-outs, stack-up, copper from `gen/copper.py`, zone fill) → DRC.
After a schematic change, run it again: placement and copper are kept because they live in the scripts, not in the
board. `gen/plan_view.py` draws the placement and checks courtyards without KiCad (`scratch/l1/plan.png`).
`gen/metrics.py` prints the loop numbers below. The copper coordinates in `copper.py` assume the placement in
`placement.py`. If a part moves, update both.

## DRC (stage 1 end)

`kcli pcb drc --severity-all --schematic-parity`:

| Check | Result |
|---|---|
| Errors (clearance, courtyard, isolation, creepage, edge, hole) | 0 |
| Schematic parity | 0 |
| Silkscreen warnings | 2: D6 silk touches the U1 pin-1 mark. Clean up with the silk pass. |
| Unconnected items | 106, all left for stage 2 (list below) |

The isolation rules in `pcb.kicad_dru` load and work: a test PGND track placed on the secondary side was flagged by
both `ISOLATION clearance` (3.0 mm) and `ISOLATION creepage` (3.0 mm), and the test was then removed. The
`SW` / `SEC` keep-away rules use the plain names (`SW`, `SEC`, `SNB_S`, `CLAMP`), so they now match.

## Board, stack-up, rules

- **Outline 88 × 52 mm, corner radius 2 mm** (the PLAN asked for 80 × 46).
  - The courtyards alone add up to 3620 mm², and the 3 mm gap adds 138 mm². Together that is more than
    80 × 46 = 3680 mm².
  - The gap column needs C18 + T1 + U5 + U4 + C19 stacked: 4.6 + 30.7 + 5.7 + 5.7 + 4.6 = 51.3 mm, so the board
    has to be at least 52 mm tall.
  - The 88 mm width is set by the right-hand column: T1 courtyard edge → input-cap column 4.7 → F1 3.6 → J1 16.0.
- **Mounting holes:** 4 × M3 (H1–H4) at 3.8 / 3.8 mm from the corners. Each has a Ø 7.6 mm copper keep-out on all
  layers (screw head and washer), so a metal chassis cannot bridge the barrier.
- **Stack-up:** JLC04161H-7628, 1.6062 mm, ENIG.

  | Layer | Thickness |
  |---|---|
  | F.Cu | 0.035 |
  | Prepreg 7628 (εr 4.4) | 0.2104 |
  | In1 | 0.0152 |
  | Core | 1.065 |
  | In2 | 0.0152 |
  | Prepreg 7628 (εr 4.4) | 0.2104 |
  | B.Cu | 0.035 |

- **Board minimums (JLC):**
  - Track 0.1, clearance 0.1, via 0.45 / 0.2, annular ring 0.125.
  - Hole clearance 0.2, hole to hole 0.25, copper to edge 0.3.
  - Silk text ≥ 1.0 / 0.15, silk clearance 0.15.
  - The Default class (0.15 / 0.127, via 0.45 / 0.2) has no nets.

**Net classes** (`pcb.kicad_pro`, one exact-name pattern per net, generated). A net with pins on both sides would
be an error; there are none.

| Class | Track / clearance / via | Nets |
|---|---|---|
| P_PWR | 1.0 / 0.3 / 0.6-0.3 | CLAMP CSP SW VIN VIN_F VIN_P VIN_RAW |
| P_GND (stage 2) | 1.0 / 0.2 / 0.6-0.3 | PGND |
| P_SIG | 0.2 / 0.2 / 0.45-0.2 | BIAS COMP CS DITH GATE GATE_Q OVP_Z Q2_G Q4_B RT SNB_P SS UVLO VCC + T1 NC 3/4, U1 PGOOD |
| S_PWR | 1.0 / 0.3 / 0.6-0.3 | SEC SNB_S VO1 VOUT |
| S_GND (stage 2) | 1.0 / 0.2 / 0.6-0.3 | SGND |
| S_SIG | 0.2 / 0.2 / 0.45-0.2 | FB_CZ FB_K FB_REF LEDA LED_A OVPA OVP_K OVP_REF Q5_B Q5_C RAIL12 RAILM SS2 + T1 NC 8-11 |

## Placement and isolation

Board coordinates are in mm from the top-left corner (KiCad adds 100 / 100).

- **T1** is at 45.85 / 20.4, hand-fit.
  - The primary row (pins 1–6, x 59.8) is on the right and the secondary row (pins 7–12, x 31.9) is on the left.
  - Pin 1 is at the bottom right, as in the footprint.
- **Isolation gap:** x 33.18–36.18 (T1 x − 12.67 … − 9.67), over the full board height.
  - It is a rule area named `ISOLATION_GAP_3mm`: no tracks, vias or zone fills on any copper layer.
  - The In1 / B.Cu PGND | SGND split and the In2 VIN | VO1 / VOUT split end at the gap.
- **Parts that cross the gap**, from top to bottom:
  - C18 (VIN–SGND) at the top, beside T1 pins 5/6 and the VIN caps.
  - U5 (OVP → UVLO) and U4 (feedback → COMP) below T1.
  - C19 (PGND–SGND) at the bottom edge, on the Q1 / R7 side of the board.
  - On every one of them the secondary pads are left of the gap and the primary pads right of it. The Y caps can
    only sit above or below T1, because the gap runs under the T1 body.
- **Layout style:** passives are aligned on 0.05 mm grids with equal pitch (0603 columns at 1.7 mm, the input-cap
  column at 3.35 mm). THT parts, the optos and the holes are locked.

### Cells

**(a) Hot loop 1** (`gen/metrics.py`, pad centre to pad centre)
- C3–C8 + C37 (7 × 10 µ 1210) form a column right of the T1 courtyard. VIN pads face pins 5/6, PGND pads face out.
- Q1 (rot 90) sits under the column: its drain slug faces SW pins 1/2, with S S S G on the bottom row. R7 is
  directly under the sources.
- Loop C37 → pin 5 → (winding) → pin 2 → Q1 → R7 → C37: enclosed area 73 mm². Through C5: 165 mm². Through C3:
  211 mm².
- The PGND return R7.2 → caps runs on **In1**, 0.21 mm under the forward path: there are 5 vias at R7.2, and 0.45
  vias between every pair of cap PGND pads plus 3 × 0.6 vias.
- A F.Cu PGND path R7 → caps is not possible, because Q1 and D2 sit between them. The In1 return is the
  lower-inductance path anyway.
- SW copper is F.Cu only, 74 mm²: T1 pins 1/2 + Q1 drain + D2 anode (+ a 0.8 mm stub to the DNP R6).
- **Clamp:** D2 (anode on the SW copper, right of Q1), then C10 and D11 at the D2 cathode. Loop pin 2 → D2 → C10 →
  pin 5: 119 mm², mostly T1's own pin spacing.
  - R2–R5 sit in a row along the top edge. The VIN pads share In2 vias; CLAMP reaches them over a 0.8 mm B.Cu bus.
- **Gate cell:** U1 is directly below R7.
  - GATE_Q runs straight down from Q1 pin 4, under the R7 body, to R8 / D6. GATE then goes from R8 to U1 pin 3,
    8.8 mm in total.
  - Pre-routed, locked: Q1.4 → R8 → U1.3, D6 A/K.
- **Kelvin sensing of R7:**
  - CS is picked up by a 0.25 mm F.Cu track from the inner edge of R7 pad 1 (CSP) to R9 pad 1 (3.1 mm, locked).
    R9 / C12 sit at U1 CS (R9.2 → U1.5 is 2 mm).
  - U1 GND / EP: 2 × 0.45 / 0.2 vias in the EP to In1, 7 mm south of the R7 pad 2 vias. The hot-loop return leaves
    R7.2 northward (toward the caps), so no switching current flows between the R7.2 vias and the U1 EP vias.
  - A F.Cu track from R7.2 to U1 GND would have to cross the gate path, so the tap is made through In1.
  - **Stage 2: do not cut In1 between R7 and U1.**
- U1 decoupling sits at the pins: C14 (VCC) and C13 (BIAS) right of U1, R10 next to them. R11, C15, R13, C16, R15
  and R14 are in a row under the bottom pin row. R16, C17 and Q3 are at COMP / SS (left of U1).

**(b) Hot loop 2**
- D3 (rot 270) has its anodes 4.8 mm from pin 7. C21–C24 form a column under D3: VO1 pads outside, SGND pads toward
  pins 8–12.
- An SGND F.Cu pour joins the cap pads to pin 12 (stage 1; now pin 8, see "Review fixes").
- Loop pin 7 → D3 → C21 → pin 12: 78 mm². Through C24: 136 mm² (stage 1; with SGND on pin 8: 39 / 97 mm², see "Review fixes").
- The RC snubber (R19, R20, C20) is right above D3: SEC pour → SNB_S pour → C20 → VO1.

**(c) Input**
- J1 is at the right edge, with its mating face on the edge. Its pin 2 (VIN_RAW) is the upper pin.
- Chain: F1 (vertical, aligned with J1.2) → Q2 (drain left, sources right) → D1 / C2 (PGND pads toward J1.1)
  → L1 → VIN.
- D4 / R1 (Q2_G) are right of C2. C1 is at the bottom middle, with vias to In2 VIN and In1 PGND.

**(d) Output**
- L2 is next to D3 (VO1 side). C25 / C26 sit on the VO1 pour. C29, J2 (left edge), C27 / C28 / D7 / C30 sit on
  the VOUT pour.
- R21 / D8 (the LED) and TP5 / TP6 are at the left edge.

**(e) Feedback and OVP cells** (bottom left, beside the U4 / U5 LED pins)
- The OVP row (R32–R35, R30, R31, C35) is at y 35. U7 and Q5 are at y 39.3, beside the U5 LED pins.
- U6 and D10 are at y 44.35, beside the U4 LED pins. The feedback row (R24, R25, R28, C32, C33, R26, R27) is at
  y 49.4.
- Rail parts R22, R23, D9, C31, plus R29 and C34, sit to the left.
- R26 (top end on **VO1**) sits beside U6. The VO1 connection to it is a stage-2 track from the In2 VO1 pour
  (In2 VO1 ends at y 33.3).

**(f) Input OVP / UVLO:** Q4, R17, R18, C36 and D5 sit right of U5's transistor pins. R14 / R15 / C16 sit at U1 UVLO.

## Power copper (stage 1, all locked or in zones)

| Layer | Content |
|---|---|
| F.Cu (zones priority 4–6, solid pad connection) | SW, VIN (pins 5/6 + cap VIN pads + R4/R5 VIN), PGND cap strip, CSP, R7 PGND, CLAMP, VIN_RAW, VIN_F, VIN_P (to L1), L1-VIN, C1 pads; SEC, SNB_S, VO1, SGND (caps → pin 8), VOUT |
| In1 | PGND (primary) and SGND (secondary), solid, thermal reliefs on THT pins |
| In2 | VIN (whole primary); VO1 (x 17.4–33.2, y 0–33.3); VOUT (L-shape left / bottom left) |
| B.Cu | PGND and SGND pours; VIN_RAW strip; CLAMP bus |

**Vias:**
- 0.6 / 0.3 arrays at the power pads.
- 0.45 / 0.2 vias between adjacent same-net cap pads (C3–C37, C21–C24), placed so they are not in a pad.
- 2 × 0.45 / 0.2 vias in the U1 EP. These are via-in-pad: ask JLC for plugged vias, or accept a little solder
  wicking.

**F.Cu pour areas (mm²):**

| Net | Area |
|---|---|
| SW | 74 |
| CSP | 12 |
| SEC | 43 |
| SNB_S | 18 |
| CLAMP | 25 |
| VIN | 195 |
| PGND | 133 |
| VO1 | 173 |
| SGND | 105 |
| VOUT | 190 |

## Left for stage 2 (106 unconnected items)

| Net | Items |
|---|---|
| PGND | 20 |
| SGND | 11 |
| RAIL12 | 7 |
| COMP | 5 |
| FB_K | 5 |
| UVLO | 5 |
| VOUT | 5 |
| FB_REF | 4 |
| OVP_REF | 4 |
| VIN | 4 |
| OVP_K | 3 |
| Q4_B | 3 |
| SS | 3 |
| VCC | 3 |
| BIAS | 2 |
| CS | 2 |
| DITH | 2 |
| LEDA | 2 |
| OVPA | 2 |
| Q2_G | 2 |
| SS2 | 2 |
| FB_CZ | 1 |
| LED_A | 1 |
| OVP_Z | 1 |
| Q5_B | 1 |
| Q5_C | 1 |
| RAILM | 1 |
| RT | 1 |
| SNB_P | 1 |
| VIN_P | 1 |
| VO1 | 1 |

**What these are:**
- **PGND / SGND / VIN / VOUT items:** small-signal pads (decoupling caps, divider ends, opto emitters, TL431 anodes,
  test points). Each needs a local via to its plane, or a short track.
- **Long nets:**
  - COMP U4.4 → U1.6: 27.5 mm.
  - UVLO U5.4 → U1.12: 31 mm.
  - Route both over unbroken In1 PGND (F.Cu or B.Cu) and keep them away from the SW / CLAMP copper and the CLAMP
    B.Cu bus.
- **Other connections:**
  - VO1 → R26: from the In2 VO1 pour, via at about x 18–24 / y 31–33, then down to R26.
  - VIN_P → D4 K: short.
  - Q2_G: Q2 pin 4 (top right of Q2) → D4 / R1. Use B.Cu under J1.2's VIN_RAW strip only where clearance allows.

## Stage 2 must know

1. **Isolation:**
   - Never route, add vias or pour inside x 33.18–36.18, or inside the Ø 7.6 mm hole keep-outs.
   - Every P-class net must stay ≥ 3 mm (clearance and creepage) from every S-class net. DRC checks this.
2. **Locked pre-routes:** gate, Kelvin CS, CLAMP bus, R6 SW stub, cap stubs. The power vias are locked. Keep the
   zone priorities: F.Cu power pours 4–6, planes 0–1.
3. **Signal routing layers:**
   - In2 is a full VIN plane on the primary side, and VO1 / VOUT on the secondary side. Signals there would cut
     the plane.
   - Route signals on F.Cu and B.Cu. B.Cu pours (PGND / SGND) will re-fill around them.
4. **Keep SW small:** nothing else on the SW pour. R6 / C11 (drain RC snubber) are DNP; their 0.8 mm stub can be
   cut if they are never fitted.
5. **Silkscreen** (user preference): reference designators are hidden. Add only connector names (J1 +/−, J2
   48 V / GND), pin-1 marks and needed pin names.
6. **J1 outline:** the XT30 face sits 0.2 mm inside the right edge. Check the 1:1 fit of T1 and J1 with a printout.
   The T1 footprint is still "verify against a real former" (SCHEMATIC_NOTES).

---

# Stage 2 (2026-11-26): routing, planes, thermal copper, silkscreen, DRC, JLC export

**Result:** `pcb.kicad_pcb` is routed and DRC-clean: **0 errors, 0 unconnected, 0 schematic-parity issues**
(`kcli pcb drc --severity-all --schematic-parity --all-track-errors`), 1 cosmetic warning (below). All 230 track
segments are 0 / 45 / 90° (`scripts/angles.py`: 0 % off-angle, 507 mm). JLC files are in `jlcpcb/` (see its README).

## Rebuild (re-runnable, KiCad closed)

`gen/make_stage2.sh` = `NO_LIVE=1 gen/make_stage1.sh` (stage 1 into `route_job/stage1/`, live board untouched)
→ `gen/route.py` (hand routes as data) → `gen/pours.py` (zone settings, local thermal copper, plane / thermal /
stitching vias with a clearance fit check) → `gen/silk.py` (labels, barrier, refs to F.Fab) → angle check → DRC.
Only when DRC shows 0 errors and 0 unconnected is the result copied to `pcb.kicad_pcb` (previous board →
`scratch/l2/pcb.kicad_pcb.bak`), checked again with schematic parity, and measured with `gen/iso_check.py`.
`SKIP_STAGE1=1` reuses the stage-1 board, `EXPORT=1` also writes `jlcpcb/` and the renders in `scratch/l2/render/`.
Intermediates: `route_job/stage2/s2_route`, `s2_pours`, `stage2` (each with its .kicad_pro / .kicad_dru).

Route points in `route.py` are mostly pad references (`'U1.6'`, `('C14.1', dx, dy)`), so small part moves carry the
routes along; absolute points assume `placement.py`. After a schematic change: re-run `make_stage2.sh`, then look at
the DRC output: a new or renamed net shows up as unconnected and needs an entry in `route.py`.
Helpers: `gen/dump.py` (geometry JSON) + `gen/view.py` (host matplotlib view with pad / net labels),
`gen/iso_check.py` (P↔S distances).

## Placement changes in stage 2 (small signal parts only)

The critical power placement (T1, Q1, R7, U1, D3, C3–C37, C21–C24, J1, F1, Q2, the isolation parts) is unchanged.
The U1 pin escape needed these moves (all in `placement.py` / `copper.py`):

| Part | Change | Why |
|---|---|---|
| D6 | 0.1 mm up (GATE / GATE_Q straps in `copper.py` follow: y 42.6 / 40.5) | VCC passes under D6.1 with 0.3 mm |
| C13 / C14 | swapped: C13 (BIAS) at 70.9, C14 (VCC) at 72.55 | pin 1 (BIAS) is the outer pin and goes straight into C13; pin 2 (VCC) is boxed in by GATE and BIAS and can only leave upward, over C13 |
| R10 | rot 180, horizontal at 74.9 / 44.85 | BIAS end fed through the C13 / C14 inter-pad channel, VIN end straight to TP1 |
| R12, R11, C15, R13 | x 64.3 / 65.8 / 67.6 / 69.45 (was 64.95 / 66.6 / 68.25 / 69.9) | DITH, SS, RT, UVLO fan out from the bottom pin row; SS via fits between R11 and C15 |
| Q3 | rot 180 | Q3 COMP pin in line with U1.6 / R16.2, C17 straight above it |
| C17 | x 62.9 → 62.55 | above Q3.2 |
| U6 | rot 270 → 90 | REF and K at the bottom: FB_REF goes straight down into the divider row, FB_K straight to U4.2 |
| TP1, TP2 | x 77.5 → 77.8 | room for R10 |
| Net classes | new **P_GND / S_GND** (track 1.0, clearance 0.2, via 0.6 / 0.3) for PGND / SGND (`gen/netclasses.py`) | 0.3 mm to every ground pad made the U1 / TL431 cells unroutable; the isolation rules match `P_*` / `S_*` and still apply |

## Layer usage

| Layer | Content |
|---|---|
| F.Cu | parts, stage-1 power pours, **every sensitive run** (COMP, CS, GATE, FB_REF, FB_K, SS2, OVP cell, the U1 pins), via stubs. 339 mm of tracks. |
| In1 | PGND (primary) / SGND (secondary) solid; only via holes. **Not cut between R7 and U1** (Kelvin ground tap stays intact). |
| In2 | VIN (primary), VO1 / VOUT (secondary) planes; no tracks. |
| B.Cu | PGND / SGND pours; stage-1 VIN_RAW strip and CLAMP bus (now a 1.6 mm strip); short signal hops where two nets must cross: VCC (pin 2 → R16 / R12), SS (C15 → Q3), UVLO (11.6 mm under C1), RAIL12, OVP_REF, LEDA, VO1 → R26; thermal islands VO1 (D3), SW (Q1), CSP (R7.1). 168 mm of tracks. |

## Routing decisions

- **COMP** (U4.4 → U1.6, 36 mm, 0 vias, all F.Cu over In1 PGND): one straight line U1.6 → R16.2 → Q3.2 (C17 directly
  above Q3.2), then west at y 43.35 to U4.4, branch down to TP3. Nearest SW copper 2.35 mm (C17 vs the R6 SW pad),
  CLAMP 8.8 mm.
- **UVLO** (U5.4 → U1.12, 52 mm, 2 vias): F.Cu around Q4 (Q4.3 tap), one 11.6 mm B.Cu section under C1 (it has to
  cross COMP and SS somewhere), then F.Cu along the bottom edge (y 50.6) up between C16 and R15 to the
  C16 / R15 / R14 row and U1.12. The B.Cu section is over In2 VIN (quiet, decoupled), the rest over In1 PGND.
  Nearest SW 8.6 mm, CLAMP 9.1 mm.
- **CS / Kelvin:** stage-1 pickup R7.1 inner edge → R9.1 kept; R9.2 → U1.5 0.25 mm at 45° (1.8 mm), C12 on R9.2.
  U1 GND pins 4 / 8 go into the EP; the EP has 2 vias to In1 PGND; nothing cuts In1 between R7.2 and U1.
- **Gate loop:** stage-1 GATE_Q (Q1.4 → R8 / D6) and GATE (R8 / D6 → U1.3) unchanged apart from the 0.1 mm D6 shift
  (8.8 mm Q1 gate → U1 pin 3, F.Cu over In1).
- **VCC:** pin 2 → up 0.35 → over C13 → C14.1 (3.6 mm, 0.25 mm). C14's ground goes to the U1 EP through C13.2 and a
  0.3 mm F.Cu strap (no via in the gate-drive loop) plus one via. VCC then drops to B.Cu (via above C14) and runs under
  U1 to R16.1 and R12.1 (DNP).
- **BIAS:** pin 1 straight into C13.1; C13 → R10 through the gap between the C14 pads (0.22 mm to C14's VCC and
  PGND pads, under the C14 body).
- **SS:** pin 9 → C15; C15 → via between R11 / C15 → B.Cu under the passive row → Q3.1; Q3.1 → TP4 on F.Cu.
- **Secondary feedback / OVP:** FB_REF all F.Cu, 8.8 mm, 0 vias (U6.1 straight down to C32 / C33 / R26 / R27);
  FB_K F.Cu (D10.1 over the top of U6, U6.2 → U4.2, U6.2 → R25 / R28 / C33); RAIL12 F.Cu where planar plus a B.Cu
  backbone (R32.1, R24.1); OVP_REF U7.1 → B.Cu → R31 / C35; LEDA one B.Cu hop; VO1 tap for R26 (divider top before
  L2) is a 25 mm B.Cu track from a via in the VO1 pour down the left side.
- **Input:** Q2_G runs on F.Cu between the D1 and C2 pad rows to D4 / R1; D4 cathode into the VIN_P pour.

## Track widths and current paths

| Path | Copper |
|---|---|
| J1 → F1 (VIN_RAW, 3–4 A) | 3.1 mm strip on F.Cu **and** B.Cu, 3 × 0.6 vias between them |
| F1 → Q2 drain (VIN_F) | F.Cu pour 2.15–3.3 mm |
| Q2 source → D1 / C2 / L1 (VIN_P) | F.Cu pour 2.75 mm, then 1.7 mm down to L1 (≈ 5 A at +20 °C on 1 oz outer) |
| VIN (input caps, T1 pins 5 / 6, R2–R5, C1) | 195 mm² F.Cu pour + In2 plane, 25 × 0.6 vias |
| Hot loop 1 (5–6 A rms, 10 A peak) | SW 74 mm² F.Cu (+ 35 mm² B.Cu under Q1), CSP 12 mm², PGND return on In1 under the loop (stage 1) |
| Secondary (1.5 A DC, 4 A pulses) | SEC 43 mm², VO1 173 mm² F.Cu + In2 + 82 mm² B.Cu island, VOUT 190 mm² F.Cu + In2 plane |
| Signals | 0.2 mm (P_SIG / S_SIG); VCC, BIAS, CS, RAIL12, RAILM, LED_A 0.25 mm; GATE 0.3–0.4 mm (stage 1); nothing below 0.2 mm |
| Plane taps | PGND / SGND / VIN / VOUT stubs 0.3–0.4 mm with 0.45 / 0.2 or 0.6 / 0.3 vias |

## Ground, planes, stitching, thermal reliefs

- `pours.py` gives every SMD pad of PGND / SGND / VIN / VOUT that has no copper yet the shortest 45° stub plus via
  that passes the fit check (class clearances, 0.4 mm to SW / CLAMP / SEC / SNB_S, 3 mm P↔S, hole-to-hole 0.3, edge,
  strip and M3 keep-outs, no via in a pad): 14 pads here, the rest are in `route.py`.
- **Stitching: 205 vias** (122 PGND, 83 SGND, 0.45 / 0.2): rings at the Y-cap ends (C19.1 PGND, C19.2 and C18.2 SGND)
  and at C1−, grids under the C3–C37 PGND strip, the C21–C24 SGND strip and the J1− / D1 / C2 return area, and a 4 mm
  grid elsewhere, 1.5 mm from the edge. A stitching via is only placed where both In1 and B.Cu have same-net copper
  (B.Cu with 0.6 mm around it), never in the 3 mm strip or the M3 keep-outs.
- **Thermal reliefs:** planes and ground pours (In1, In2, B.Cu, priority < 4) use THT_THERMAL: THT pads (J1, J2, T1,
  C18, C19) get a 0.4 mm gap and 4 × 0.8 mm spokes, SMD pads and vias connect solid. The stage-1 F.Cu power pours stay
  solid, so the current-carrying THT pins (T1 1/2/5/6, J1, J2.1) are solid on F.Cu: use a 60–80 W iron.
- No isolated copper (all zones: island removal "always"; DRC isolated_copper = 0).

## Thermal copper (own net only)

| Part | Added |
|---|---|
| D3 (V10P20, VO1 tab) | 14 × 0.45 VO1 vias beside the tab (between tab and L2.1, under the tab, around C20) into In2 VO1 and an 82 mm² B.Cu VO1 island |
| Q1 (drain = SW) | 9 SW vias beside the drain slug into a 35 mm² B.Cu SW patch **no larger than Q1** (SW total 109 mm²) |
| R7 | PGND pad: 5 × 0.6 vias (stage 1); CSP side: 5 vias + 13 mm² B.Cu CSP under Q1 sources / R7.1 |
| R2–R5 | VIN pads: 3 × 0.6 vias per pad pair into In2; CLAMP pads: small F.Cu CLAMP pads below each + 6 vias into the B.Cu CLAMP strip (56 mm², widened bus) |
| D11 | VIN pad: 2 × 0.6 vias (stage 1) into In2; CLAMP pad on the CLAMP pour |

No vias in the pads of any JLC-placed part except the 2 U1 EP vias (see `jlcpcb/README.md`, tented recommended).

## Silkscreen

- No reference designators on silk: all references moved to F.Fab (visible there, 0.8 mm).
- Top: "24V IN" with the footprint's +/− at J1; "48V OUT" (vertical) with + / − at J2; test-point names VIN, GND,
  COMP, SS, VOUT, SGND; pin-1 marks from the footprints; isolation barrier = dashed lines 0.45 mm inside both edges of
  the 3 mm strip wherever no other silk is, "1500 VAC" in the strip (under the T1 body), "SEC" / "PRI" below T1.
- Bottom (no parts, fully visible): dashed barrier, "ISOLATION 1500 VAC" in the strip, "SEC" / "PRI",
  "48V_Supply rev A", "24V IN" and "48V OUT" with + / − at the THT pins.
- Each label is placed at the free spot nearest its target (0.15 mm from other silk, pads, holes, edge). Silk may
  cross tented vias.
- The 2 stage-1 silk warnings are fixed: D6's cathode bar now starts 0.3 mm right of the U1 pin-1 mark.

## Isolation verification

Measured with `gen/iso_check.py` (exact polygon distances, all copper incl. zone fills):

| Layer | Min P↔S copper | Where |
|---|---|---|
| F.Cu | **4.28 mm** | PGND stitching via ↔ T1 pin 9 pad |
| In1 | **3.00 mm** | PGND / SGND planes across the strip |
| In2 | **3.00 mm** | VIN / VO1 planes across the strip |
| B.Cu | **3.00 mm** | PGND / SGND pours across the strip |

- Creepage: no slot, so the surface path equals the clearance on F.Cu (≥ 4.28 mm) and B.Cu (≥ 3.00 mm); DRC's
  3.0 mm creepage rule passes. Inner layers are solid insulation.
- No copper, track or via in x 33.18–36.18 on any layer. Parts across the strip: T1, U4, U5, C18, C19 only.
- No-net metal (T1 clamp tabs, M3 holes) ≥ 2.18 mm from secondary copper (rule 2.0).

## DRC result (pcb.kicad_pcb)

| Check | Result |
|---|---|
| Errors | 0 |
| Unconnected | 0 |
| Schematic parity | 0 |
| Warnings | 1: `lib_footprint_mismatch` D6, because the D6 silk was trimmed on the board. "Update footprint from library" restores the original silk and brings back the D6 / U1 silk warning. |

## Export (jlcpcb/)

`pcb_jlcpcb_gerbers.zip` (F/In1/In2/B copper, masks, paste, silk, Edge.Cuts, PTH + NPTH drill), `gerbers/`,
`pcb_BOM_JLC.csv` (59 lines, 91 parts), `pcb_CPL_JLC.csv` (91 parts, top), `README.md` (order settings, via handling,
hand-fit list, rotation check table). Renders: `scratch/l2/render/` (F, B, In1, In2, silk, courtyard PNGs; 3d_top /
3d_bottom).

## For the reviewer / open issues

1. **M3 screws on the primary side (H2, H4)** (stage-1 decision): the Ø 7.6 mm keep-out leaves a washer about 0.3 mm
   (under mask) from PGND / VIN copper. With a metal chassis that is also screwed at H1 / H3 (secondary side), the
   chassis would bridge the barrier. Use nylon screws / standoffs at H2 / H4 (or all four), or enlarge the primary
   keep-outs to Ø ≥ 13 mm (needs a placement change).
2. VCC cap C14 sits 3.6 mm from U1 pin 2 (the pin order forces the BIAS cap first). Check gate-drive ringing at
   bring-up.
3. BIAS runs between the C14 pads (0.22 mm to them, under the C14 body).
4. UVLO has an 11.6 mm B.Cu section over In2 VIN (crossing COMP is unavoidable); VO1 → R26 tap is 25 mm on B.Cu.
5. U1 EP vias are via-in-pad (tented recommended, see README); TP1 / TP2 have a via in the pad (no part).
6. SW stub to the DNP R6 (stage 1) is still there: cut it if R6 / C11 stay unfitted.
7. F.Cu has no general ground fill (the planes do that); free F.Cu areas only carry stitching vias.
8. Still open from stage 1: 1:1 print check of T1 (former) and J1 (XT30 "+" side).
9. Check the JLC rotation preview with the table in `jlcpcb/README.md`.

## Scratch (can be deleted)

- `pcb/scratch/l2/`: renders, geometry dumps, DRC JSONs, debug scripts, `old_jobs/` (a Freerouting test copy, not
  used, and intermediate boards r1–r3), `pcb.kicad_pcb.bak`, copies of the stage-1 scripts before the stage-2 edits.
- `pcb/route_job/stage2/s2_route.*`, `s2_pours.*` (regenerated by `make_stage2.sh`).

---

# Review fixes (2026-11-26, LAYOUT_REVIEW.md, lead decisions 0–7)

All changes live in the generators (`gen/netclasses.py`, `pcb.kicad_dru`, `gen/placement.py`, `gen/copper.py`,
`gen/route.py`, `gen/pours.py`, `gen/silk.py`, `gen/fp_gen.py`, `gen/metrics.py`, `gen/iso_check.py`,
`gen/make_stage1.sh`, `gen/make_stage2.sh`); `sh gen/make_stage2.sh` (with `EXPORT=1`) rebuilds everything from the
schematic. `make_stage1.sh` now also runs `gen/fp_gen.py`; `make_stage2.sh` stops if a pcbnew step writes no output.

## Result

| Check | Result |
|---|---|
| DRC `kcli pcb drc --severity-all --schematic-parity --all-track-errors` | **0 errors, 0 unconnected, 0 parity**; 2 warnings `lib_footprint_mismatch` (D6 silk trim; J2 pin-1 triangle moved to F.Fab because it now touches C29.2 – J2 pin 1 is marked "+") |
| Angles | 230 segments, 0 % off-45° |
| P↔S copper (`gen/iso_check.py`) | F.Cu 4.28, In1 3.00, In2 3.00, B.Cu 3.00 mm |
| Holes: nearest copper from each centre | 6.50 mm at H1–H4 → Ø7 washer to copper 3.00 mm |
| T1 core outline ↔ secondary copper | **2.65 mm** (accepted, see below) |
| No-net metal (clamp tabs, holes) ↔ secondary | ≥ 4.90 mm |

## 0. Schematic change: T1 SGND on pin 8

- Nets re-imported: T1.8 = SGND, T1.12 = NC (`unconnected-(T1-NC-Pad12)`), SEC stays on pin 7.
- The F.Cu SGND pour (C21–C24 → T1) ends at y 28.9: it takes pin 8 and leaves pad 12 bare (no copper attached; the
  planes keep their normal clearance around it; it is ≥ 3 mm from all primary copper like every secondary pad).
- **Secondary hot loop** (`gen/metrics.py`, pad centres): pin 7 → D3 → C21 → pin 8 **39 mm²** (was 78 mm² to pin 12),
  path 25 mm; through C24 97 mm² (was 136). Primary loop through C37: 73 mm² (unchanged placement).

## 1. P1-2: net-class clearances enforced

- `pcb.kicad_dru`: the unconditional `JLC min clearance 0.09 mm` rule is gone (it overrode every net class). The
  0.09 mm JLC floor is now the Board Setup minimum clearance (`gen/netclasses.py`). The Default class (only no-net
  items: T1 clamp tabs, holes) has 0.2 mm.
- **Note for the KiCad helper templates:** the JLC 4-layer rule template the design rules started from (part of the
  author's KiCad workflow, not in this repository) carries the same unconditional rule; it should get the same fix.
- Local fixes: OVP_REF B.Cu run moved to y 37.5 (0.42 mm to the R30 VOUT via); CS R9.2 → U1.5 jog starts 0.2 mm
  further right (0.29 mm to U1.6 COMP). Everything else re-filled cleanly.
- Measured after the refill: T1 clamp tabs ↔ PGND pours 0.30 mm (In1, B.Cu); VOUT vias ↔ SGND planes 0.30 mm;
  SGND vias ↔ In2 VO1 0.30 mm; VCC via ↔ VIN pour 0.30 mm.

## 2. P1-1: Ø13 mm hole keep-outs (H1–H4, all layers, no copper, no vias)

- `copper.py` HOLE_KEEPOUT_R 6.5 (the rule-area polygon circumscribes the circle); `pours.py` uses the same radius.
- Moves to clear the keep-outs: C29 +1.8 mm (to y 16.65), J2 +1.35, D7 +1.4, C27 / C28 +1.2, C30 +0.5, R21 +0.7,
  D8 +0.65, TP5 → (2.75, 40.9), TP6 → (6.0, 41.05), TP2 → (77.0, 50.3); the CLAMP B.Cu bus corner at H2 is now a
  45° cut from (77.6, 7.2). The stage-1 SGND stubs / vias of C29, C27, C28, D7 were replaced by automatic plane vias.
- Silk on the bottom: "M3 HOLES / WASHER MAX 7 mm" near H4. README: metal or nylon hardware are both fine; the 48 V
  (PSE) side stays isolated from the chassis (IEEE 802.3 §33.4.1).

## 3. P2-1: L1.2 → VIN

- The L1.2 F.Cu island now runs down to the H4 keep-out (rect 84.8–87.6 × 35.75–42.6, clipped) with **8 × 0.6/0.3
  vias** (85.0–87.1 × 40.05 / 41.05) into the In2 VIN plane (was 2). There is no B.Cu VIN copper there.

## 4. P2-2: T1 core

- The T1 footprint (`gen/fp_gen.py`) now carries the RM10 core outline on F.Fab, taken from TDK's hole-pattern
  drawing: ±14.26 along the clamp axis, widest ±10.07 at y ±7.0, waist ±6.82. It lies inside the T1 courtyard
  (±17.8 × ±15.3).
- **Core ↔ secondary copper = 2.65 mm** (core corner at x 35.78 ↔ T1 pins 8–11 pads, x 33.18). Accepted: the core is
  primary by design; TDK insulating washer 2 B65814B2005X000 under the bottom core half plus Kapton on the
  secondary-facing faces (folded under), included in the hipot (PLAN §4 / §10). Pulling the planes back would not
  help: the minimum is set by the pin pads.

| Isolation item | Value |
|---|---|
| P↔S copper, F.Cu / In1 / In2 / B.Cu | 4.28 / 3.00 / 3.00 / 3.00 mm |
| T1 core (primary) ↔ secondary copper | 2.65 mm, accepted with washer + Kapton |
| Ø7 washer at any M3 hole ↔ copper | 3.00 mm |

## 5. P3 items

- SW thermal vias at x 69.45 deleted (no In1 slot in the R7.2 → cap return); Q1 keeps 6 SW vias at x 63.75 and the
  35 mm² B.Cu patch.
- U1 EP: 3rd via at the EP centre (68.25, 44.85).
- J1 "−" on F.Silk is now horizontal (the footprint text rotated with the part and printed as "|").
- SW stub to the DNP R6: kept (R6 may be fitted at bring-up).

## 6. C29 land (Lelon VKME 10 × 16.5)

Lelon catalog 2026 (reflow section, "Recommended land pattern and size", φ10): G 4.0 (gap), Y 4.0 (pad length),
X 2.5 (pad width); base plate for 10 × 16.5: A = B = 10.3 mm. KiCad CP_Elec_10x10.5: gap 4.0, width 2.5, pad length
4.4 (0.4 mm longer toe), same 10.3 mm base. **The land is correct; footprint unchanged.** (The courtyard / 3D body
is for 10.5 mm height; the can is 16.5 mm tall.)

## Scratch

`pcb/scratch/l3/` (Lelon catalog + RM10 text, copies of the scripts before the fixes in `orig/`) can be deleted, as
can `pcb/scratch/l2/` (see the stage-2 list).
