# 48V_Supply rev A: JLCPCB order files

Generated 2026-11-26 (after the layout-review fixes, LAYOUT_NOTES.md "Review fixes") by `gen/make_stage2.sh` (`EXPORT=1`) with `tools/kicad/scripts/export_jlcpcb.sh` from
`pcb.kicad_pcb` and the schematic. Re-run after every board or schematic change: the export reads the saved files.
DRC at export: 0 errors, 0 unconnected, 0 schematic-parity issues, with the net-class clearances really enforced
(no unconditional custom clearance rule any more). 2 cosmetic `lib_footprint_mismatch` warnings (D6, J2 silk trims).

## Files

| File | Use |
|---|---|
| `pcb_jlcpcb_gerbers.zip` | upload as the PCB: F/In1/In2/B copper, F/B mask, F/B paste, F/B silk, Edge.Cuts, PTH + NPTH drill (13 files) |
| `gerbers/` | the same files unzipped (for a Gerber viewer check) |
| `pcb_BOM_JLC.csv` | assembly BOM: 59 lines, 91 parts, all with LCSC numbers |
| `pcb_CPL_JLC.csv` | pick-and-place: 91 parts, all top side; KiCad rotations (check the preview, table below) |

## PCB order settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Stack-up | **JLC04161H-7628** (F.Cu / 0.2104 prepreg / In1 / 1.065 core / In2 / 0.2104 prepreg / B.Cu) |
| Thickness | 1.6 mm |
| Copper | 1 oz outer, 0.5 oz inner |
| Size | 88 × 52 mm, 2 mm corner radius, 4 × M3 holes |
| Material / Tg | FR-4, standard Tg is fine |
| Surface finish | **ENIG** (chosen). The finest pitch is 0.5 mm (U1 WSON-12), so lead-free HASL would also work, but ENIG gives flat pads for the WSON, its exposed pad and the TDSON / TO-277A power pads. If ENIG costs too much, LeadFree HASL is the fallback. |
| Mask / silk | green / white (any colour; black/white mask needs a 0.13 mm mask web) |
| Via covering | **Tented** (default, no extra cost). See "Via handling". |
| Min track / space | 0.15 / 0.15 mm used (0.1 board minimum, nothing below 0.15 on the board) |
| Min via | 0.45 / 0.2 mm (no surcharge); power vias 0.6 / 0.3 |
| Order number | "Remove mark" (or let JLC place it; there is no reserved spot) |

### Via handling (U1 exposed pad)

- The only vias inside pads of JLC-placed parts are the **3 × 0.45 / 0.2 mm vias in the U1 exposed pad** (PGND to In1).
  The test pads TP1 / TP2 also carry a via, but they get no part and no paste.
- **Recommendation: tented (default, free).** Three 0.2 mm holes under a 1 × 2.65 mm EP wick only a little solder
  (the EP's own mask opening exposes them on top; the bottom side is tented, so solder cannot run through). The LM51561 dissipates well under 0.3 W, and its EP is mainly the
  ground connection, so a few voids do not matter.
- The alternative is "Epoxy Filled & Capped" (POFV, via-in-pad process). It gives a flat EP, but on 4-layer boards it
  is an extra charge for the whole board (check the quote; usually tens of dollars for 5 boards). Not needed here.
- No vias were placed in the pads of D3, Q1, R2–R7, D11 or any other assembled part (thermal vias sit beside the pads).

## Assembly settings

| Setting | Value |
|---|---|
| Type | Economic, **top side only** (all 91 placed parts are on the top) |
| Tooling holes / edge rails | added by JLC (Economic) |
| Parts | 29 extended types loaded (about $89 loading fee), see SCHEMATIC_NOTES.md |

**Hand-fit (not in BOM / CPL, solder yourself):**

| Ref | Part | Note |
|---|---|---|
| T1 | RM10 flyback transformer (custom, hand-wound) + insulating washer B65814B2005X000 + Kapton | THT, pin 1 = square pad, bottom right (primary row at the right); SGND on pin 8 |
| J1 | XT30PW-M | THT, "+" = upper pin (VIN_RAW), "−" = lower pin (PGND); polarity printed on both sides (top "−" now horizontal) |
| J2 | JST VH B2P-VH | THT, pin 1 = "+" (48 V), pin 2 = "−" (SGND) |
| C18, C19 | 1 nF Y2 film caps (box 13 × 4 mm, P 10) | THT, across the isolation gap |
| TP1–TP6 | test pads | no part |
| H1–H4 | M3 holes | see "Mounting hardware" below |

**Not fitted (DNP, on the board, excluded from BOM / CPL):** R6, C11 (drain RC snubber), R12 (DITHOFF to VCC).

## Mounting hardware

- Each M3 hole has a **Ø13 mm copper keep-out on all four layers** (no copper, no vias). A washer or standoff up to
  **Ø7 mm** stays ≥ 3.0 mm from any copper on both sides (measured: nearest copper 6.50 mm from every hole centre).
  The bottom silk says "M3 HOLES / WASHER MAX 7 mm".
- **Metal or nylon hardware are both OK**, also with a metal chassis screwed at all four holes: the chassis cannot
  bridge primary to secondary, and the 48 V output (PoE PSE side) stays isolated from frame ground as IEEE 802.3
  §33.4.1 requires.

## Hand assembly of T1

- The RM10 core edge (primary by design) is 2.65 mm from the secondary pin pads (below the 3 mm rule; accepted).
  Fit the **TDK insulating washer B65814B2005X000** (0.25 mm polycarbonate, "for double-clad PCBs") under the bottom
  core half, and wrap **Kapton** on both core halves' secondary-facing faces, folded about 2 mm under the bottom
  edge. If the washer is not in stock, use two layers of Kapton under the bottom core instead.
- T1 pin map (rev A after the review): primary 6/5 = VIN, 2/1 = SW; secondary **7 = SEC, 8 = SGND**; 3, 4, 9, 10, 11,
  **12 = not connected** (pad 12 has no copper attached). Wind to the board map (pin 1 = square pad next to Q1).
- Include the washer and Kapton in the T1 hipot and the board hipot (PLAN §10).

## Rotation check in JLC's preview

The CPL carries KiCad's rotations. JLC's library footprints can be 90° or 180° off for some packages, so compare
every row below with the preview and rotate there if needed. "Pin 1 at" is the top-view position of pin 1 relative to
the part centre on this board (top of the board = the edge with R2–R5).

| Ref | Package | KiCad rot | Check in the preview |
|---|---|---|---|
| U1 | WSON-12 3 × 2 | −90 | pin 1 (BIAS) at the **top-right** corner of the chip, next to C13; EP lengthwise left-right |
| Q1 | PG-TDSON-8 (SuperSO8) | 90 | drain slug (pins 5–8) **up** toward T1; pins 1–3 (source) and 4 (gate) on the **bottom** edge, gate bottom-right |
| Q2 | SOIC-8 | 180 | pin 1 **bottom-right** (source pins 1–3 on the right column, drain 5–8 left) |
| Q3 | SOT-23 | 180 | pin 1 (B) **bottom-right**, single pin 3 (C) on the left |
| Q4 | SOT-23 | 0 | pin 1 **top-left**, pin 3 on the right |
| Q5 | SOT-23 | −90 | pin 1 **top-right**, pin 3 at the bottom |
| U6 | SOT-23 (CJ431) | 90 | pin 1 (REF) **bottom-left**, pin 3 (A) at the top |
| U7 | SOT-23 (CJ431) | −90 | pin 1 (REF) **top-right**, pin 3 (A) at the bottom |
| D10 | SOT-23 (BAT54S) | −90 | pin 1 **top-right**, pin 3 at the bottom |
| U4, U5 | SMDIP-4 (LTV-817S) | 0 | pin 1 (LED anode) **top-left**, LED pins on the left (secondary) side |
| D3 | TO-277A | −90 | the big tab (cathode, VO1) on the **left**, the two small anode leads on the right toward T1 |
| D1 | SMB | 90 | cathode band **down** (toward L1 / VIN_P) |
| D7, D11 | SMB | −90 | cathode band **up** |
| D2 | SMA | 180 | cathode band **right** (toward C10) |
| D4, D6 | SOD-323 | 90 | cathode band **down** |
| D5, D9 | SOD-123 | 0 | cathode band **left** |
| D8 | LED 0805 | 90 | cathode (pad 1, SGND) **down** |
| C1 | CP 10 × 10 | 0 | "+" on the **left** |
| C25, C26 | CP 8 × 10 | 180 | "+" on the **right** |
| C29 | CP 10 × 10.5 land (Lelon VKME 10 × 16.5 can, land checked: OK) | −90 | "+" at the **top** |
| F1 | JFC2410 fuse | −90 | not polarised; long axis vertical |

Typical JLC corrections seen before: SOT-23 and SOIC parts sometimes show 180° off, WSON/QFN 90° or 270°. Trust the
pin-1 positions in this table, not a rule of thumb.
