# Magnetics research – isolated 24 V -> 48 V / 1.5 A (72 W) flyback

Date: 2026-11-25. Scope: the main flyback transformer (catalog part first, then a DIY core set as a fallback), the output post-filter inductor and the input DM filter inductor.

Legend: **[DS]** = taken from a manufacturer datasheet saved in `ds/`. **[WEB]** = taken from a distributor or aggregator page via web search (a snapshot; may change). **[CALC]** = my own calculation. **[UNVERIFIED]** = inferred or not confirmed. Mouser pages could not be fetched (Access-Denied/captcha), so **no Mouser stock figure in this file is verified**. Where stock is quoted, it comes from Octopart, DigiKey, Farnell, RS or Bürklin snippets.

---

## 0. Recommendation (TL;DR)

| Item | Part | Why |
|---|---|---|
| **Flyback transformer (recommended)** | **Coilcraft UA7962-AL** (THT, 12 pins) | Catalog part from TI PMP20058 (81 W, 54 V/1.5 A out). **Np:Ns:Naux = 1:2:0.5**, Lp = 10 µH ±5 %, **Ipk rating 15.5 A**, DCR pri 5 mΩ / sec 38 mΩ, leakage ≤ 0.085 µH, **1500 Vrms hipot pri+aux -> sec** [DS]. Ratio is exactly the lead's 1:2. The aux winding gives about 12 V for VCC. Stock: Coilcraft Direct 110 pcs at about €10.8 each (Octopart) [WEB]. Coilcraft says the parts in its selection guide are stocked and can be sampled free [DS transsel]. |
| Required design change | **Lp = 10 µH instead of 20-25 µH; fsw = 250 kHz (200-300 kHz)** | At 250 kHz/20.4 V: Ipk ≈ 9.4 A, IpRMS ≈ 5.4 A, IsRMS ≈ 2.5 A [CALC]. This leaves more than 4 A margin to the 15.5 A rating even with an 11-12 A current limit. Do not run it at 150 kHz: ripple and core-loss swing roughly double (see §1.3). |
| Fallback (DIY), compact | TDK **PQ26/25 N97** set B65877A0000R097 + bobbin B65878E1012D001 (12 pins), gapped with a spacer | Footprint 26.5 × 29.3 mm, height about 29 mm. Np = 6, Ns = 12, Naux = 3; AL about 610 nH; total gap about 0.25-0.3 mm (shim about 0.13-0.15 mm in all legs). **No stocked gapped PQ26/25** in a usable AL. |
| Fallback (DIY), easiest | TDK **ETD29 N87**, gapped half **B66358G0500X187** (g = 0.5 mm, AL ≈ 201 nH) + ungapped half B66358G0000X187, bobbin B66359B1013T001 (13 pins), 2 × yoke B66359S2000X000 | No grinding needed. Stock KiCad footprint `Transformer_THT:Transformer_EPCOS_B66359A1013T_Horizontal`. Roomy window (97 mm²). Larger footprint: 35 × 35 mm, height about 25 mm. Np = 11, Ns = 22 -> 24 µH. |
| Output post-filter L | **C5189746 CYA0630-2.2UH** (2.2 µH, 15.5 mΩ, 7.2 × 6.6 mm) or **C53462976 SRG0530-4R7-M** (4.7 µH, 54 mΩ, 5.7 × 5.2 mm) | Both are shielded, molded and in stock at LCSC (see §4). |
| Input DM filter L | **C5189744 CYA0630-1.0UH** (1 µH, 7 mΩ, 12 A / 15 A, 7.2 × 6.6 mm), 18 k in stock | See §5. |

---

## 1. Off-the-shelf search

### 1.1 Reference designs found (24 V-ish in, 48-56 V out, isolated)

| Ref design | In / Out | Controller, fsw | Transformer | Catalog? |
|---|---|---|---|---|
| **TI PMP22764** (TIDT115) | 19.2-28.8 V -> **56 V / 1.25 A (70 W)**, 91.2 % at 24 V full load | LM51551, 250 kHz | **Coilcraft ZB1368-AL**, EFD25, 12 pins; BOM: "input 18-30 Vin, output 56 V/1.25 A, Aux 10.6 V", footprint "PTH_XFRMR_33MM02_26MM75" [DS BOM TIDM848] | **No.** Custom part with no datasheet online. Octopart has no listing, and a TI E2E thread says TI does not have the datasheet either. You could ask Coilcraft for samples. |
| **TI PMP20058** | 8-18 V -> **54 V / 1.5 A (81 W)** | LM5022, 300 kHz | **Coilcraft UA7962-AL** [DS] | **Yes**, Coilcraft catalog (Doc 1368). |
| TI PMP20497 | 12 V -> 54 V / 2 A (108 W) | LM5022, 100 kHz | Pulse PA4826NL, 8.3 µH, 39.5 × 31.5 mm [DS BOM] | No. Custom part; no datasheet found. |
| TI PMP7361 | 18-60 V -> 54 V / 1.1 A (59 W) | UCC2809-2 | Coilcraft GA3136-BL | Yes, but only 53 W and 22-26 V input (see §1.2). |
| TI PMP20588 | 6-32 V -> 54 V / 0.6 A | LM5022 | Coilcraft PA6582-AL (39 W, 1:5) | Yes, too small. |
| ADI DC1860A (LT3748) | 10-15 V -> 52.5 V / 0.7 A | LT3748 | Würth WE-FB part (not identified) | Too small. |

### 1.2 Catalog transformers checked

| Part | Rating | Ratio pri:sec(:aux) | Lp | Isat / Ipk | Iso | Pkg | Verdict |
|---|---|---|---|---|---|---|---|
| **Coilcraft UA7962-AL** | 81 W, 8-18 V in, 54 V/1.5 A | **1 : 2 : 0.5** | 10 µH ±5 % | Ipk 15.5 A (peak primary current at min Vin) | 1500 Vrms | **THT**, 12 pins | **Fits. Recommended.** |
| Coilcraft GA3136-BL | 53 W, 22-26 V in, 150 kHz | 1 : 1.40 : 0.33 | 35 µH | 5.9 A | 1500 Vrms | SMD, 32.65 × 29.7 mm | Not enough power (72 W needs about 9 A peak). Ratio gives Vor ≈ 35 V. |
| Coilcraft POE71F-48E(D) | 71 W PD, 36-57 V in | 1 : 2 : 0.5 | 15.5 µH | 6.6 A | 1500 Vrms | SMD EFD20 | Sized for a 48 V input. At 24 V the primary current doubles, so it would saturate (6.6 A < 9-11 A). Two of them in a 2-phase interleaved flyback (about 36 W each, Ipk about 5 A) would work, but that adds complexity. Not recommended. |
| Coilcraft POE62F-48 / POE51Q-48 / POE40Q-48 | 62 / 51 / 40 W PD | 1 : 2 : 0.5 | 17.8 / 22.2 / 27.8 µH | ≤ 4.7-6 A | 1500 Vrms | SMD | Same problem: Isat too low for a 24 V input. |
| Coilcraft POExxPR (POE72PR-12 etc.) | up to 72 W, 33-57 V in | 1 : 0.58 (forward) | 100 µH | – | 1500 Vrms | SMD | Wrong ratio/topology. POE38PR-12 is a 1:2.125 forward-mode part at only 38 W. |
| Würth WE-FLEX / WE-FLEX+ (749196xxx / 749197xxx) | "1-50 W", 6 × 1:1 windings | configurable | – | – | **only 500 VDC** between windings [WEB] | SMD | **Fails** the 1500 VAC requirement and the power level. |
| Würth WE-PoE / MID-PoE / WE-PoEH | PD, 9 V/33-57 V in, 5/12/24 V out | – | – | – | 1500 VAC | SMD | Built for PDs only; no 24 V -> 48 V part. |
| Würth 750311604 / 750311591 (LT3748 list) | 20-48 V in, EFD20/EFD25 | 1:1:0.42, 1.5:1:0.67 | 8 µH | 9.5 / 20 A | 1500 VAC | THT | **[UNVERIFIED]**: Würth's table was garbled. The ratios do not fit 1:2 and the outputs listed are not 48 V. |

**Reverse use of PoE PD transformers (48 V -> 24 V types used backwards):** this does not work.
- A 1:1 part (e.g. POE71F-24, Lp 15.5 µH, Isat 6.6 A) used backwards is still 1:1. That gives Vor = 48 V and D ≈ 0.70 at 20.4 V, which is the wrong ratio.
- The 24 V-side winding was sized for about 2.7 A DC with roughly 6-7 A peaks. Here it would carry 9-11 A peak and 5.4 A RMS.
- In a flyback the stored-energy limit L·Isat² does not change with direction. A 36-57 V PD part has neither the Isat nor the copper for a 20 V-input primary at 72 W.
- Coilcraft's "-48" PD parts (1:2) are the closest match, but they fail on Isat (see the table).

**Push-pull / forward catalog parts:** none found at 70 W with a 24 V input and a 48-54 V output. Coilcraft push-pull parts are 1-6 W. No suitable Pulse, Bourns, Sumida, Payton, Premier or ICE catalog parts turned up in searching.

### 1.3 UA7962-AL in this application [CALC]

Assumptions: Vout 48 V, Vf 0.6 V, n = Ns/Np = 2, so Vor = 24.3 V. Pout 72 W, η = 0.9, Lp = 10 µH.

| fsw | Vin | D | Ipk pri | ΔI pri | I_pri RMS | I_sec RMS | I_sec pk | V·µs/turn-ratio basis |
|---|---|---|---|---|---|---|---|---|
| 150 kHz | 20.4 | 0.544 | 10.9 A | 7.4 A | 5.55 A | 2.54 A | 5.5 A | 73.9 Vµs |
| 150 kHz | 27.6 | 0.468 | 10.5 A | 8.6 A | 4.57 A | 2.43 A | 5.3 A | 86.2 Vµs |
| **250 kHz** | **20.4** | **0.544** | **9.4 A** | **4.4 A** | **5.40 A** | **2.48 A** | **4.7 A** | **44.4 Vµs** |
| 250 kHz | 27.6 | 0.468 | 8.8 A | 5.2 A | 4.36 A | 2.32 A | 4.4 A | 51.7 Vµs |
| 300 kHz | 20.4 | 0.544 | 9.1 A | 3.7 A | 5.38 A | 2.46 A | 4.5 A | 37.0 Vµs |
| 300 kHz | 27.6 | 0.468 | 8.3 A | 4.3 A | 4.32 A | 2.30 A | 4.2 A | 43.1 Vµs |
| (lead: 22 µH, 150 kHz) | 20.4 | 0.544 | 8.9 A | 3.4 A | 5.37 A | 2.46 A | 4.4 A | 73.9 Vµs |

Interpretation:
- **Saturation:** the datasheet Ipk is 15.5 A at 8 V input for the original design. With a 12 A cycle-by-cycle limit there is more than 3.5 A margin. [UNVERIFIED: Coilcraft does not publish an Isat-vs-temperature curve for this part. Measure L vs I up to 13 A at 100 °C if possible.]
- **Core loss:** in the original design the worst-case volt-seconds is at 18 V input / 300 kHz: 18 V × 0.60 / 300 kHz ≈ 36 Vµs. Here, at 250 kHz, it is 44-52 Vµs, which means about 1.2-1.4× the ΔB at 0.83× the frequency. That is roughly 1.5-2× the core loss of the original design point (Steinmetz estimate). At 150 kHz it would be about 3.5×, so **don't use 150 kHz with this part**.
- **Copper loss:** in the original design the primary carries about 13 A RMS at 8 V input and 81 W. Here it carries 5.4 A RMS, roughly 1/6 of the primary I²R. The secondary is about the same (54 V/1.5 A there, 48 V/1.5 A here).
- **Net thermal:** the total transformer loss is expected to be **lower** than in the part's own rated design [estimate, UNVERIFIED].
- **Output voltage:** 48 V instead of 54 V only lowers Vor to 24.3 V, giving Dmax 0.544. That is identical to the lead's 1:2 plan. If you later want 54 V for the PSE, the same part covers it (Vor 27.3 V, Dmax 0.57).
- **Lp = 10 µH vs 20-25 µH:** the ripple ratio is about 50 % at 250 kHz, still CCM above about 20 % load. The RHP zero rises from about 22 kHz (22 µH) to about 49 kHz (10 µH, 20.4 V, full load), which makes loop compensation easier. The slope compensation must be set for the 10 µH (D up to 0.55).
- **Aux winding:** 1:0.5 gives Vaux ≈ 12.2 V, usable for controller VCC/BIAS. Leave it open if it is not needed.
- **Leakage:** 0.085 µH max, giving a small RCD/clamp loss: about ½ · Llk · Ipk² · f ≈ 0.5 × 85 nH × 9.4² × 250 kHz ≈ 0.94 W before the clamp-ratio factor. Plan an RCD or Zener clamp with VDS(max) = 27.6 + 24.3 + spike, so use a 100 V FET.

**Mechanical / footprint (UA7962-AL) [DS]:**
- Body 31.5 mm (along the pin rows) × 23.5 mm; **height 32.5 mm max** (vertical part); 49.7 g; pin length ≥ 3.6 mm.
- 12 pins in **2 rows of 6, pitch 5.0 mm, row spacing 17.5 mm**, recommended hole **Ø1.50 mm** (pin about 0.6 mm square, copper-plated steel).
- Pinout:
  - Primary is pins 1-2 and 3-4; **pins 2 and 3 must be joined on the PCB** (series halves).
  - Aux is pins 5-6.
  - Secondary is pins 11 (dot) to 8.
  - Pins 7, 9, 10 and 12 are unused or mechanical. Use them as NC pads to keep creepage on the secondary side.
- Primary-to-secondary pin row distance is 17.5 mm, which gives generous creepage for 1500 VAC functional/basic.
- No KiCad stock footprint. Create `Transformer_Coilcraft_UA7962-AL` (2 × 6, 5.0 × 17.5 mm, drill 1.5 mm, pad about 2.6-2.8 mm). Heavy part: consider a dab of RTV/epoxy.
- Free height above the board must be at least 33 mm.

**Supply / price:** Octopart shows Coilcraft Direct 110 pcs at €10.81 (1-100 pcs) and €5.23 (10 k) [WEB]. A broker (Worldway) lists 22.9 k pcs, but brokers are not recommended. **I found no Mouser listing.** The Coilcraft selection guide (Doc 651) says listed parts "are stocked for immediate delivery and may be sampled at no cost" [DS].

---

## 2. DIY core sets (fallback)

### 2.1 Design targets [CALC]
- Lp ≈ 22 µH (lead's value) at 150 kHz. At 200-250 kHz, 15-20 µH is enough.
- Ipk 8.9 A nominal, **11 A current limit must stay below about 0.33 T** (N87/N97/3C95 Bsat ≈ 0.39-0.41 T at 100 °C).
- Np ≥ L · Ilim / (Bmax · Ae) = 22 µH × 11 A / (0.33 T × Ae). That gives 6 turns on PQ26 (Ae 122 mm²), 10-11 on ETD29 (76 mm²) and 11-12 on EFD30 (69 mm²).
- Copper: primary 5.4 A RMS, so at least 1.0-1.2 mm² (Litz 120 × 0.1 mm = 0.94 mm², or 2 × 60 × 0.1 mm). Secondary 2.5 A RMS, so at least 0.5 mm² (2 × TIW 0.6 mm in parallel = 0.57 mm²).
- Core loss is small in CCM. On EFD30 at 150 kHz: ΔB ≈ 89 mT p-p, about 0.1 W. Copper dominates.

### 2.2 Candidate comparison

Magnetic data are from TDK datasheets [DS]. Footprint/height come from TDK coil-former drawings where available. Others are approximate [~].

| Core | Ae mm² | le mm | Ve mm³ | Bobbin AN mm² / breadth | Bobbin (TDK) | Pins / pitch / row | Footprint X × Y, seated h | Stocked gapped half? | Np/Ns for 22 µH | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| **PQ26/25** | 122.2 | 53.5 | 6540 | 47 / 12.7 mm (15.5 flange-to-flange) | **B65878E1012D001** (vertical) | 12 / 3.81 mm (groups of 3, 7.62 between groups) / **25.4 mm** row, hole Ø0.8 pin | **26.5 × 29.3 mm, h ≈ 29 mm** (+3.8 mm pins) | **No.** TDK has ungapped only (N97 **B65877A0000R097**, AL 4650). Ferroxcube PQ26/25-3C95-A100 (AL 100, too low) or -A164: out of stock, MOQ 800 [WEB]. | 6 / 12 (+3 aux) | Best size/performance. Gap with a spacer. |
| PQ26/20 | 122.6 | 44.4 | 5440 | **33** / ~9 mm | B65878E0012D001 | 12 / 3.81 / 25.4 | 26.5 × 29.3, h ≈ 25 mm | No (B65877B0000R097 ungapped) | 6 / 12 | Window too tight for 72 W with TIW. |
| PQ32/20 | 154.2 | 48.4 | 7460 | 47 | B65880E0012D001 | 12 | ~33 × 33 mm [~] | No | 5 / 10 | Larger, no benefit over PQ26/25. |
| **ETD29/16/10** | 76.0 | 70.4 | 5350 | **97** / 19.4 mm | **B66359B1013T001** (horiz., 13 pins) / B66359X1014T001 (vert., 14 pins); yoke **B66359S2000X000** ×2 | 13 / **5.08 mm / 25.4 mm**, hole Ø1.6 | 35.3 × 35.2 mm, h ≤ 25 mm (horizontal) | **Yes:** N87 g = 0.20 mm AL 383 (**B66358G0200X187**), g = 0.50 mm AL 201 (**B66358G0500X187**), g = 1.0 mm AL 124. Mate with ungapped **B66358G0000X187**. | 11 / 22 (AL 201 -> 24.3 µH; B @11 A = 0.32 T) | Easiest to wind. Stock KiCad footprint. Bürklin 768 pcs of the gapped half [WEB]. |
| EFD30/15/9 | 69 | 68 | 4690 | 52.3 / 20.1 mm (radial only about 2.6 mm) | B66424W1012D001; yoke **B66424B2000X000** ×2 | 12 / 5.0 mm / 27.5 mm, hole Ø1.3 | 30 × 31 mm, **h ≈ 13-16 mm** | **Yes:** N87 AL 160 (g ≈ 0.71) **B66423U0160K187**, AL 250 **B66423U0250K187**, AL 315 **B66423U0315K187**. Mate with **B66423G0000X187**. DigiKey 1685, Farnell 913, RS about 900 [WEB]. | 12 / 24 (AL 160 -> 23 µH; 0.31 T @11 A) | Lowest profile, but the window is very tight (Ns 24 × TIW 0.6 = 19.8 mm in 20.1 mm). No interleaving possible; Cu loss about 1-1.3 W. Marginal at 72 W. |
| RM10 (no hole) | 98 | 44 | 4310 | 41.5 | B65814C1512T001 (power, 12 pins); clamps B65814B2203X000 | 12 | ~28 × 28 mm, h ≈ 19-21 mm [~] | Gapped only in N41/N48 (e.g. B65813J0250A041, AL 250) | 8 / 16 | Small window; tight pin and creepage geometry for TIW exits. |
| RM12 (no hole) | 146 | 57 | 8320 | 73 | B65816C1512T001 / B65816N1012D001; clamp B65816A2002X000 | 12 | ~37 × 37 mm, h ≈ 25 mm [~] | Gapped N41: AL 400 **B65815E0400J041** (s ≈ 0.35), AL 250 **B65815E0250A041** | 6-7 / 12-14 | N41 is a 25 kHz-class material, though fine for small CCM ripple. Bigger footprint than PQ26/25. |
| EQ30/8/20 | 108 | 46 | 4970 | – | **No TDK bobbin** | – | ~30 × 20 mm, h ≈ 16 mm [~] | No (ungapped N97 B66506G0000X197) | 7 / 14 | Accessories hard to get. Not recommended. |
| ER28/17/11 | 85.4 | 75 | 6400 | – | No TDK bobbin | – | – | No (TDK N72 only) | – | Not recommended. |
| EQ25 / ER25 | – | – | – | – | – | – | – | Ferroxcube EQ25-3C95 exists [WEB] | – | Not pursued. Window too small at 72 W. |

### 2.3 DIY build sheets

**A) PQ26/25 (compact fallback)**
- Parts:
  - Core: TDK B65877A0000R097 (N97 set, ungapped) or B65877A0000R087 (N87). Alternative: Ferroxcube PQ26/25-3C95 (ungapped set, DigiKey about 1 k in stock).
  - Bobbin: TDK B65878E1012D001 or Ferroxcube CPV-PQ26/25-1S-12P-Z (DigiKey about 3.7 k) [WEB].
  - Clamp: TDK lists none. Ferroxcube has a PQ clip, but I did not find its exact part number [UNVERIFIED]. Otherwise hold with polyester tape plus a drop of epoxy.
- Winding:
  - Np = 6: Litz 120 × 0.1 mm (Block CLI-S 100/120) or 2 × CLI-S 100/60, one layer of about 9.6 mm.
  - Tape.
  - Ns = 12: 2 × TIW 0.6 mm bifilar (12 × 0.825 = 9.9 mm per layer, 2 layers).
  - Tape.
  - Optional Naux = 3: TIW 0.3 mm or enamel.
- Estimated Rdc [CALC]: primary about 6 mΩ, secondary about 22 mΩ, so Cu about 0.3 W DC (about 0.6 W with AC effects).
- Gap:
  - Target AL ≈ 611 nH, so the total gap g ≈ µ0·N²·Ae/L ≈ 0.25 mm before fringing.
  - With a spacer through **all legs**, the flux crosses the spacer twice (centre leg + outer legs), so **spacer thickness ≈ g/2 ≈ 0.13-0.15 mm**. Start with 0.125 mm Kapton/polyester film.
  - Measure L and adjust: thicker shim gives lower L. 1:1 alternative: centre-leg grind of about 0.25-0.3 mm (one half) with no shim.
  - Note: an all-legs spacer increases fringing at the outer legs and slightly increases leakage. It is fine for a prototype.

**B) ETD29 (no grinding, all standard stocked parts)**
- Parts:
  - Gapped half: B66358G0500X187 (N87, g 0.50 mm, AL ≈ 201 nH for the set gapped + ungapped).
  - Ungapped half: B66358G0000X187.
  - Bobbin: B66359B1013T001 (or B66359W1013T001, the 180 °C version).
  - Yokes: 2 × B66359S2000X000.
- Np = 11 gives 24.3 µH; Np = 10 gives 20.1 µH. Ns = 22/20, Naux about 5-6 (≈ 12 V).
- B @ 11 A ≈ 0.32 T (Np 11).
- Window 97 mm² and 19.4 mm breadth, so a P/2-S-P/2 interleave is possible (lower leakage).
- KiCad: `Transformer_THT:Transformer_EPCOS_B66359A1013T_Horizontal`. Pads 1-3, 5-7 on one row and 8-14 on the other; pitch 5.08 mm, row 25.4 mm, drill 1.6 mm. This matches the B66359B1013T001 drawing (pin 4 missing). Vertical variant: `Transformer_EPCOS_B66359J1014T_Vertical` (7 × 2, 5.08 × 20.32 mm).

### 2.4 Wire and tape
- **TIW (secondary or all windings):**
  - Furukawa **TEX-E** sold by Block as **CU-TIW 100/0,60**: Ø0.60 mm conductor, **OD max 0.825 mm**, 65.26 Ω/km, Class E 120 °C (UL 130 °C), 32 m / 100 g spool [DS `ds/block_TEX-E_CU-TIW_100_0_60.pdf`]. Also available as CU-TIW 100/0,50 (45 m/100 g) [WEB].
  - Sources: Bürklin, Conrad (Block distributor) [WEB]; in the US, Remington Industries (ETFE TIW 26/28 AWG).
  - **Mouser does not appear to stock TIW** [UNVERIFIED].
  - For higher temperature: Furukawa TEX-ELZ (Class B/F) [UNVERIFIED availability].
- **Litz:** Block **CLI-S 100/60** (60 × 0.1 mm, about 0.47 mm²) and **CLI-S 100/120** (120 × 0.1 mm, about 0.94 mm²), silk-served, at Bürklin [WEB]. Alternative: eBay 100 × 0.1 mm, 10 m.
- **Tape:** polyester (Mylar) transformer tape, e.g. 3M 1350F-1 (yellow, 130 °C), 2-3 layers between primary and secondary as margin even with TIW. Or Kapton/polyimide 3M 92 / 5413 (also usable as gap shim). Width: 9-12 mm for PQ26/ETD29. [Mouser PNs not verified.]
- Isolation approach for ≥ 1500 VAC: TIW on the secondary is enough for basic/functional insulation (TEX-E is rated for reinforced insulation in IEC 62368). Still keep tape between windings, sleeve the TIW exits, and keep about ≥ 2-3 mm creepage on the PCB between primary and secondary pin rows. All candidate bobbins have primary and secondary on opposite rows, 17.5-27.5 mm apart.

---

## 3. KiCad stock footprints (KiCad 10 Flatpak library)

`Transformer_THT.pretty` contains only these core-type footprints:
- `Transformer_EPCOS_B66359A1013T_Horizontal` (ETD29, 13 pins, 5.08/25.4 mm, drill 1.6 mm)
- `Transformer_EPCOS_B66359J1014T_Vertical` (ETD29, 14 pins, 5.08/20.32 mm)
- `Transformer_Coilcraft_Q4434-B_Rhombus-T1311`, `Transformer_Myrra_EF20_7408x`, and toroid/EI mains types.

There are **no** PQ, RM, EFD, EQ, ER or EP THT footprints, and nothing for UA7962. `Transformer_SMD.pretty` has only small Pulse/Coilcraft/Würth parts. A custom footprint is needed for UA7962-AL (2 × 6, 5.0 mm / 17.5 mm, Ø1.5 mm), PQ26/25 (2 × 6, 3.81 mm in 3-pin groups, 25.4 mm rows, Ø0.8 pins -> about 1.1-1.2 mm drill) and EFD30 (2 × 6, 5.0 mm / 27.5 mm, Ø1.3 mm).

---

## 4. Output post-filter inductor (2.2-4.7 µH, ≥ 3 A sat, shielded SMD), LCSC/JLC

Data from jlcsearch [WEB]. **Which number is Isat and which is Irms** is not labelled in the LCSC description; the order below follows the usual pattern for molded parts [UNVERIFIED, check the datasheet].

| LCSC | MPN | L | DCR | Currents (desc.) | Size | Stock | Price |
|---|---|---|---|---|---|---|---|
| **C5189746** | CYA0630-2.2UH | 2.2 µH ±20 % | 15.5 mΩ | 10 A / 7 A | 7.2 × 6.6 mm molded | 24 249 | $0.171 |
| C5307627 | XR0630-2R2M | 2.2 µH | 15 mΩ | 10 A / 9.5 A | 7.0 × 6.6 mm molded | 7 604 | $0.073 |
| **C53462976** | SRG0530-4R7-M | 4.7 µH | 54 mΩ | 4.5 A / 5 A | 5.7 × 5.2 mm molded | 18 930 | $0.111 |
| C167294 | 0630CDMCCDS-4R7MC | 4.7 µH | 33 mΩ | 6.3 A / 6.8 A | 7 × 6.6 mm | 152 (low) | $0.316 |
| C438931 | CMLO0420H3R3MTT | 3.3 µH | 65 mΩ | 2.5 A / 3.5 A | 4 × 4 mm | 2 779 | $0.164 |

Pick:
- **C5189746 (2.2 µH)** gives the lowest loss: 1.5² × 15.5 mΩ ≈ 35 mW.
- **C53462976 (4.7 µH)** gives about 6 dB more attenuation in a smaller footprint (≈ 0.12 W).
- Pair either with a damped output capacitor so the post-filter LC does not peak inside the loop bandwidth.

## 5. Input DM filter inductor (~1 µH, ≥ 8 A sat, ≥ 5 A rms, shielded SMD)

| LCSC | MPN | L | DCR | Currents (desc.) | Size | Stock | Price |
|---|---|---|---|---|---|---|---|
| **C5189744** | CYA0630-1.0UH | 1 µH ±20 % | 7 mΩ | 12 A / 15 A | 7.2 × 6.6 mm molded | 18 160 | $0.171 |
| C5189750 | CYA0650-1.0UH | 1 µH | 5.6 mΩ | 12 A / 13 A | 7.2 × 6.6 mm (5 mm tall) | 2 291 | $0.173 |
| C2453010 | 0518CDMCCDS-1R0MC | 1 µH | 15 mΩ | 13.1 A / 7.5 A | 5.4 × 5.2 mm | 1 304 | $0.485 |
| C167226 | FXL1040-1R0-M | 1 µH | 3.3 mΩ | 19 A / 28 A | 11.5 × 10 mm | 284 | $0.261 |

Pick **C5189744**. Input current is about 3.9 A DC at 20.4 V (≈ 4.4 A with 10 % margin), giving about 0.13 W in the 7 mΩ DCR. An Isat of at least 12 A covers the start-up inrush. Add Middlebrook damping (R-C across the bulk cap or R in parallel with L).

---

## 6. Open points / to verify
1. Mouser stock/price for every part: not verifiable from here (site blocks bots). UA7962-AL seems to be sold only by Coilcraft Direct plus brokers.
2. UA7962-AL core loss at 250 kHz / 24 V: estimated only. Validate with a thermal test at 27.6 V / 72 W. Fall back to 300 kHz if the core runs hot.
3. Controller choice must allow 250-300 kHz and the reduced Lp (10 µH). Slope compensation must be sized accordingly.
4. ZB1368-AL (Coilcraft EFD25 from PMP22764: 24 V -> 56 V/1.25 A at 250 kHz) would be smaller than UA7962. It is a non-catalog part, so ask Coilcraft whether it can be sampled.
5. Ferroxcube PQ26/25 clip part number, and whether any gapped PQ26/25 (AL 400-630) can be bought in small quantities.

## 7. Downloaded datasheets (`research/ds/`)
- Coilcraft: `coilcraft_ua7962.pdf` (UA7962-AL), `coilcraft_ga3136.pdf`, `coilcraft_poe40q.pdf`, `coilcraft_poexxpr.pdf`, `coilcraft_poe_ep.pdf`, `coilcraft_Doc1496_POE_PD.pdf`, `coilcraft_transsel.pdf` (flyback selection guide incl. UA7962/GA3136/PA6582/NA6264)
- TI ref designs: `tidt115_PMP22764.pdf`, `PMP22764_TIDM847.pdf` (schematic), `PMP22764_TIDM848.pdf` (BOM, ZB1368-AL), `PMP7361_TIDRIY5_BOM.pdf`, `PMP20497_BOM.pdf`
- TDK cores/bobbins: `tdk_pq_26_25.pdf`, `tdk_pq_26_20.pdf`, `tdk_pq_32_20.pdf`, `tdk_pq_20_20.pdf`, `tdk_etd_29_16_10.pdf`, `tdk_efd_30_15_9.pdf`, `tdk_rm_10.pdf`, `tdk_rm_12.pdf`, `tdk_eq_30_8_20.pdf`, `tdk_er_28_17_11.pdf`
- TIW: `block_TEX-E_CU-TIW_100_0_60.pdf`

## Sources
- TI PMP22764 – https://www.ti.com/tool/PMP22764 (TIDT115, TIDM847/848)
- TI PMP7361 – https://www.ti.com/tool/PMP7361 ; PMP20497 – https://www.ti.com/tool/PMP20497
- Coilcraft UA7962 – https://www.coilcraft.com/pdfs/ua7962.pdf ; selection guide https://www.coilcraft.com/getmedia/5fa4fe6c-ae17-4b18-bace-f85f5a10504a/transsel.pdf
- Coilcraft PoE – https://www.coilcraft.com/pdfs/poe40q.pdf , https://www.coilcraft.com/pdfs/poexxpr.pdf , GA3136 https://www.coilcraft.com/pdfs/ga3136.pdf
- Octopart UA7962-AL – https://octopart.com/search?q=UA7962-AL
- TDK ferrite datasheets – https://www.tdk-electronics.tdk.com/inf/80/db/fer/<core>.pdf
- EFD30 gapped stock – https://www.digikey.co.uk/en/products/detail/tdk/B66423U0160K187/3914950 , https://ie.farnell.com/epcos/b66423u0160k187/ferritecore-n87-efd30-15-9-160nh/dp/2673499
- ETD29 gapped – https://buerklin.com/en/p/epcos/ferrite-cores/b66358g0500x187/83D5212
- Ferroxcube PQ26/25 bobbin – https://www.digikey.co.uk/en/products/detail/ferroxcube/CPV-PQ26-25-1S-12P-Z/7034232
- Block TEX-E – https://www.block.eu/en_EN/productversion/cu-tiw-100060 ; Block Litz at Bürklin – https://www.buerklin.com/en/p/block/winding-wires/cli-s-100-120/89F128
- Würth WE-FLEX isolation (500 VDC) – RS listing https://uk.rs-online.com/web/p/pulse-transformers/1633824
- LCSC/JLC data via https://jlcsearch.tscircuit.com/api/search
