# Low-profile, hand-wound flyback core set (Mouser-sourced)

Date: 2026-11-25. Applies to the isolated 24 V → 48 V / 72 W flyback (LM51561, 250 kHz).
Electrical targets come from the lead designer:
- Lp ≈ 10 µH (8–14 µH acceptable), Np:Ns = 1:2.
- Î_pri up to 14.6 A without saturation; B̂ ≤ 0.32 T at 100 °C.
- I_pri,rms 5.3 A; I_sec,rms 2.45 A.
- 51 V·µs per primary turn × Np.
- Winding: P/2 – S – P/2, with the two primary halves in parallel.

This file supersedes the core table in `magnetics.md` §2.2. That table was written for the old 22 µH / 11 A design point.

**Legend:**
- **[DS]**: TDK or Ferroxcube datasheet. Text extracts and rendered drawing pages are in `research/ds_lp/` (`*.txt`, `img/*.png`).
- **[DRW]**: dimension I read or derived from a datasheet drawing (render it again to check).
- **[M-snip]**: a Mouser product page (mouser.com, eu.mouser.com or mouser.de) as seen in a search-engine snippet. Mouser pages cannot be fetched directly (timeouts/blocked), so stock and price are snapshots of unknown date. The part is confirmed **listed at Mouser**; live stock is **not** verified.
- **[CALC]**: my calculation.
- **[EST]**: estimate.
- **[UNVERIFIED]**: not confirmed.

---

## 0. Recommendation

### Recommended: TDK/EPCOS **RM10 (no centre hole), N87, factory-gapped AL = 250 nH ± 3 %**, with power coil former + 2 clamps
| Item | TDK part | Mouser (871-… prefix inferred) | Status |
|---|---|---|---|
| Core set, gapped, N87, AL 250 nH ±3 % (g ≈ 0.45–0.5 mm) | **B65813J0250A087** | 871-B65813J0250A087 | Listed at Mouser, ~2,906 in stock [M-snip]. DigiKey 453–500 [WEB]. |
| Coil former, power version, 12 pins (0.8 mm square, angled) | **B65814C1512T001** | 871-B65814C1512T001 | Listed, ~2,900–3,687 in stock [M-snip] |
| Clamp with ground pin (2 needed) | **B65814B2203X000** | 871-B65814B2203X000 | Listed, ~5,500–17,000 in stock [M-snip] |
| Optional insulating washer 2 (0.25 mm PC, under core on double-sided PCB) | B65814B2005X000 | – | Mouser not checked |
| Alternative core: N41, same AL | B65813J0250A041 | 871-B65813J0250A041 | Listed, 1,004–1,226 in stock, €3.0–4.95 [M-snip]. N41 is a ≤150 kHz material, so it is the second choice. |
| Alternative core: N97 ungapped (needs a shim) | B65813J0000R097 | – | Listed, 775–1,186 in stock [M-snip] |

Why this set:
- **Seated height ≈ 19 mm** [DRW]. The core is 18.7 mm high (−0.2 tolerance) and sits on the PCB or the 0.25 mm washer. The clamps sit in the core notches and add no height. With 1.6 mm PCB and pins trimmed to about 1.5 mm, the total is **≈ 22 mm**; untrimmed it is about 23 mm. Both are well under 30 mm and inside the "≤ 22 mm preferred" target.
- **Factory gap, ±3 % AL**: no grinding and no shims.
- All three parts are at Mouser.
- **Bigger window than PQ26/20**: AN 41.5 mm², breadth ≈ 10.3 mm, build ≈ 4.0 mm (PQ26/20: 33 mm², 9 × 3.7 mm).
- Round 12.5 mm tube, so it is easy to hand-wind.
- Primary and secondary pins are on opposite rows, 27.94 mm apart.

Trade-off: with the stocked 250 nH, **Lp = 9.0 µH** (Np = 6). That is inside the 8–14 µH window but 10 % below the 10 µH nominal.
- Exactly 10 µH needs AL 400: **B65813J0400J087** (Np = 5). Mouser lists it as a **non-stock item, MOQ 400, 24 weeks** [M-snip]. It also runs at B̂ = 0.30 T, close to the limit.
- AL 160 (**B65813J0160A087**, 10.24 µH at Np = 8) needs Ns = 16, which does not fit a single TIW layer.

### Runner-up: TDK/EPCOS **PQ32/20 N97** (ungapped, shimmed) + coil former B65880E0012D001
| Item | TDK part | Mouser | Status |
|---|---|---|---|
| Core set N97, ungapped, AL 6500 | **B65879A0000R097** | **871-B65879A0000R097** | 422 in stock, ≈ $6.03 [M-snip]. N87: B65879A0000R087 also listed. |
| Coil former, 12 pins | **B65880E0012D001** | 871-B65880E0012D001 | ≈ 1,173 in stock [M-snip] |
| Clip | **none in the TDK range** | – | Use tape plus epoxy, or a 3D-printed clamp |

What it offers:
- Seated **≈ 21.0 mm** [DRW].
- The largest window of the low candidates: AN 47 mm², breadth 9.1 mm, build ≈ 5 mm.
- Ae 154 mm², which gives the lowest B̂ and copper loss: Np = 5 / Ns = 10, B̂ 0.19 T.

Costs:
- **No gapped part at Mouser.** You need a spacer of about 0.2–0.25 mm in all legs, tuned by measurement.
- No clip.
- Larger footprint: 32 × 34 mm against ≈ 33 × 28.5 mm for RM10.

---

## 1. Candidate comparison

Common basis: L·Î = 10 µH × 14.6 A = 146 µV·s, so N_min = 146e-6 / (0.32 T · Ae). B̂ and ΔB below are at Ae; B̂ at Amin is about 8–10 % higher.

| Core (TDK) | Ae / le / Ve [DS] | Gapped parts (AL nH) & Mouser | Material | Bobbin (TDK), AN / lN [DS], breadth × build | Pins, pitch, rows, pin Ø | Footprint / seated h | Clip | Np/Ns, Lp, B̂ @14.6 A, ΔB [CALC] | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| **RM10 (B65813J)** | 98 mm² / 44 mm / 4310 mm³ (Amin 90) | **N87: 160 (B65813J0160A087), 250 (B65813J0250A087, Mouser stock), 400 (B65813J0400J087/A087, Mouser non-stock), 630 (J0630J087)**. N41: 250 (B65813J0250A041, Mouser stock), 630, 1600. N48 400/630 (signal). | N87, N97 (ungapped), N41 | **B65814C1512T001** (power, 12 pins) or B65814N1012D001 (std, □0.5 pins). 41.5 mm² / 52 mm. ≈ 10.3 × 4.0 mm [DRW]. Ferroxcube CSV-RM10: 10.3–10.4 mm width, 42.7 mm² [DS fxc]. | 12; 3.81 mm pitch with 5.08 mm centre gap; rows **27.94 mm**; □0.8 mm; hole Ø1.6 +0.15 [DS] | ≈ 33 × 28.5 mm / **≈ 19 mm** | **B65814B2203X000** ×2 (Mouser) | **6/12, 9.0 µH, 0.22 T, 87 mT** (AL 250). 5/10: 10.0 µH, 0.30 T. 8/16: 10.2 µH, 0.19 T | **Recommended** |
| **PQ32/20 (B65879A)** | 154.2 / 48.4 / 7460 (Amin 127.5) | **None from TDK.** Ferroxcube PQ32/20-3C95-A400 exists at DigiKey, but **Mouser does not appear to carry Ferroxcube** [UNVERIFIED negative]. Needs a shim. | N97 / N87 / N95 / N49 | **B65880E0012D001**: 47 mm² / 66 mm; breadth 9.1 mm, flanges 10.7 mm, tube Ø14 / Ø16 [DRW]. Build ≈ 5 mm | 12, Ø0.8 round; 5.08 mm in groups of 3, 7.62 mm centre gap; rows ≈ 30.5 mm [DRW] | 32 × 34 mm / **≈ 21.0 mm** (5.4 + 10.7/2 + 20.5/2) [DRW] | none | 5/10 at AL 400 → 10 µH, **0.19 T, 66 mT**. 4/8 at AL 625 → 0.24 T | **Runner-up** |
| PQ26/20 (B65877B) | 122.6 / 44.4 / 5440 (Amin 108.8) | None (TDK ungapped only). Mouser: N97 B65877B0000R097 (23 pcs, 400 due) [M-snip]; N95 B65877B0000R095 (398 pcs, ≈ $8.3) [M-snip]. TDK-Japan PC95PQ26/20Z-12 (ungapped, 120 pcs at Mouser) [M-snip]. Shim needed. | N97/N95/N87 | **B65878E0012D001** (Mouser ≈ 858 pcs, $1.55) [M-snip]: 33 mm² / 56 mm; breadth 9.0 mm, flanges 11.2 mm max, tube Ø12.4 ID / Ø14.2 OD; build ≈ 3.7 mm | 12, Ø0.8 round; 3.81 mm pitch, 7.62 mm centre gap; rows 25.4 mm [DRW] | 26.5 × 29.3 / **24.9 mm** (bobbin top ≈ core top) [DRW] | none | 5/10 at AL 400 → 0.24 T, 83 mT | Fits the 30 mm limit (≈ 28 mm total). Smallest footprint, but tallest (> 22 mm), smallest window, needs a shim. |
| EFD30/15/9 (B66423) | 69 / 68 / 4690 | **N87: 160 (B66423U0160K187), 250 (…0250K187), 315 (…0315K187).** U0160K187 listed at Mouser, 911–3,277 pcs [M-snip]. Mate: B66423G0000X187 (Mouser listing seen, stock not seen). | N87 / N97 | **B66424W1012D001**: 52.3 mm² / 56.7 mm; breadth ≈ 20 mm, **build only ≈ 2.6 mm**. **DigiKey: "Not for new designs"; RS: being discontinued. No Mouser listing found.** X-variant B66424X1012D001 at Bürklin. | 12, □0.6; 5.0 mm pitch; rows 27.5 mm; hole Ø1.3 [DS] | 30 × 31 / **≤ 13 mm** | yoke **B66424B2000X000** ×2 (Mouser, 18,998 pcs, $0.57) [M-snip] | 8/16 at AL 160 → 10.24 µH, 0.27 T, 92 mT | Lowest profile, but a P-S-P stack with Litz does not fit 2.6 mm (only foil or flat paralleled wire would). Cu ≈ 1 W. Bobbin is NFND. Not recommended. |
| RM12 (B65815E) | 146 / 57 / 8320 | Datasheet lists N41 only: 160/250/400/1000 (e.g. B65815E0400J041). Mouser not checked. | N41 (gapped), N87/N97/N95 ungapped | B65816C1512T001 (power) / B65816N1012D001: 72–73 mm² / 61 mm | 12 | ≈ 40 × 38 mm / **≈ 25 mm** (core 24.6) | B65816A2002X000 | 5/10 at AL 400 → 0.20 T, 70 mT | Too tall for the 22 mm preference; big footprint |
| RM10 LP / RM12 LP (B65813P/B65815P) | 99.1 / 33.9 / 3360; 147.5 / 42 / 6195 | Only one LP gapped part seen (B65813P0450J087, findchips) | N87/N49/N92 | **No THT coil former from TDK.** The LP window is only 6.7 mm (RM10LP) high, intended for planar/PCB windings | – | h 13 / 16.8 mm | – | – | Excluded (no bobbin) |
| EQ30/8/20, ER28/17/11 | 108 / 46 / 4970; 85.4 / 75 / 6400 | none | N97 / N72 | **No TDK bobbin** | – | – | – | – | Excluded |
| Ferroxcube PQ26/20, RM10/I, EFD30 (3C95) | – | RM10/I-3C95 has no gapped 3C95 code in the 2008 datasheet (3C90/3C94/3F3 A250/A315/A400 exist) [DS fxc] | 3C95/3C90 | CPV/CSV-RM10, CLI/P-RM10/I | – | – | – | – | **Ferroxcube not found at Mouser** (all hits DigiKey/Farnell) [UNVERIFIED negative]. Excluded by the Mouser rule. |
| Würth "Speedy design kits" 750101/750102 | – | – | – | Max EE25/EFD20, 5–30 W | – | – | – | – | Too small |

Ferroxcube cross-check of RM10 (RM10/I) [DS fxc_rm10]:
- Ae 96.6 mm², le 44.6 mm.
- CSV-RM10-1S-12P: lN 52.3 mm, AN 42.7 mm², width 10.3 mm, flange-to-flange 12.25 mm (10.4 mm min), tube Ø12.5 OD with an Ø11.2 bore.

These match the TDK-derived window.

---

## 2. Fit check: recommended RM10 N87 AL 250 (B65813J0250A087)

### 2.1 Magnetics [CALC]
| Quantity | Value |
|---|---|
| Np / Ns (each primary half has Np turns; halves in parallel) | **6 / 12** (each P/2 layer = 6 turns) |
| Lp = AL·Np² | 250 nH × 36 = **9.0 µH** (8.73–9.27 µH at ±3 %) |
| B̂ at 14.6 A = Lp·Î/(Np·Ae) | 9.0 µH × 14.6 A / (6 × 98 mm²) = **0.223 T** (0.243 T at Amin 90 mm²). N87 Bsat @100 °C ≈ 0.39 T, so margin is large |
| ΔB = 51 V·µs/(Np·Ae) | **86.7 mT p-p** (B̂_ac ≈ 43 mT) |
| Air gap | ≈ 0.45–0.5 mm centre-leg gap (factory) [CALC/EST from µe] |
| Core loss @ 250 kHz, 100 °C | Anchored on the set's own max spec: **< 2.30 W at 200 mT/100 kHz/100 °C** [DS], i.e. ≤ 534 kW/m³ (N87 typical ≈ 375). Steinmetz scaling (α ≈ 1.45, β ≈ 2.6): Pv ≈ 26 kW/m³ (typ) to 37 kW/m³ (max spec) → **≈ 0.11–0.16 W** [EST]. The triangular-flux correction at D ≈ 0.5 is small. |
| Leakage (P/2-S-P/2, Dowell 1-D) | Per interface ≈ µ0·Np²·lN/b·(h_P/3 + Δ + h_S/6) = 2.28e-4 H/m × 0.62 mm ≈ 0.14 µH; two in parallel **≈ 0.07 µH ≈ 0.8 % of Lp** [EST]. Lead-outs add some. |

### 2.2 Winding stack (radial build, from the tube outward)
Window: breadth ≈ 10.3 mm (TDK 12.2 mm overall − 0.7 mm top flange − 1.2 mm bottom flange [DRW]; Ferroxcube 10.3–10.4 mm). Build available ≈ (21.2 − 12.5)/2 = 4.35 mm to the core wall, about 4.0 mm usable (AN/b).

| Layer | Content | Radial (mm) | Axial use (mm of 10.3) |
|---|---|---|---|
| P1 | 6 t Litz 60 × 0.1 mm silk-served (Block CLI-S 100/60, OD 1.2 mm), space-wound evenly | 1.20 | 7.2 (spread over full breadth) |
| T1 | 2 × polyester tape (3M 1350F, ≈ 0.05 mm per wrap) | 0.10 | – |
| S | **12 t TIW 0.6 mm** (TEX-E CU-TIW 100/0,60, OD ≤ 0.825 mm) | 0.83 | **9.6–9.9 of 10.3: tight, wind close.** Fallback: TIW 0.5 (OD ≈ 0.70–0.72 [UNVERIFIED]) = 8.5 mm |
| T2 | 2 × polyester tape | 0.10 | – |
| P2 | 6 t Litz 60 × 0.1 mm | 1.20 | 7.2 |
| T3 | Outer tape | 0.10 | – |
| **Total** | | **≈ 3.5 mm** of ≈ 4.0 mm (≈ 0.5 mm spare for bulge and crossovers) | |

Notes:
- Litz 75–80 × 0.1 mm (OD ≈ 1.3 mm) still fits (≈ 3.7 mm) and lowers primary loss by about 20 %.
- Route the P1 finish lead and the P2 start lead in the RM side opening, not across the secondary in the window.
- TIW ends go straight to the secondary pin row and need no sleeve for TIW. Sleeve the Litz ends anyway, because they cross the TIW.
- The TIW (reinforced, 3 kV test [WEB Bürklin]) provides the ≥ 1500 VAC isolation. The tape is mechanical/functional only.
- Clamp ground pins: connect to primary GND or leave floating, **never to secondary**.

### 2.3 Copper loss [CALC], at 100 °C (ρ = 2.25e-8 Ω·m)
- **Primary:**
  - Each half: 6 × 52 mm + 30 mm of leads = 0.34 m of Litz 0.471 mm² → R ≈ 17 mΩ.
  - Two halves in parallel ≈ 8.5 mΩ.
  - 5.3² × 8.5 mΩ = **0.24 W**. Fr ≈ 1.05–1.1 (0.1 mm strand, d/δ ≈ 0.66).
- **Secondary:**
  - 12 × 52 mm + 30 mm = 0.65 m of TIW 0.6 (65.26 Ω/km at 20 °C [DS Block]) → 42 mΩ at 20 °C, 56 mΩ at 100 °C.
  - DC loss: 2.45² × 56 mΩ = 0.33 W.
  - With AC factor ≈ 1.3–1.5 (single layer, d/δ ≈ 4): **≈ 0.45 W**.
- **Total:**
  - Cu ≈ 0.7 W, plus core ≈ 0.15 W → **≈ 0.85 W**.
  - With RM10 Rth ≈ 30 K/W [EST], **ΔT ≈ 25 K**.

### 2.4 Mandrel and bobbin geometry (for a 3D-printed winding helper)
- Core centre leg Ø10.9 −0.4 mm [DS TDK].
- TDK does not dimension the coil-former bore. Ferroxcube CSV-RM10 bore is **Ø11.2 +0.1** [DS fxc]; assume the same for TDK [UNVERIFIED].
- **Mandrel Ø11.0 mm**: print at Ø11.0 and sand to a slip fit. Length ≥ 13 mm, plus a shaft.
- Tube OD Ø12.5 −0.2. Flange Ø21 −0.2 / −0.3 (with 11.1 mm wide pin-block tabs).
- Flange-to-flange outside 12.2 −0.2; inner winding breadth ≈ 10.3 mm.
- The power former's pins are 0.8 mm square and come out sideways (angled), then down. Pins extend ≈ 4.1–4.3 mm below the seating plane [DRW].

### 2.5 KiCad footprint (TDK B65814C1512T001, from "hole arrangement, view in mounting direction" [DS p.6, DRW])
- Origin at the core centre. KiCad coordinates: +X right, +Y down, viewed from the component side.
- **Verify** with a 1:1 printout against a real bobbin. TDK's "view in mounting direction" is taken here as the top view.

| Pin | X (mm) | Y (mm) | Pin | X (mm) | Y (mm) |
|---|---|---|---|---|---|
| 1 | +13.97 | +10.16 | 7 | −13.97 | −10.16 |
| 2 | +13.97 | +6.35 | 8 | −13.97 | −6.35 |
| 3 | +13.97 | +2.54 | 9 | −13.97 | −2.54 |
| 4 | +13.97 | −2.54 | 10 | −13.97 | +2.54 |
| 5 | +13.97 | −6.35 | 11 | −13.97 | +6.35 |
| 6 | +13.97 | −10.16 | 12 | −13.97 | +10.16 |
| Clamp GND A | 0 | −13.97 | Clamp GND B | 0 | +13.97 |

Pads and outline:
- Pin holes: TDK recommends **Ø1.6 +0.15** for the □0.8 pins (diagonal 1.13 mm). Use drill 1.6 mm, pad 2.6–2.8 mm (the 3.81 mm pitch leaves ≥ 1 mm between pads).
- Clamp holes: **Ø1.3 +0.1** (clamp leg 0.7 × 0.4 mm). Use drill 1.4 mm.
- In-row pitch: 3.81 / 3.81 / 5.08 / 3.81 / 3.81 (span 20.32 mm). Row spacing 27.94 mm.
- Courtyard ≈ 33 (X) × 28.5 (Y) mm. Core outline 28.5 −1.3 along Y × ≈ 24.7 across the flats.
- Suggested assignment:
  - Primary: P-halves on pins 1–6 (e.g. 1/2 = start, 5/6 = finish, both halves on the same pins).
  - Secondary: pins 7–12.
  - Creepage between the rows ≈ 26 mm; clamp GND to nearest secondary pin ≈ 14.5 mm.

---

## 3. Runner-up details: PQ32/20 N97 + B65880E0012D001
- **Core:** B65879A0000R097: Ae 154.2, le 48.4, Ve 7460, AL 6500 ungapped [DS].
- **Turns and B:** Np/Ns = 5/10 needs AL 400 nH. Total gap ≈ µ0·N²·Ae/L ≈ 0.48 mm (less with fringing). With a spacer in all legs (flux crosses it twice), spacer ≈ **0.20–0.25 mm**: start with 2 × 0.1 mm polyester and trim by measuring L. B̂ 0.19 T, ΔB 66 mT.
- **Core loss:** the max spec is < 4.6 W/set at 200 mT/100 kHz/100 °C (≤ 617 kW/m³) [DS], which scales to ≈ 0.15–0.25 W [EST].
- **Stack:**
  - P1: 5 t Litz 60–100 × 0.1 mm (OD 1.2–1.5), 6.0–7.5 mm of 9.1 mm.
  - S: 10 t TIW 0.6 (8.25 mm) or TIW 0.8 (OD ≈ 1.05, 10.5 mm: does not fit; stay with 0.6).
  - P2: as P1.
  - Build ≈ 3.5–4.2 mm of ≈ 5 mm.
  - Cu ≈ 0.5 W [CALC, MLT 66 mm].
- **Bobbin drawing [DRW]:**
  - Overall 32 × 34 mm, bobbin height 18.8 mm.
  - Lower flange at 5.4 mm above the seating plane; flange outside distance 10.7 mm, winding breadth 9.1 mm.
  - Tube Ø14 bore / Ø16 OD (mandrel ≈ Ø13.8 mm; the core centre leg is ≈ Ø13.5 mm [UNVERIFIED]).
  - Pins Ø0.8 round, 3.8–5 mm long.
- **Pin positions, relative to the centre:**
  - X = ±3.81, ±8.89, ±13.97 (5.08 pitch, 7.62 centre gap).
  - Rows at Y = ±15.25 (30.5 mm row spacing [DRW, check]).
  - Drill 1.2 mm.
- **Clip:** none, so use tape plus epoxy or a printed clamp.

PQ26/20 pin field, for reference:
- X = ±3.81, ±7.62, ±11.43; rows Y = ±12.7 (25.4 mm); Ø0.8 pins, drill ≈ 1.1–1.2 mm.
- Tube Ø12.4 ID (the core centre leg is Ø12 ±0.2), so the mandrel is ≈ Ø12.2 mm.
- Seated height 24.9 mm: the window centre is ≈ 14.5 mm above the seating plane, and the core top is ≈ 24.6 mm [DRW].

---

## 4. Wire (Mouser check)
- **TIW:** searches of mouser.com/.de found **no triple-insulated magnet wire** (only datasheets mentioning TIW) [UNVERIFIED negative]. EU source: **Bürklin 89F105 = Block CU-TIW 100/0,60** (Furukawa TEX-E, Ø0.60 / OD 0.825 mm, 3 kV test, 130 °C; ≈ €28.56 per 100 g ≈ 32 m spool, 2-week lead time) [WEB]. Block also has CU-TIW 100/0,50 (not seen at Bürklin) [UNVERIFIED].
- **Litz:** Mouser has none (search) [UNVERIFIED negative].
  - **Bürklin 89F125 = Block CLI-S 100/60** (60 × 0.1 mm, OD 1.2 mm, silk-served, 22 m, €36.77). Block marks it **discontinued**, so it is remaining stock only.
  - Same family: CLI-S 100/75 (89F126), CLI-S 100/120 (89F128) [WEB].
  - Other EU options: Pack Feindrähte / Rupalit (DE, small quantities on request) or Elektrisola [UNVERIFIED for small quantities].
- **Tape:** polyester transformer tape (3M 1350F-1) or polyimide. The Mouser part number was not verified.

## 5. Open items
1. Live Mouser stock and price for every item. They are snippet-based; check on mouser.de before ordering. The Mouser PN prefix "871-" was seen for B65879A0000R097; for the others it is inferred.
2. Whether the TDK RM10 coil-former bore is 11.2 mm like Ferroxcube's.
3. Real TIW 0.6 OD (typ ≈ 0.80 mm): it decides whether 12 turns fit one layer of the RM10 bobbin. Fallback: TIW 0.5.
4. Lp = 9.0 µH (vs 10 µH): the lead should re-check ripple, slope compensation and Î at Vin,min. If 10 µH is mandatory, order B65813J0400J087 (non-stock, MOQ 400) or shim an N97 core (B65813J0000R097) to AL ≈ 280 nH (Np = 6 → 10 µH, B̂ 0.25 T).
5. Core-loss figures are Steinmetz scalings from the datasheet max-loss spec. The N87/N97 material datasheets could not be downloaded (TDK returns 403).

## 6. Files
- `research/ds_lp/`:
  - Text extracts: `tdk_pq_26_20.txt`, `tdk_pq_32_20.txt`, `tdk_rm_10.txt`, `tdk_rm_12.txt`, `tdk_efd_30_15_9.txt`, `tdk_er_28_17_11.txt`, `tdk_eq_30_8_20.txt`, `tdk_pq_26_25.txt`, `block_TEX-E_CU-TIW_100_0_60.txt`.
  - `fxc_rm10.pdf` / `.txt` (Ferroxcube RM10/I datasheet, 2008, via CERN mirror).
  - Rendered drawing pages: `img/*.png` (`rm10-06.png` + `rm10_pow_holes-06.png` = power coil former and hole pattern; `rm10-07.png` = clamp; `pq3220_side-03.png`, `pq2620_side-03.png`, `efd30-03.png`).
- Source PDFs (unchanged): `research/ds/`.

Sources (web):
- Mouser listings via search: B65813J0250A087, B65813J0250A041, B65814C1512T001, B65814B2203X000, B65813J0000R097, B65813J0400J087 (mouser.de), B65879A0000R097, B65880E0012D001, B65877B0000R095/R097, B65878E0012D001, B66423U0160K187, B66424B2000X000.
- DigiKey: B65813J0250A087, B65813J0160A087, B66424W1012D001 (NFND).
- Bürklin: 89F105, 89F125.
- Ferroxcube RM10 datasheet: https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/RM-10_Ferrite-Pot-Core_(FERROXCUBE).pdf
