# 48V_Supply: independent PCB layout review (rev A, stage 2)

Date: 2026-11-26. Board `pcb/pcb.kicad_pcb`: 88 × 52 mm, 4 layers (JLC04161H-7628: 1 oz F/B, 0.5 oz In1/In2), 91 JLC-placed parts on the top side plus hand-fit T1, J1, J2, C18, C19.
It was checked against PLAN.md rev 2 (§6, §7, §10), calc/CALCULATIONS.md, pcb/SCHEMATIC_NOTES.md, pcb/LAYOUT_NOTES.md (stages 1 and 2), pcb.kicad_dru and pcb/jlcpcb/.

**Method** (read-only; the board, schematic and scripts were not changed):
- I copied the board, `.kicad_pro` and `.kicad_dru` to `review_scratch/layout/` and ran the skill's `extract.py` and `checks.py`.
- I wrote my own pcbnew scripts:
  - `ana1.py`: P↔S copper distance per layer, mounting holes, T1 core and clamp tabs, pad gaps of the barrier parts;
  - `ana3.py`: hole keep-out impact, via inventory;
  - `dump.py` + `plot.py`: net-coloured copper per layer.
- I ran DRC three ways:
  - as shipped, with schematic parity;
  - with the unconditional "JLC min clearance" rule removed;
  - the same, with a zone refill.
- I checked angles, BOM/CPL against the board, and pin-1 positions against the README rotation table.
- I compared T1 with the TDK RM10 datasheet: hole pattern, core outline, accessories.

**Pictures** (`review_scratch/layout/`):
- `full_F.Cu.png`, `full_In1.Cu.png`, `full_In2.Cu.png`, `full_B.Cu.png`: whole board, one colour per net. The yellow band is the 3 mm strip and the dotted boxes are courtyards.
- `pri_F.png`, `sec_F.png`, `ctl_F.png`, `fb_F.png`: zooms with pad and net labels.
- `img/*.png`: kicad-cli renders.
- `ds/holes.png`, `ds/rm10-0{3,6,7}.png`: TDK drawings.

Coordinates are board mm from the top-left corner (KiCad coordinates minus 100/100).

## Verdict

**The layout is good, and close to orderable.**
- Placement follows the plan: T1 in the middle, compact cells, every critical sense and gate net short on F.Cu over an unbroken ground plane, and 0 % off-angle tracks.
- DRC as shipped: 0 errors, 0 unconnected, 0 parity issues.
- Isolation copper meets 3.00 mm on every layer, and 4.28 mm on F.Cu.

**Two P1 items must be dealt with before ordering. Both are cheap.**
1. **Metal mounting hardware would bridge the barrier.** Washers and standoffs come within about 0.3 mm (under solder mask) of SGND at H1/H3 and of PGND at H2/H4. Fix with nylon hardware, plus a silk note.
2. **The net-class clearances never took effect.**
   - The unconditional custom rule `JLC min clearance 0.09 mm` overrides every net-class clearance.
   - As a result, zone fills sit 0.09 mm from 48 V tracks and vias. The 0.3 mm in the notes is not on the board.
   - Removing the rule and refilling leaves only 2 small violations and 0 unconnected items, so the fix is quick.

**Two P2 items:**
- L1's output reaches VIN only through 2 vias into the 0.5 oz In2 plane.
- The T1 core (treated as primary) is 2.6 mm from secondary copper, not 3 mm.

---

## P1: fix before ordering

### P1-1 Mounting holes H1–H4: metal hardware bridges primary to secondary through the chassis (layout author's open issue 1)

**Now** (`ana1.py`: nearest copper, measured from the hole centre; hole Ø3.2 NPTH; keep-out Ø7.6):

| Hole | Side | B.Cu | In1 | In2 | F.Cu |
|---|---|---|---|---|---|
| H1 (3.8, 3.8) | secondary | SGND r 3.78 | SGND 3.78 | VOUT 3.78 | VOUT 4.40 |
| H3 (3.8, 48.2) | secondary | SGND 3.78 | SGND 3.78 | VOUT 3.78 | SGND 5.32 |
| H2 (84.2, 3.8) | primary | PGND 3.78 | PGND 3.78 | VIN 3.78 | PGND 5.90 |
| H4 (84.2, 48.2) | primary | PGND 3.78 | PGND 3.78 | VIN 3.78 | PGND 5.69 |

**Problem:**
- Typical M3 hardware sits closer to the copper than the barrier allows:

  | Hardware | Radius | Gap to B.Cu copper at r 3.78 |
  |---|---|---|
  | DIN 125 washer, Ø7.0 | 3.50 | 0.28 mm |
  | Hex standoff (5.5 AF, 6.35 across corners) | 3.18 | 0.60 mm |
  | Top: Ø7 washer to H1 VOUT on F.Cu | — | 0.9 mm |

- Solder mask does not count as insulation, and a washer can scratch through it.
- With metal screws into a metal chassis at all four holes, primary to secondary through the chassis is about 0.3 + 0.3 mm. That fails the 1500 VAC hipot (§10.7) and the 3 mm rule.
- There is also a second requirement. IEEE 802.3 §33.4.1 requires the PSE's PI to be isolated from frame ground. If the chassis is earth and the 24 V input is earth-referenced, then **H1/H3 (48 V side) must be isolated from the chassis even if H2/H4 are metal.**

**Change (recommended, no copper change):**
- Specify **nylon (PA66) M3 screws and nylon hex standoffs (≥ 5 mm) at all four holes**, or at least at H1/H3.
- Add a silk text "M3 NYLON" beside H1 and H3 (F and B; there is free space at (8, 2) and (8, 50)), and a line in `jlcpcb/README.md` and PLAN §10.
- With ≥ 5 mm nylon standoffs, the board-to-chassis air gap is ≥ 5 mm on both sides.

**Alternative, if metal hardware is a must** (copper change):
- Enlarge the copper keep-out of the holes that must isolate to **Ø13 mm** (washer r 3.5 + 3.0 mm). Use Ø11.5 with no washer.
- What `ana3.py` shows this would remove:
  - H1: 44 mm² SGND on In1 and B.Cu, 41 mm² VOUT on In2, 12.5 mm² VOUT on F.Cu. **C29.1 (VOUT) pad intrudes**, so move C29 down about 1.5 mm.
  - H3: same plane loss; TP6 moves.
  - H2/H4: about 40 mm² PGND/VIN per layer. Only the J1 support hole and the corner of the CLAMP B.Cu bus are inside.
- Cost: a C29/TP6 shift and refilled planes. There is no effect on the hot loops.

### P1-2 Net-class clearances are overridden by the "JLC min clearance" rule: zone fills sit 0.09 mm from other nets, including 48 V

**Now:**
- `pcb.kicad_dru` line 7: `(rule "JLC min clearance" (constraint clearance (min 0.09mm)))` has no condition. In KiCad any matching custom rule takes precedence over the net-class (implicit) clearance. So for every pair of nets the clearance is 0.09 mm, except where the later SW/SEC (0.4) and ISOLATION (3.0) rules match.
- The zone filler and DRC both used 0.09 mm. The as-shipped DRC is clean only because of that.

**Evidence** (`review_scratch/layout/nc/`): the same board with only that rule deleted gives **499 clearance violations**. Typical items:

| Item | Gap now | Class value |
|---|---|---|
| VOUT vias (e.g. (6.9, 30.7), (10.0, 9.0), (14.2, 48.26)) ↔ In1/B.Cu SGND planes | 0.0905 | 0.3 (S_PWR) |
| SGND vias (31.68, 5.58), (28.35, 15.35) ↔ In2 VO1 plane | 0.0905 | 0.3 |
| VCC via (72.55, 42.45) ↔ F.Cu VIN pour | 0.0905 | 0.3 |
| Q2_G track (74.7, 22.7) ↔ F.Cu PGND pour | 0.0905 | 0.2 |
| VCC B.Cu track ↔ PGND pour | 0.0905 | 0.2 |
| T1 MP clamp-tab pad (45.85, 6.43 / 34.37) ↔ B.Cu PGND pour | 0.09 | 0.2 |
| COMP track (61.25, 43.35) ↔ C1 VIN pad | 0.25 | 0.3 |

**Problem:**
- The notes and PLAN §7 promise 0.3 mm on P_PWR/S_PWR. On the board, 48–56 V copper (VOUT/VO1, with transients up to the SMBJ51A clamp) is 0.09 mm from SGND.
- That is below IPC-2221 B1 (internal, 51–100 V: 0.1 mm) and B4 (external, coated: 0.13 mm).
- It also leaves no fabrication margin at JLC's 0.09 mm limit, and the clamp tabs sit 0.09 mm from PGND, so a solder bridge is likely.

**Change:**
1. Delete that rule. Put 0.09 mm in Board Setup → Constraints → Minimum clearance instead: a board minimum is a floor and does not override net classes.
2. Refill and run DRC. I did this on a copy (`review_scratch/layout/nc2/`):
   - **0 unconnected**;
   - plane loss only 2–4 % (In2 VIN −96 mm², B.Cu SGND −61 mm²);
   - **2 violations** left:

     | Violation | Gap | Fix |
     |---|---|---|
     | OVP_REF B.Cu track (26.0, 37.3) ↔ VOUT via (19.95, 36.75) | 0.225 mm | move the via 0.1 mm, or route the track 0.1 mm lower |
     | CS track R9.2 → U1.5 ↔ U1 pin 6 COMP pad (67.0, 43.9) | 0.173 mm | add a rule `P_SIG` 0.15 mm in the U1 courtyard, or start the 45° jog 0.1 mm further left |

3. Apply the same change in `gen/` (wherever the `.kicad_dru` is written) so that `make_stage2.sh` keeps it. Re-export `jlcpcb/`.

---

## P2: should fix

### P2-1 L1 → VIN: the whole input current goes through 2 vias into the 0.5 oz In2 plane

**Now:**
- L1.2 (VIN) at (86.2, 37.7) sits on a 14.7 mm² F.Cu island (84.8–87.6 × 35.75–41.2).
- Its only connection to VIN is **2 × 0.6/0.3 vias** at (85.4, 40.5) and (86.6, 40.5), into In2.
- The input caps' F.Cu VIN pour (58.3–66.5 × 0.9–28.2) is reached only through In2 (15 µm).
- `checks.py`: "L1.2 vias within 2 mm: 0".

**Problem:**
- The current is 3.84 A DC at 20.4 V / 72 W, and about 4.4 A just below current limit, so each via carries about 1.9–2.2 A.
- At the via edge, the In2 current density is equivalent to a 1.9 mm-wide 0.5 oz inner trace carrying 1.9 A. IPC-2221 (internal) gives a rise of about 30 K for that *(verify)*.
- It is a needless hot spot right next to L1 (a 3 mm tall part) and the 85 °C board.
- Everything else in the input chain is generously sized: VIN_RAW is 3.1 mm on F and B, VIN_P 1.7–2.75 mm.

**Change:**
- Extend the L1.2 island down to y 42.5. The H4 keep-out starts at y 44.4.
- Put **8 × 0.6/0.3 vias** in it: 2 rows of 4 at a 1.2 mm pitch, y 40.3 / 41.5, x 85.0–88 minus the edge rule. On In2 this is the VIN plane, so the vias tie in directly.
- Check that In2 is not cut between there and the C3–C37 VIN vias; it is solid in `full_In2.Cu.png`.

### P2-2 T1 core edge (primary by design) is 2.6 mm from secondary copper; it sits directly on the board; the rule was relaxed to 2.0 mm

**Now:**
- TDK RM10 core: 28.5 × 24.7 mm across the flats. Hole-pattern outline: ±10.1 mm toward the pin rows at y ±6.9, ±14.2 along the clamp axis (`ds/holes.png`, `ds/p3-03.png`).
- With T1 at (45.85, 20.4), the core edge is at x 35.75, i.e. 0.43 mm inside the 3 mm strip. Secondary copper (pins 8–11 pads and the SGND pour) ends at x 33.18.
- **Core ↔ S copper = 2.61 mm** at (35.75, 27.3), next to pin 11.
- The bottom core half rests on the board. TDK sells "insulating washer 2 **for double-clad PCBs**", B65814B2005X000: 0.25 mm polycarbonate, 24.9 / 21.5 mm.
- Under the core outline on F.Cu there is only PGND (stitching vias, 3.5 mm²) and the MP pads. That is fine, since the core is treated as primary.
- `pcb.kicad_dru` rule "no-net mechanical … 2.0 mm" covers only the MP pads, not the core body.

**Problem:**
- 2.6 mm is below the project's 3 mm clearance/creepage rule, and the DRC cannot see it.
- PLAN §4 already demands Kapton on the secondary-facing core sides. Nothing covers the core's bottom face where it touches the board.
- Electrically, 2.6 mm of air passes a 1500 VAC hipot with margin. So this is a margin and documentation issue, not a functional one.

**Change** (the layout cannot move the secondary pins):
- Fit the TDK insulating washer 2 under the bottom core half. Order it from Mouser with the core; *check stock*.
- Wrap Kapton on both core halves' secondary-facing faces, folded about 2 mm under the bottom edge.
- Include both in the T1 hipot (§10.1) and the board hipot (§10.7).
- Add the core outline (octagon above, ±10.1 / ±14.2) to T1's F.Fab/courtyard, so the 2.6 mm is visible in future edits.
- Record the accepted value in LAYOUT_NOTES "Isolation verification". The notes currently list only copper and the MP pads.

---

## P3: minor, clean-up, bench checks

1. **Hot-loop geometry is set by T1's pin assignment** (measured, pad centre to pad centre):

   | Loop | Area | Notes |
   |---|---|---|
   | Primary, through C37 | 83 mm² | calc §4 assumed about 100 mm², so the estimate holds |
   | Primary, through C3 | 240 mm² | |
   | Secondary, pin 7 → D3 → C21 → pin 12 | 73 mm² | |

   - VIN (pins 5/6) and SW (pins 1/2) are 12.7–20 mm apart in the pin row, and SEC (7) and SGND (12) are 20 mm apart.
   - Optional, cheap only now, before the winding jig is used: put **SGND on pin 8** instead of 12. The secondary loop then falls to about 33 mm². The SGND pour already reaches pin 8.
   - VIN on pins 3/4 would only take the primary loop from 83 to 62 mm². Not worth a re-place.
   - Either change edits `power.kicad_sch`, the winding diagram and `copper.py`.
2. **In1 slot from the SW vias in the return path.**
   - 3 × 0.45 SW vias at (69.45, 30.8 / 31.6 / 32.4) get 0.4 mm SW antipads, which merge into a 1.25 × 2.9 mm slot in the In1 PGND.
   - It sits exactly between the R7.2 return vias (70.5–71.6, 35–39) and the cap PGND vias (67.6–70.2, 6–25).
   - The 6 vias at x 63.75 are clear of the path. Delete the 3 at x 69.45: Q1 keeps 6 thermal vias and the 35 mm² B.Cu patch.
3. **VCC decoupling** (open issue 2):
   - C14 is 3.6 mm of 0.25 mm track from U1.2. Its ground goes C14.2 → strap → C13.2 → EP, a loop of about 8 mm² over In1, so about 3–4 nH *(verify)*.
   - The pin order (BIAS 1, VCC 2, GATE 3, GND 4) leaves no better spot without moving BIAS. Accept it.
   - Bench check: VCC at U1.2 with a short ground spring during Q1 turn-on. Expect dips under 1 V; VCC UVLO has margin.
4. **U1 EP vias:**
   - There are 2 × 0.45/0.2 vias in a 1 × 2.65 mm EP. They carry the gate-drive return and the analog ground tap to In1.
   - Adding a third via, at the EP centre (68.25, 44.85), lowers the inductance. With "tented" ordered, the EP vias are not actually tented (the pad's mask opening exposes them): expect slight wicking, which is acceptable at < 0.3 W.
   - The Kelvin arrangement itself is right (see "verified").
5. **Y-cap C19** is at (29.7–39.7, 49.6), below the optos and about 15 mm from the T1 body. Swapping C19 and the U4/U5 pair (C19 directly under T1 at y ≈ 37) would shorten the CM return. Low priority: both Y caps tie into solid planes.
6. **Q1 thermal:**
   - The SW copper is 74 mm² F + 35 mm² B. Calc §8 uses θ_local 15 K/W; with the In1 plane 0.21 mm below, expect 25–35 K/W *(verify)*.
   - That gives Tj ≈ 40 + 44 + 35 ≈ 120 °C at a 40 °C ambient: still within 150 °C.
   - D3: 173 mm² F + 82 mm² B VO1 plus 448 mm² In2, close to the "4 cm²" assumption. Measure both in bench step §10.5.
7. **J1 "−" mark on F.Silk** comes from the rotated footprint. It prints as a vertical bar ("|") at (74.6, 20), which can be read as "1". Add a horizontal "−" text; B.Silk already has a correct one at (77.4, 17).
8. **T1 pin 1:**
   - TDK's former plan view shows pin 1 top-right, but its hole pattern ("view in mounting direction") shows bottom-right. The footprint follows the hole pattern, which is correct for a top view.
   - Wind to the board map (VIN/SW on the x = +13.97 row, pin 1 = square pad next to Q1), not to the moulded mark. Note this in the winding diagram.
9. **C29 land:** CP_Elec_10x10.5 is used for a Lelon VKME 10 × 16.5 can. Confirm the land against Lelon's drawing for the 10 × 16.5 base plate (not seen in this review).
10. The DNP R6 SW stub adds about 8 mm² of SW copper, 2.2 mm from C17 (COMP). It is fine while R6 is useful at bring-up; remove it in rev B if R6 is never fitted.
11. **CPL preview:**
    - Every row of the README rotation table matches the footprint geometry: pad-1 positions and polarity checked; all origins are at the body centre.
    - Rows most often wrong in JLC's preview: Q2 SOIC-8 (often 90°/270°), the six SOT-23s (often 180°), U1 WSON, Q1 TDSON, D3 TO-277A, and the CP polarity of C1/C25/C26/C29.
12. The `lib_footprint_mismatch` warning on D6 is cosmetic, as noted.

---

## Decisions for you

1. **Chassis:**
   - Is the enclosure metal? Is the 24 V input earth-referenced?
   - **Recommendation:** nylon M3 hardware at all four holes, with no copper change. Choose the Ø13 keep-outs (P1-1 alternative) only if metal screws are mandatory.
2. **Core clearance 2.6 mm:** accept it with TDK washer 2 + Kapton + hipot (recommended), rather than redesigning around a different former.
3. **T1 pin map:** optionally SGND to pin 8 (P3-1) before the first transformer is wound. Otherwise keep it.

## Order of work

1. P1-2: fix the `.kicad_dru` in the generator; no placement change.
2. P2-1: extend the L1.2 island and add the vias.
3. P3-2: delete the 3 SW vias at x 69.45.
4. P3-7, P1-1: silk "−" and "M3 NYLON" notes. If P1-1's alternative is chosen, first move C29/TP6 and enlarge the keep-outs.
5. Refill, then run DRC with parity. Expect 0 errors after the two local fixes in P1-2.
6. Re-export `jlcpcb/`, update LAYOUT_NOTES (isolation table plus core 2.6 mm) and README (hardware, washer 2).

---

## Verified correct

- **DRC as shipped** (`kcli pcb drc --severity-all --schematic-parity --all-track-errors` on `pcb/pcb.kicad_pcb`): 0 errors, 0 unconnected, 0 parity issues, 1 cosmetic warning. The board file was unchanged (md5 checked before and after).
- **Isolation copper** (`ana1.py`, exact polygons incl. zone fills):

  | Layer | Min P↔S |
  |---|---|
  | F.Cu | 4.28 mm |
  | In1 | 3.00 mm |
  | In2 | 3.00 mm |
  | B.Cu | 3.00 mm |

  - The strip x 33.18–36.18 is copper- and via-free on all layers.
  - Only T1, U4, U5, C18 and C19 cross it.
- **Pad-to-pad gaps of the parts that cross the barrier:**

  | Part | Gap |
  |---|---|
  | U4/U5 SMDIP-4 W9.53 (LED pins x 29.94, transistor pins x 39.47) | 7.53 mm |
  | C18/C19 (P10, Ø2.0 pads) | 8.0 mm |
  | T1 rows | 25.3 mm |

  - The LTV-817S is rated 5 kVrms and the Y2 film caps are 300 VAC Y2 parts. Both sides of every barrier part are on the correct side.
- **Silk across the barrier** ("1500 VAC" under T1, dashed lines, "ISOLATION 1500 VAC" on B) is non-conductive and fine. No reference designators are on silk (checked by script). Labels: 24V IN +/−, 48V OUT +/−, VIN/GND/COMP/SS/VOUT/SGND test points, pin-1 marks. Text is ≥ 1.0 mm / 0.15 mm.
- **T1 footprint vs TDK B65814C1512T001:**
  - pins ±13.97 / 3.81-3.81-5.08-3.81-3.81;
  - Ø1.6 holes (TDK Ø1.6 + 0.15) and Ø2.6 pads;
  - clamp tabs at (0, ±13.97) with Ø1.4 holes (TDK Ø1.3 + 0.1), no net;
  - top-view pin numbering matches the "view in mounting direction" hole pattern.
- **Height:** RM10 core set 18.7 mm + clamp, about 20 mm; C29 16.5 mm; C18/C19 9 mm. All ≤ 30 mm.
- **Other footprints:**
  - D3 TO-277A: pads 1/2 = SEC (anodes, facing T1.7), pad 3 tab = VO1.
  - Q1 TDSON: pad 5/slug = SW, 1–3 CSP, 4 GATE_Q.
  - J1.2 = VIN_RAW at the "+" mark; J2.1 = VOUT.
  - CJ431 pads 1 REF / 2 K / 3 A.
- **Hot loop 1:**
  - The caps column is 4.8 mm from T1 pins 5/6.
  - Q1's drain is on the pin 1/2 SW pour.
  - R7 is directly under the sources, with 5 × 0.6 PGND vias at R7.2.
  - The return runs on unbroken In1 PGND (0.21 mm below) to 0.45/0.6 vias between every cap PGND pad.
  - SW copper is F.Cu 74 mm² + B.Cu 35 mm² only. It is over PGND, nowhere near secondary copper (the CM path is T1 Cps, as calculated).
  - The clamp D2 → C10 is compact (D2 at 73.05/31.6, C10 at 78.35/31.6). The long CLAMP B.Cu bus to R2–R5 carries only the DC bleed.
- **Hot loop 2:**
  - D3's anodes are 4.8 mm from pin 7; C21–C24 are directly under D3 with SGND pads toward the pins.
  - The SGND F.Cu pour runs to pin 12, with solid In1 SGND beneath it.
  - The snubber (R19, R20, C20) is above D3, about 45 mm² of loop.
- **Kelvin sense:**
  - CS is taken from the inner edge of R7.1 (load current enters from the Q1 side) to R9.1.
  - R9.2 → U1.5 is 1.8 mm, with C12 at R9.2.
  - U1 GND = EP → 2 vias → In1. The In1 path from R7.2 to U1 carries no hot-loop current (the return leaves R7.2 northwards).
  - Gate loop 8.8 mm (Q1.4 → R8/D6 → U1.3), 0.3–0.4 mm wide, all F.Cu over In1.
- **Sensitive routing:**
  - COMP (36 mm, F.Cu, 0 vias), ≥ 2.35 mm from SW. C17 is at U1.
  - UVLO (52 mm) with C16 at U1.12 (2 mm); nearest SW 8.6 mm.
  - RT/SS/DITH parts directly under the pin row.
  - FB_REF 8.8 mm, all F.Cu.
  - The 25 mm VO1 → R26 B.Cu run is harmless: it is the low-impedance end of the divider (VO1 bank); the high-impedance REF node is short, and the secondary signal area is ≥ 15 mm from SEC/SNB_S.
- **Current paths:**
  - J1 → F1 → Q2 → L1: 3.1 / 2.15–3.3 / 2.75 → 1.7 mm on 1 oz (VIN_RAW on F + B with 3 vias). The exception is the L1.2 via bottleneck (P2-1).
  - R7 PGND: 5 × 0.6 vias. CSP: 12 + 13 mm² with 5 vias.
  - Output VOUT pour to J2; J2.2 SGND through B.Cu/In1 spokes (1.5 A).
- **Manufacturing:**
  - 0 % off-angle segments (230 segments, 507 mm).
  - Vias ≥ 0.45/0.2 (no surcharge); hole and inner-PTH rules present.
  - The only via-in-pad on assembled parts is the U1 EP (TP1/TP2 carry no part).
- **BOM/CPL** (`pcb_BOM_JLC.csv`, `pcb_CPL_JLC.csv`):
  - exactly the 91 fitted JLC parts (DNP R6/C11/R12 and all hand-fit parts excluded);
  - every CPL X/Y/rotation equals the board;
  - every LCSC number present;
  - README pin-1 table consistent with the footprints.
- **The calc's hot-loop estimate** (§4: 25 × 4 mm over In1, 4.65 nH) is consistent with the measured 83 mm² for the nearest cap.
