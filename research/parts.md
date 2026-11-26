# Part selection: isolated 24 V -> 48 V / 72 W flyback (JLCPCB / LCSC)

Date: 2026-11-25. Sources: the JLC mirror `jlcsearch.tscircuit.com` (`/api/search` and the `/mosfets|capacitors|resistors|diodes|fuses/list.json` endpoints), the Infineon BSC070N10NS5, TI CSD19531Q5A, onsemi FSV10150V and MBRS4201T3G datasheets (downloaded and read), and KiCad stock footprints (`/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Footprints/.../footprints`). Every footprint named below was checked to exist there.

**Legend**
- Class: **B** = Basic, **P** = Preferred extended, **E** = Extended.
- Stock: the mirror figure on 2026-11-25. **n/i** means the part is in the mirror's catalogue but not in its search index, so no stock figure is available. Basic chip R/C are never indexed but are always stocked in the 100k+ range. Check n/i parts on jlcpcb.com before ordering.
- Price: the mirror's qty-1 USD unit price.
- *(unverified)*: a value from the LCSC description or from memory, not checked against the datasheet.

Design numbers used: Vin 20.4–27.6 V, Vds(max) about 72 V, Ipk about 9 A (limit 11–12 A), Ip,rms about 5.4 A, fsw 150 kHz, secondary diode reverse voltage about 103 V plus ringing, Io 1.5 A, 1500 VAC isolation.

---

## 1. Primary N-MOSFET (100 V)

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Primary switch (recommended)** | Infineon **BSC070N10NS5** | **C534364** | PG-TDSON-8 (SuperSO8 5x6) | Rds 6.0 typ / 7.0 max mΩ @10 V; 7.6 typ / 10.2 max @6 V; at 7.5 V about 6.6 typ / 8.5 max (interpolated); Qg 30 typ / 38 max nC; Qgd 6 nC; Qsw 11 nC; Coss 340 pF @50 V; Qoss 41 nC; Vgs(th) 2.2–3.8 V (3.0 typ); Vplateau 4.8 V; RthJC 1.5 K/W | 4478 | $0.58 | E | `Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm` (or `Package_TO_SOT_SMD:TDSON-8-1`) |
| Alternative, lower Rds | TI CSD19531Q5A | C2760462 | VSONP-8 5x6 | Rds 5.3 / 6.4 mΩ @10 V; 6.0 / 7.8 @6 V; Qg 37 / 48 nC; Qgd 6.6 nC; Coss 560–728 pF @50 V; **Qoss 97 nC**; Vth 2.2–3.3 V | 12052 | $1.27 | E | `Package_SON:VSONP-8-1EP_5x6_P1.27mm` |
| Alternative, older gen | Infineon BSC070N10NS3G | C501502 | TDSON-8 | 7 mΩ @10 V, Qg 42 nC, Coss 520 pF *(LCSC)* | 12666 | $0.67 | E | as BSC070N10NS5 |
| Cheap Chinese option | APG077N01G | C2840980 | PDFN-8 5x6 | 7.7 mΩ @10 V, Qg 30 nC, Coss 362 pF, Vth 3 V *(unverified)* | 15923 | $0.33 | E | `Package_TO_SOT_SMD:TDSON-8-1` (check the land pattern) |
| Not recommended (Qg 72 nC) | BSC040N10NS5 | C534334 | TDSON-8 | 4 mΩ, Qg 72 nC | 14442 | $1.18 | E | — |
| Not recommended (Rds too high) | CSD19534Q5A / CSD19537Q3 / BSC098N10NS5 | C114200 / C478469 / C534398 | 5x6 / 3.3x3.3 / 5x6 | 12.5–17.6 / 12.1 / 9.8 mΩ | 2267 / 3726 / 2212 | — | E | — |

**Why BSC070N10NS5**
- Conduction loss is about 5.4² × 7 mΩ × 1.5 (hot) ≈ 0.31 W. This is about the same as the CSD19531.
- Its Qoss is 41 nC against 97 nC, so the Coss loss is about 0.5·Qoss·V·f ≈ 0.16 W against about 0.38 W.
- Qgd is 6 nC, which gives fast transitions with 7.5 V drive.
- At 7.5 V drive, Rds is still under 9 mΩ max.

Toshiba TPH4R10ANL, TPH6R30ANL and TPN7R510NH, the onsemi NTMFS6H8xx parts, and NCE NCEP1580G/NCEP0178AG have no useful stock at JLC.

No Basic or Preferred 100 V power MOSFET exists in 5x6 or 3x3.

## 2. Secondary rectifier (Vr ≈ 103 V plus ringing, 1.5 A avg, 4.5 A peak)

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Output rectifier (recommended, 200 V margin)** | Vishay **V10P20-M3/86A** | **C784374** | TO-277A (SMPC) | 200 V 10 A TMBS; VF 0.98 V @10 A 25 °C *(LCSC)*; about 0.59 V @5 A *(Vishay headline; 125 °C value unverified)*; IFSM 180 A; IR 8.6 µA @200 V | 2534 | $0.63 | E | `Package_TO_SOT_SMD:TO-277A` |
| Output rectifier (lower VF, 150 V) | onsemi **FSV10150V** | C719814 | TO-277-3 (SMPC) | 150 V 10 A; VF ≤ 0.84 V @10 A (datasheet); IFSM 180 A; RθJA 40 °C/W on a large pad; ΨJL 5 °C/W at the cathode | 6103 | $0.65 | E | `Package_TO_SOT_SMD:TO-277A` (check the pinout) |
| Budget, SMC 200 V | onsemi MBRS4201T3G | C145187 | SMC | 200 V 4 A; VF ≤ 0.86 V @4 A 25 °C, ≤ 0.61 V @4 A 150 °C (datasheet); RθJL 11 °C/W | 5077 | $0.47 | E | `Diode_SMD:D_SMC` |
| Budget generic | SS5200C | C43515 | SMC | 200 V 5 A, 0.85 V @5 A, IR 1 mA @200 V (hot leakage is high) *(unverified)* | 19294 | $0.13 | E | `Diode_SMD:D_SMC` |
| Budget generic, 150 V | SS5150C | C65015 | SMC | 150 V 5 A, 0.85 V @5 A *(unverified)* | 82157 | $0.12 | E | `Diode_SMD:D_SMC` |
| PowerDI-5 option | Diodes PDS3200Q-13 | C397956 | PowerDI-5 | 200 V 3 A, 0.88 V @6 A, IFSM 180 A | 1926 | $0.36 | E | `Diode_SMD:D_PowerDI-5` |
| **Ultrafast alternative (Preferred)** | ES5DC | **C18199144** | SMC | 200 V 5 A, trr 35 ns, VF 1.0 V @5 A, IFSM 150 A | 45472 | $0.076 | **P** | `Diode_SMD:D_SMC` |

**Notes**
- Expected loss is about 0.65 V × 1.5 A ≈ 1.0 W with the Schottky, or about 1.4 W plus recovery loss with ES5DC.
- TO-277A has the best thermal path. Use a large cathode pad with vias.
- The 150 V parts leave only about 30 % margin over 103 V before ringing, so a 200 V part is safer. Use an RC snubber across the diode in either case (see the snubber capacitors in section 6).
- The Vishay V8PAM15, V10PM15 and V10P15, ST STPS10150 and STPS5H100, and NRVTS parts have no useful JLC stock.
- Cj figures were not extracted (*unverified*). Expect about 300–500 pF @4 V for 10 A TMBS parts.

## 3. Optocoupler (feedback plus output OVP, 2 pcs)

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Feedback and OVP opto (recommended)** | Lite-On **LTV-817S-TA1-C** | **C109227** | SMD-4P (DIP-4 gull-wing) | 5 kVrms; CTR rank C 200–400 % @5 mA; Vceo 35 V; external creepage about 7 mm *(unverified)* | 310449 | $0.075 | **B** | `Package_DIP:SMDIP-4_W9.53mm` (the KiCad LTV-817S symbol default) |
| CTR 130–260 % option | Everlight EL817S1(B)(TU)-F | C63268 | SOP-4 2.54 (S1 low-profile form) | 5 kV, CTR 130–260 % | 309882 | $0.042 | E | check the land pattern; `Package_DIP:SMDIP-4_W9.53mm` *(unverified for S1 form)* |
| CTR 130–260 % option | LTV-817S-TA1-B | C109226 | SMD-4P | 5 kV, CTR 130–260 % | 105732 | $0.084 | E | `Package_DIP:SMDIP-4_W9.53mm` |
| Small, lower isolation | LTV-217-B-G | C115450 | SOP-4 175 mil | 3.75 kV, CTR rank B; creepage < 5 mm | 510861 | $0.075 | B | `Package_SO:SOP-4_4.4x2.6mm_P1.27mm` |

Use the Basic LTV-817S-TA1-C for both positions. The higher CTR only means a lower LED current; set the pull-up and bias accordingly.

## 4. Shunt reference

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **TL431 (feedback, and an accurate OVP)** | CJ **CJ431** | **C3113** | SOT-23 | 2.5–36 V, ±0.5 %, Ika min 1 mA, 50 ppm/°C | 438728 | $0.041 | **B** | `Package_TO_SOT_SMD:SOT-23` (check the CJ431 pin order against the symbol) |
| Alternative | TI TL431BIDBZR | C41283 | SOT-23-3 | ±0.5 %, −40…85 °C | 98605 | $0.075 | E | `Package_TO_SOT_SMD:SOT-23` |

**Note:** Vka(max) is 36 V. The cathode node sees Vout − V_LED − I·R, and when the 431 is off (start-up, overshoot) it rises towards 48 V or more. Feed the opto LED and TL431 from a clamped rail. Two ways to build it:
- BZT52C12S (P, C19077447) and MMBT5551 (B, C2145) as an emitter follower.
- A series zener.

This is the usual "Vout > 36 V" TL431 arrangement. A second CJ431 with a divider gives a tighter OVP trip (about 56 V ±1 %) than a 56 V zener (±5–7 %).

## 5. Y capacitor across the isolation barrier (1–2.2 nF, 1500 VAC hipot)

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Certified Y2 (recommended if a certified cap is required)** | CY2222MD1IEF46J2A8 | **C2761720** | THT disc, P = 7.5 mm | 2.2 nF, 250 VAC Y2 (CQC/UL/VDE/ENEC) | 218914 | $0.031 | E | `Capacitor_THT:C_Disc_D7.5mm_W5.0mm_P7.50mm` (check the body diameter) |
| Certified Y2, 2.2 nF | Y26F1E222M | C332371 | THT disc, P = 7.5 mm | 2.2 nF 250 VAC Y2 | 65596 | $0.025 | E | same |
| Certified Y2, 1 nF | KEMET C43Q1102K40C000 | C5160428 | THT, P = 10 mm | 1 nF 300 VAC Y2 | 4471 | $0.13 | E | `Capacitor_THT:C_Disc_D7.5mm_W5.0mm_P10.00mm` *(check the body)* |
| **SMD, functional (not Y-certified)** | CC1808KKX7REBB102 | **C577300** | 1808 | 1 nF 3 kV DC X7R; covers 1500 VAC (2.12 kV pk) hipot electrically | 15634 | $0.44 | E | `Capacitor_SMD:C_1808_4520Metric` |
| SMD X1/Y2 certified | Vishay VJ2008Y102KXUSTX1 | C2167814 | 2008 | 1 nF 250 VAC X1/Y2 | 342 | $1.68 | E | no stock footprint (custom 2008) |
| SMD X1/Y2 4.7 nF | SCC2220X472K502T | C340311 | 2220 | 4.7 nF X1/Y2 | 422 | $0.71 | E | `Capacitor_SMD:C_2220_5750Metric` |

**Notes**
- A Y2 capacitor routine test is 1500 VAC, which matches the requirement.
- The Murata GA3 safety MLCCs (GA343/GA352/GA355) are not stocked at JLC.
- The Basic C9196 (1 nF 2 kV 1206) is **not** enough for 1500 VAC, since its peak is 2.12 kV.
- Keep about 4 mm creepage under and around the Y capacitor.

## 6. Ceramic capacitors

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Input bulk MLCC (recommended, all Basic)** | Samsung CL31A106KBHNNNE | **C13585** | 1206 | 10 µF 50 V X5R; about 3–4 µF at 27 V; ripple rating about 2–3 A @100–300 kHz per part *(unverified, no datasheet rating)* | n/i (B) | $0.13–0.18 | **B** | `Capacitor_SMD:C_1206_3216Metric` |
| Input MLCC, X7R | 1206B475K500NT | C29823 | 1206 | 4.7 µF 50 V X7R | n/i (B) | $0.07 | B | `Capacitor_SMD:C_1206_3216Metric` |
| Input MLCC, 1210 X7R | Murata GRM32ER71H106KA12L / Samsung CL32B106KBJNFNE | C77102 / C18739 | 1210 | 10 µF 50 V X7R; Murata SimSurfing gives about 4 A @100 kHz for a 20 °C rise *(unverified)* | n/i | $0.37 / $0.66 | E | `Capacitor_SMD:C_1210_3225Metric` |
| Input MLCC alternative | FCC1206X106K500HT | C7467044 | 1206 | 10 µF 50 V X5R | 130147 | $0.23 | E | 1206 |
| **Output MLCC 2.2 µF 100 V** | Samsung CL32B225KCJVPNE | **C2803392** | 1210 | 2.2 µF 100 V X7R; about 1–1.2 µF at 48 V | 1041 | $0.18 | E | `Capacitor_SMD:C_1210_3225Metric` |
| Output MLCC alternatives | CL32B225KCJSNNE / TDK HMK325B7225KN-T | C55151 / C92775 | 1210 | 2.2 µF 100 V X7R | n/i | $0.23 / $0.14 | E | 1210 |
| Output MLCC 4.7 µF 100 V | Taiyo Yuden HMK325C7475KM-PE / Murata GRM32DC72A475KE01L | C385987 / C437566 | 1210 | 4.7 µF 100 V X7S | n/i | $0.17 / $0.64 | E | 1210 |
| Output HF decoupling (48 V) | Samsung CL21B104KCFNNNE | C28233 | 0805 | 100 nF 100 V X7R | n/i (B) | $0.016 | **B** | `Capacitor_SMD:C_0805_2012Metric` |
| **Snubber C, primary and secondary** | 1206B102K202NT | **C9196** | 1206 | 1 nF 2 kV X7R; use 2 in parallel for 2.2 nF | n/i (B) | $0.037 | **B** | `Capacitor_SMD:C_1206_3216Metric` |
| Snubber C alternative | Samsung CL31B102KGFNNNE | C35216 | 1206 | 1 nF 500 V X7R | n/i (P) | $0.053 | P | 1206 |
| Snubber 2.2 nF | 1206B222K102NT / 0805B222K251NT | C9191 / C68820 | 1206 / 0805 | 2.2 nF 1 kV / 250 V X7R | n/i | $0.03 / $0.008 | E | 1206 / 0805 |
| Snubber 1 nF 1 kV 0805 | FCC0805B102K102FT | C5137645 | 0805 | 1 nF 1 kV X7R | 76586 | $0.023 | E | 0805 |
| 50 V small caps | see section 14; also 1 µF 50 V X7R 1206 C1848 (B), 2.2 µF 50 V X7R 1206 C50254 (B), 10 µF 50 V X5R 0805 GRM21BR61H106KE43L C440198 (B) | | | | | | B | |

**Sizing hints**
- **Input:** 6–8 × C13585 in parallel share about 4 A rms, about 0.6 A each, with 20–25 µF effective. Add about 0.5 A to the bulk electrolytic.
- **Output:** for < 50 mVpp ripple at about 4.5 A secondary peak, ESR has to stay under 10 mΩ. Use 6–8 × 2.2 µF/100 V (about 8 µF effective) plus the hybrid caps from section 7.
  - Better: a small LC post-filter, for example 1–2.2 µH plus 2 × 2.2 µF.

## 7. Bulk electrolytic / hybrid capacitors

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Input bulk (recommended, 50 V)** | Panasonic **EEE-FT1H221AP** | **C178594** | SMD 10x10.2 (check: FT 220 µF/50 V is case G) | 220 µF 50 V, ESR 0.18 Ω @100 kHz, 670 mA @100 kHz, 2000 h/105 °C | 25173 | $0.57 | E | `Capacitor_SMD:CP_Elec_10x10` |
| Input bulk, cheap (35 V only) | Lelon GVZ1V227M0810CNVC | C2983389 | 8x10.5 | 220 µF 35 V, 170 mΩ, 0.6 A @100 kHz | 8058 | $0.10 | E | `Capacitor_SMD:CP_Elec_8x10.5` |
| Input bulk, 35 V Rubycon | 35TZV330M10X10.5 | C88796 | 10x10.5 | 330 µF 35 V, 0.51 A @120 Hz | 32233 | $0.28 | E | `Capacitor_SMD:CP_Elec_10x10.5` |
| Input hybrid (low ESR) | Chemi-Con HHXC500ARA101MJA0G / Panasonic EEH-ZA1H101V | C3008515 / C454363 | 10x10.5 | 100 µF 50 V hybrid, 25–28 mΩ, 1.6–2.0 A @100 kHz | n/i | $0.64 / $1.21 | E | `Capacitor_SMD:CP_Elec_10x10.5` |
| **Output low-ESR (recommended, 2 pcs)** | Panasonic **EEH-ZA1K220P** | **C454663** | 8x10.2 | Hybrid 22 µF **80 V**, 45 mΩ, 1.55 A @100 kHz, 10000 h/105 °C | 1593 | $0.58 | E | `Capacitor_SMD:CP_Elec_8x10` |
| **Output bulk / hold-up** | Lelon **VKME1651K221MV** | **C487415** | 10x16.5 | 220 µF **80 V**, 1.04 A @100 kHz, 10000 h/105 °C, ESR not listed | 5851 | $0.41 | E | No 10x16.5 stock footprint. Use the `CP_Elec_10x10.5` land (same 10 mm-can pads), checked against the Lelon drawing, with a 16.5 mm height. |
| Output bulk alternative | Lelon VKML1451K221MV | C487416 | 12.5x14.5 | 220 µF 80 V, 1.04 A | 4802 | $0.56 | E | no 12.5 mm stock footprint |
| Output hybrid 63 V (low stock) | Panasonic EEH-ZS1J151V | C542495 | 10x16.8 | 150 µF 63 V, about 15 mΩ | 436 | $1.61 | E | as above |
| Output hybrid 63 V (n/i) | Chemi-Con HHXC630ARA820MJA0G / Sunlord-style 118EC243 | C2161798 / C5355878 | 10x10.5 | 82 / 100 µF 63 V, 30 mΩ, 1.4 A | n/i | $0.62 / $0.52 | E | `CP_Elec_10x10.5` |

**Notes**
- Rate the input bulk for 50 V. The SMBJ30A clamp reaches about 48 V during a surge (see section 10).
- Few 63 V polymer or hybrid parts are in stock at JLC. Rubycon PJV/PHV, the HHXC630 parts and EEH-ZA1J are mostly n/i, so check jlcpcb.com.
- Output secondary ripple current is about 2.2–2.5 A rms. Split it across the MLCC bank and 2 × EEH-ZA1K220P.

## 8. Current sense and clamp resistors

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Rsense 4 mΩ (recommended)** | Ralec **RLP25FEGR004** | **C459681** | 2512 | 4 mΩ 1 % 3 W, 50 ppm/°C; P ≈ 5.4² × 4 m = 0.12 W; 11–12 A gives 44–48 mV | 14161 | $0.070 | E | `Resistor_SMD:R_2512_6332Metric` |
| Rsense 4 mΩ (Yageo) | Yageo PA2512FKF7W0R004E | C326588 | 2512 | 4 mΩ 1 % 2 W | 9305 | $0.10 | E | same |
| Rsense 3 mΩ | YLRY12-3-3F / HoYLR2512-3W-3mR-1% | C20608765 / C5375459 | 2512 | 3 mΩ 1 % 3 W | 46173 / 53243 | $0.057 / $0.052 | E | same |
| Rsense 3 mΩ (Yageo) | Yageo PA2512FKF7W0R003E | C723728 | 2512 | 3 mΩ 1 % 2 W | 10600 | $0.12 | E | same |
| Rsense 5 mΩ | Ralec RLP25FEGMR005 | C393074 | 2512 | 5 mΩ 1 % 3 W | 182018 | $0.066 | E | same |
| Rsense 2 mΩ | HoLLR2512-3W-2mR-1% | C2994640 | 2512 | 2 mΩ 1 % 3 W | 184725 | $0.070 | E | same |
| **RCD clamp R, 2 × 2512 in parallel** | UniOhm 25121WJ0472T4E | **C33178** | 2512 | 4.7 kΩ 5 % 1 W 200 V | 31822 | $0.023 | E | `Resistor_SMD:R_2512_6332Metric` |
| RCD clamp R, lower value | RC-12K182JT | C304646 | 2512 | 1.8 kΩ 5 % 1 W | 4173 | $0.025 | E | same |
| RCD clamp R | Yageo RC2512JK-7W3K3L | C6639409 | 2512 | 3.3 kΩ 1 W (Yageo "7W" = power-boost) *(unverified)* | 5115 | $0.079 | E | same |
| RCD clamp R, 1206 Basic (small loads) | 1206W4F4701T5E / 1206W4F1002T5E | C17936 / C17902 | 1206 | 4.7k / 10k 0.25 W 200 V | n/i (B) | $0.008 | B | `Resistor_SMD:R_1206_3216Metric` |

**RCD clamp sizing:** P ≈ ½·Llk·Ipk²·f·Vc/(Vc − Vor). For Llk = 0.3 µH, Ipk = 9 A, Vc ≈ 45 V and Vor ≈ 28 V, that is about 4 W. Size R as Vc²/P, which comes out at 0.5–1 kΩ.

Keep Llk under 1 % of Lp, or use the RCD-Zener clamp (section 9) so the dissipation is split. If the clamp really is 1–2 W, 2 × 2512 1 W at 2.2 kΩ to 4.7 kΩ is fine.

## 9. Primary clamp diode and TVS (RCD or RCD-Zener clamp)

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Clamp diode (recommended)** | ES2D | **C18199161** | SMA | 200 V 2 A, trr 35 ns, IFSM 50 A | 45688 | $0.025 | **P** | `Diode_SMD:D_SMA` |
| Clamp diode, 1 A | ES1D | C18199158 | SMA | 200 V 1 A, 35 ns | 182556 | $0.018 | P | `Diode_SMD:D_SMA` |
| Clamp diode, SOD-123FL | ES1DW | C18199155 | SOD-123FL | 200 V 1 A, 35 ns | 196157 | $0.013 | P | `Diode_SMD:D_SOD-123F` |
| Clamp diode, 3 A | ES3DC | C18199164 | SMC | 200 V 3 A, 35 ns | 45616 | $0.076 | P | `Diode_SMD:D_SMC` |
| Clamp diode (onsemi) | MURS120T3G | C36610 (C5296729 alt) | SMB | 200 V 1–2 A, 35 ns, IFSM 40 A | 67568 | $0.137 ($0.043) | E | `Diode_SMD:D_SMB` |
| **Zener/TVS for RCD-Zener clamp** | SMBJ33A | C5331116 | SMB | 33 V standoff, VBR 36.7 V, Vc 53.3 V @11.3 A, 600 W; gives Vds ≈ 27.6 + about 45–53 ≈ 75–81 V | 2749 | $0.040 | E | `Diode_SMD:D_SMB` |
| Clamp TVS, SMA | Diodes SMAJ36A-13-F | C134983 | SMA | 36 V standoff, VBR 40 V, Vc 58.1 V, 400 W | 7422 | $0.12 | E | `Diode_SMD:D_SMA` |

The clamp diode sees Ipk (9–12 A) for tens of ns at each turn-off, so use the 2 A ES2D or MURS120 rather than a 1 A part.

The TVS in an RCD-Zener clamp dissipates the leakage energy. At 1–2 W average, put the SMB on a copper pad, or move to an SMC TVS.

## 10. Input protection

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Input TVS (recommended)** | SMBJ30A (ElecSuper) | **C5249627** | SMB | 30 V standoff, VBR 33.3 V, Vc 48.4 V @12.4 A, 600 W | n/i | $0.045 | E | `Diode_SMD:D_SMB` |
| Input TVS alternatives | SMBJ30A (Jingdao / Yenji / Bourns) | C116960 / C127564 / C3720247 | SMB | same | n/i | $0.077 / $0.067 / $1.67 | E | `Diode_SMD:D_SMB` |
| Input TVS, 1.5 kW | SMCJ30A | C4154618 / C408374 | SMC | 30 V, Vc 48.4 V @31 A | n/i | $0.11 / $0.16 | E | `Diode_SMD:D_SMC` |
| Input TVS, in stock (indexed) | SMBJ33A | C5331116 | SMB | 33 V standoff, Vc 53.3 V | 2749 | $0.040 | E | `Diode_SMD:D_SMB` |
| Bidirectional option (at the connector, before the reverse-polarity FET) | SMBJ30CA | C5249609 | SMB | 30 V bidirectional | 1081 | $0.045 | E | `Diode_SMD:D_SMB` |
| **Fuse 8 A slow-blow (recommended)** | Jinrui JFC2410-1800TS | **C136390** | 2410 (6125) | 8 A time-lag, 125 V, 50 A interrupt | 6795 | $0.079 | E | `Fuse:Fuse_Littelfuse-NANO2-451_453` (2410 land; check the pad size) |
| Fuse 8 A slow-blow (Littelfuse) | Littelfuse 0452008.MRL (NANO2 452) | C151121 | 2410 | 8 A slow, 60–72 V | 1275 | $0.50 | E | `Fuse:Fuse_Littelfuse-NANO2-451_453` |
| Fuse 7–8 A fast, 1206 | JFC1206-1700FS / JFC1206-1800FS | C136352 / C136353 | 1206 | 7 A / 8 A 32 V fast | 13913 / 48311 | $0.073 / $0.074 | E | `Fuse:Fuse_1206_3216Metric` |
| **Reverse-polarity P-FET (recommended)** | AOS **AO4485** | **C5183843** | SOP-8 | −40 V, 12 mΩ @10 V *(LCSC; AOS datasheet max about 15 mΩ, unverified)*, 11 A; about 0.2–0.3 W at 4 A | 11789 | $0.19 | E | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` |
| P-FET, PDFN 5x6 | APM AP40P04G | C5443713 | PDFN-8 5x6 | −40 V 10 mΩ 40 A *(unverified)* | 5242 | $0.24 | E | `Package_TO_SOT_SMD:TDSON-8-1` *(check)* |
| P-FET, DPAK | Diodes DMP4010SK3Q-13 | C5359358 | TO-252 | −40 V 9.9 mΩ 50 A | 9430 | $0.64 | E | `Package_TO_SOT_SMD:TO-252-2` |
| P-FET, best Rds | Vishay SI7155DP | C2927416 | PowerPAK SO-8 | −40 V 4.6 mΩ @4.5 V | 3472 | $1.99 | E | `Package_SO:PowerPAK_SO-8_Single` |
| **Vgs clamp zener 15 V** | BZT52C15S | **C19077448** | SOD-323 | 15 V 200 mW | 304275 | $0.020 | **P** | `Diode_SMD:D_SOD-323` |
| Ideal-diode controller (option) | TI LM74700QDBVRQ1 | C2941042 | SOT-23-6 | 3.2–65 V, 20 mV regulation, external N-FET | 7810 | $1.06 | E | `Package_TO_SOT_SMD:SOT-23-6` |
| N-FET for LM74700 | onsemi NTMFS5C430NLT1G | C194661 | DFN5 (SO-8FL) | 40 V 1.4 mΩ | 158355 | $0.57 | E | `Package_TO_SOT_SMD:TDSON-8-1` *(check the SO-8FL land)* |
| Controller with OVP cut-off (option) | TI LM74502DDFR | C3236215 | SOT-23-8 | Back-to-back N-FET controller, reverse polarity plus adjustable OVP | 12140 | $1.23 | E | `Package_TO_SOT_SMD:TSOT-23-8` (LM74502 DDF package) |
| (other) | TI LM74610QDGKRQ1 | C2649431 | VSSOP-8 | zero-Iq ideal diode | 2561 | $1.63 | E | `Package_SO:VSSOP-8_3x3mm_P0.65mm` |

### Recommendation for section 10
Use the **P-FET: AO4485 + BZT52C15S + 100 k gate resistor (0603 B)**.
- At 4 A it loses about 0.25 W, about 0.3 % of 72 W, and costs about $0.21. LM74700 + N-FET costs about $1.6 and needs 2 more extended parts.
- Order: connector → fuse → P-FET → TVS → bulk. A unidirectional TVS ahead of the FET would conduct on reverse polarity and blow the fuse. If you want the TVS at the connector, use SMBJ30CA.

**Watch-out:** during a surge the input sits at the SMBJ30A clamp (about 48 V). The switch then sees about 48 + 45 = 93 V, close to its 100 V rating. Three ways to handle it:
- Use the controller's input OVP or UVLO to stop switching above about 30 V.
- Use LM74502 with OVP to disconnect the converter.
- Accept the reduced margin.

## 11. Output protection and small signal

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **OVP zener 56 V (±5 %)** | BZT52C56 | **C523829** | SOD-123 | 56 V, 53.2–58.8 V, 500 mW | 5349 | $0.016 | E | `Diode_SMD:D_SOD-123` |
| OVP zener 56 V (wider tolerance) | BZT52C56 | C2932757 | SOD-123 | 52–60 V | 16873 | $0.016 | E | same |
| OVP zener 51 V (+ opto LED ≈ 52.5–55 V) | BZT52C51 | C545391 | SOD-123 | 48–54 V | 25572 | $0.021 | E | same |
| OVP zener 47 V | BZT52C47 | C22399887 | SOD-123 | 44–50 V | 6288 | $0.016 | P | same |
| **Output TVS** | SMBJ51A | **C284023** | SMB | 51 V standoff (no conduction at 48–50 V), VBR 56.7 V min, Vc 82.4 V @7.3 A | 9309 | $0.041 | E | `Diode_SMD:D_SMB` |
| Output TVS, higher margin | SMBJ60A-13-F | C135090 | SMB | 60 V standoff, Vc 96.8 V | 484 | $0.15 | E | `Diode_SMD:D_SMB` |
| NPN, high voltage (48 V side) | MMBT5551 | **C2145** | SOT-23 | 160 V 600 mA | 2405082 | $0.015 | **B** | `Package_TO_SOT_SMD:SOT-23` |
| PNP, high voltage (48 V side) | MMBT5401 | **C8326** | SOT-23 | 150 V 600 mA | 686760 | $0.015 | **B** | same |
| NPN, low voltage | MMBT3904 | **C20526** | SOT-23 | 40 V 200 mA | 4030050 | $0.011 | **B** | same |
| PNP, low voltage | MMBT3906 | C7420354 | SOT-23 | 40 V 200 mA | 499700 | $0.012 | P | same |
| NPN, BC847 | BC847B | C20069135 | SOT-23 | 45 V 100 mA | 108987 | $0.012 | P | same |
| Zener 12 V | BZT52C12S / BZT52C12 | C19077447 / C19077410 | SOD-323 / SOD-123 | 12 V | 994136 / 312761 | $0.018 / $0.017 | P | `Diode_SMD:D_SOD-323` / `D_SOD-123` |
| Zener 15 V | BZT52C15S / BZT52C15 | C19077448 / C19077412 | SOD-323 / SOD-123 | 15 V | 304275 / 479189 | $0.020 / $0.018 | P | same |

**Output TVS limitation:** a TVS cannot hold a "57 V max" downstream limit. SMBJ51A starts conducting at 56.7–62.7 V and clamps at 65–80 V under real current. Use it only for transient energy.

Use the opto OVP for real protection. A CJ431 OVP at about 56–57 V is better than the ±5 % zener. Check the abs-max of the PSE controller: many 4-port PoE PSEs allow 70–80 V on VPWR.

On the 48 V side use MMBT5551/5401 (Basic), not 3904/3906 (40 V).

## 12. Connectors

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Input (recommended)** | AMASS XT30PW-M30.G.Y | **C431092** | THT right-angle | 15 A, 500 VDC, keyed (mates XT30 female) | 91565 | $0.38 | E | `Connector_AMASS:AMASS_XT30PW-M_1x02_P2.50mm_Horizontal` |
| **Output (recommended)** | VH-2A (JST VH clone) | **C722829** | THT vertical, P = 3.96 mm | 7 A 250 V, polarised friction lock | 67451 | $0.026 | E | `Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical` |
| Output, right angle | VH3.96-2P WZ | C5379879 | THT right-angle 3.96 | 7 A | 65158 | $0.036 | E | `Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal` *(check)* |
| Screw terminal 5.0 mm (either side) | KF127-5.0-2P | C474904 | THT, P = 5.0 | 15 A 250 V | 7366 | $0.12 | E | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal` *(check hole and body)* |
| Screw terminal 5.0 mm | DB128V-5.0-2P-GN-S / XY126V-5.0-2P | C395860 / C557646 | THT, P = 5.0 | 16 A / 10 A | 6957 / 17112 | $0.17 / $0.095 | E | same |
| Screw terminal 3.81 mm (output only) | DB301V-3.81-2P-GN-S | C2826458 | THT, P = 3.81 | 7 A 300 V | 13539 | $0.13 | E | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1-2-3.81_1x02_P3.81mm_Horizontal` |
| XT30 vertical alternative | XT30UPB-M | C428721 | THT vertical | 15 A | 52770 | $0.26 | E | `Connector_AMASS:AMASS_XT30UPB-M_1x02_P5.0mm_Vertical` |

KF301 and DG301 are not stocked under those names. DB/XY/KF127 are the equivalents.

All connectors are THT. Either JLC hand-solders them (labour fee) or you fit them yourself.

## 13. Status LED (output good)

| Function | MPN | LCSC | Package | Key specs | Stock | Price | Class | KiCad footprint |
|---|---|---|---|---|---|---|---|---|
| **Status LED, 0603 Basic** | KT-0603R (red) | **C2286** | 0603 | 615–630 nm, 20 mA, 300 mcd | 8671040 | $0.007 | **B** | `LED_SMD:LED_0603_1608Metric` |
| 0603 Basic, white | KT-0603W | C2290 | 0603 | 2.6–3.1 V, 360 mcd @5 mA | 2297289 | $0.012 | B | same |
| Green 0603 (not Basic) | KT-0603G | C12624 | 0603 | 525 nm, 3.1 V | 160825 | $0.012 | E | same |
| Green, Basic but 0805 | KT-0805G | C2297 | 0805 | 525 nm | 2909610 | $0.016 | B | `LED_SMD:LED_0805_2012Metric` |

No green 0603 LED is Basic. Use KT-0805G (Basic) for green, or KT-0603R.

## 14. Basic R/C families (all Basic, stock in the 100k+ range; the mirror does not index chip R/C stock)

| Value | MPN | LCSC |
|---|---|---|
| 0603 1 kΩ 1 % | 0603WAF1001T5E | C21190 |
| 0603 2.2 kΩ 1 % | 0603WAF2201T5E | C4190 |
| 0603 4.7 kΩ 1 % | 0603WAF4701T5E | C23162 |
| 0603 10 kΩ 1 % | 0603WAF1002T5E | C25804 |
| 0603 20 kΩ 1 % | 0603WAF2002T5E | C4184 |
| 0603 47 kΩ 1 % | 0603WAF4702T5E | C25819 |
| 0603 100 kΩ 1 % | 0603WAF1003T5E | C25803 |
| 0603 100 Ω 1 % | 0603WAF1000T5E | C22775 |
| 1206 10 Ω 1 % 0.25 W | 1206W4F100JT5E | C17903 |
| 1206 22 Ω 1 % 0.25 W | 1206W4F220JT5E | C17958 |
| 1206 1 kΩ / 4.7 kΩ / 10 kΩ / 100 kΩ / 1 MΩ (200 V, for 48 V dividers) | 1206W4F1001/4701/1002/1003/1004T5E | C4410 / C17936 / C17902 / C17900 / C17927 |
| 0603 100 nF 50 V X7R | CC0603KRX7R9BB104 | C14663 |
| 0603 1 µF 50 V X5R | CL10A105KB8NNNC | C15849 |
| 0603 4.7 µF **16 V** X5R (no Basic 25 V 0603) | CL10A475KO8NNNC | C19666 |
| 0805 4.7 µF 25 V X5R (Basic substitute for 25 V) | CL21A475KAQNNNE | C1779 |
| 0603 10 nF 50 V X7R | 0603B103K500NT | C57112 |
| 0603 1 nF 50 V X7R | CL10B102KB8NNNC | C1588 |
| 0805 10 µF 25 V X5R | CL21A106KAYNNNE | C15850 |
| 0805 1 µF 50 V X7R | CL21B105KBFNNNE | C28323 |
| 0805 100 nF 100 V X7R | CL21B104KCFNNNE | C28233 |
| 1206 10 µF 50 V X5R | CL31A106KBHNNNE | C13585 |
| 1206 4.7 µF 50 V X7R | 1206B475K500NT | C29823 |
| 1206 1 nF 2 kV X7R | 1206B102K202NT | C9196 |

---

## Summary of recommended BOM lines

| Function | Part | LCSC | Class |
|---|---|---|---|
| Primary FET | BSC070N10NS5 | C534364 | E |
| Output rectifier | V10P20-M3/86A (alternatives: FSV10150V C719814, ES5DC C18199144 P) | C784374 | E |
| Opto ×2 | LTV-817S-TA1-C | C109227 | B |
| TL431 (×1, or ×2 with the OVP) | CJ431 | C3113 | B |
| Y capacitor | CY2222MD1IEF46J2A8 (THT Y2) or C577300 1808 3 kV (SMD) | C2761720 / C577300 | E |
| Input MLCC | CL31A106KBHNNNE ×6–8 | C13585 | B |
| Output MLCC | CL32B225KCJVPNE ×6–8 | C2803392 | E |
| Snubber C | 1206B102K202NT | C9196 | B |
| Input bulk | EEE-FT1H221AP | C178594 | E |
| Output caps | EEH-ZA1K220P ×2 + VKME1651K221MV ×1 | C454663 / C487415 | E |
| Rsense | RLP25FEGR004 (4 mΩ) | C459681 | E |
| Clamp R | 25121WJ0472T4E ×2 | C33178 | E |
| Clamp diode | ES2D | C18199161 | P |
| Clamp TVS (RCD-Z option) | SMBJ33A | C5331116 | E |
| Input TVS | SMBJ30A | C5249627 (n/i) | E |
| Fuse | JFC2410-1800TS 8 A T | C136390 | E |
| Reverse-polarity FET + clamp | AO4485 + BZT52C15S | C5183843 / C19077448 | E / P |
| OVP zener / TVS | BZT52C56 / SMBJ51A | C523829 / C284023 | E |
| HV transistors | MMBT5551 / MMBT5401 | C2145 / C8326 | B |
| Connectors | XT30PW-M (input), VH-2A (output) | C431092 / C722829 | E (THT) |
| LED | KT-0603R | C2286 | B |

There are about 20 extended part types. At $3.07 each in Economic assembly that is about $60 in loading fees.

Ways to cut the count:
- Use ES5DC (P) instead of V10P20.
- Use SMBJ33A for both the clamp TVS and the input TVS (Vc 53 V; check the FET margin).
- Drop the output hybrid capacitors if the MLCC bank plus LC post-filter meets the ripple target.
