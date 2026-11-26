# 48V_Supply: independent schematic review (rev A, draft 1)

Date: 2026-11-25. Reviewed: `pcb/pcb.kicad_sch` and the power, ctrl, sec and fb sheets, `pcb.kicad_sym`, `pcb.pretty/`, and the stock KiCad 10.0.8 footprints. They were checked against PLAN.md rev 2 §4/§6, calc/CALCULATIONS.md, the LM5156/LM51561 datasheet (SNVSBI6), PMP22764, and vendor datasheets fetched for the CJ431 and the XT30PW-M.
Scratch outputs are in `review_scratch/sch/`: `net.xml`, `net.json`, `erc.json`, `lcsc_check.txt`, `svg/*.png`, and the downloaded datasheets.

## Verdict

**The connectivity is correct. One P1 must be fixed before F8.**

- Every PLAN §6 reference, pin and net matches KiCad's exported netlist, which I parsed independently of `check_plan.py`.
- PGND and SGND are separate nets. Only T1, U4, U5, C18 and C19 bridge the barrier.
- ERC reports 0 errors and 0 warnings.
- All 62 LCSC numbers resolve to the right value and package.
- **P1:** the XT30 input connector J1 is wired to the opposite polarity of its footprint's +/− marks.
- **P2 (should fix):**
  - the COMP clamp current is close to its absolute maximum;
  - the PLAN net names are missing, so net classes and the isolation rules cannot key on them;
  - R6 (DNP) is too small for its documented fit-out value.

---

## P1: wrong, will not work as drawn

### P1-1 J1 (XT30PW-M) polarity is reversed against the footprint marks
- **Schematic:** J1.1 = VIN_RAW (+), J1.2 = PGND. The netlist has `Net-(J1-Pin_1)` = F1.1 + J1.1, and `PGND` includes J1.2.
- **Footprint:** `Connector_AMASS:AMASS_XT30PW-M_1x02_P2.50mm_Horizontal` (stock, KiCad 10.0.8):
  - pad "1" is at (0, 0); `fp_text "-"` sits beside it at (3, 0);
  - pad "2" is at (−5, 0); `fp_text "+"` sits beside it at (−8, 0).

  So the library marks **pad 2 = +, pad 1 = −**, and the board silk will print "−" next to VIN_RAW.
- **Consequence:**
  - A lead wired per the silk, or per the XT30 keying the footprint encodes, puts −24 V on VIN_RAW. Q2 blocks it, so nothing is damaged, but the board does not start.
  - If someone "fixes" this by trusting the silk on one board and the schematic on another, the confusion stays.
  - SCHEMATIC_NOTES already flags "check + polarity vs pad 1": this is that check, and it fails.
- **Fix:**
  - Swap the J1 pins in `gen/sch_gen.py`: J1.2 = VIN_RAW (+), J1.1 = PGND.
  - Update PLAN §6.1 to "2 (+) = VIN_RAW, 1 (−) = PGND".
  - Before ordering, confirm against a physical XT30PW-M that the footprint's "+" matches the housing's chamfered side. Female cable plugs mark + on the housing.

---

## P2: should fix

### P2-1 R16 3.3 kΩ pulls the COMP clamp current to about its absolute maximum
- **Datasheet (SNVSBI6 §8.1, note 5):**
  - COMP "has an internal max voltage clamp which can handle up to **1.6 mA**";
  - the clamp voltage is 2.5 V min / 2.8 V typ;
  - VCC is 6.5–7.0 V;
  - COMP sourcing current is **180 µA min, no max given**. With FB = GND the error amplifier always sources its full current.
- **Worst case with the opto off** (every start-up after the Q3 soft start, and every load step that drops Vout): (7.0 − 2.5) V / 3.3 kΩ = 1.36 mA, plus ≥ 0.18 mA from the error amplifier, gives **≥ 1.54 mA**. That leaves 4 % margin, and the EA term has no upper bound.
- **Comparison:** PMP22764 feeds COMP through 2.49 kΩ from a node held at 5.1 V by a zener (R16 1 k / R18 2.49 k / D7 5.1 V), which is about 1.0 mA plus EA. SCHEMATIC_NOTES item 8 raised this but did not quantify it.
- **Fix (pick one):**
  - **Recommended:** R16 = 4.7 kΩ, giving (7.0 − 2.5)/4.7 k = 0.96 mA plus EA. This also lowers the opto sink current needed (calc §7b gets more margin), but it raises the gain and lowers the opto pole Rpu·Copto, so re-run `calc/design_calc.py` (§6 Bode, §7b) and retune C17/C33.
  - Copy the PMP22764 zener-clamped pull-up.
  - Either way, add "COMP clamp ≤ 1.6 mA" as a design check in calc §7b.

### P2-2 PLAN net names are not in the schematic, so net classes and isolation rules cannot use them
- **What is there:** only 3 local labels and the power symbols exist. KiCad therefore auto-names almost every net:
  - SW = `Net-(D2-A)`, CLAMP = `Net-(D11-K)`, CSP = `Net-(Q1-S-Pad1)`, GATE_Q = `Net-(D6-A)`;
  - VIN_RAW / VIN_F / VIN_P / Q2_G = `Net-(J1-Pin_1)` / `Net-(F1-Pad2)` / `Net-(D1-K)` / `Net-(D4-A)`;
  - COMP = `Net-(Q3-E)`, SS = `Net-(Q3-B)`, UVLO = `Net-(Q4-C)`;
  - FB_K = `Net-(D10-A)`, FB_REF = `Net-(U6-REF)`, OVP_K = `Net-(U5A-K)`, and so on.
- **The hierarchical nets** get long path names, e.g. `/Controller LM51561, soft start, UVLO, input OVP, opto transistors/CS` and `/Input protection and primary power stage/SEC`.
- **Why it matters:**
  - PLAN §7 assigns P_PWR / P_SIG / S_PWR / S_SIG by net name (VIN*, SW, CLAMP, CSP, RAIL*, FB_*, OVP_*).
  - The 3 mm isolation rule is written as "any P_* net vs any S_* net". Every auto-named net lands in *Default* and silently escapes that rule. FB_K, OVP_K, COMP and UVLO are exactly the nets that sit at the opto pads across the gap.
  - Auto names also change when references are renumbered.
- **Fix:** in `sch_gen.py`, put a local label with the PLAN §6 name on every named net:

  ```
  VIN_RAW VIN_F VIN_P Q2_G SW CLAMP CSP GATE_Q SNB_P BIAS DITH RT SS COMP UVLO OVP_Z Q4_B
  SNB_S LED_A RAILM LEDA FB_K FB_REF FB_CZ SS2 OVP_REF OVP_K OVPA Q5_B Q5_C
  ```

  Then do one of:
  - shorten the sheet names (e.g. `power`, `ctrl`, `sec`, `fb`);
  - make GATE, CS, SEC and VO1 global labels so their net names are plain.

  Keep `check_plan.py` passing. It should then also assert the net *names*.

### P2-3 R6 (DNP drain snubber) footprint cannot take the documented fit-out value
- **Parts:** R6 is 10 Ω 1206 (1206W4F100JT5E, **0.25 W**). C11 is 1 nF.
- **The problem:** PLAN §6.4 and §10.3 say "fit R6/C11 (start at 10 Ω / 1 nF)". An RC snubber on a node swinging 0 ↔ Vin + Vor ≈ 52 V (up to about 80 V with the spike) dissipates C·V²·f = 1 nF × 52² × 252 kHz = **0.68 W** in R6, about 2.7× its rating, and more with the spike.
- **Fix (either):**
  - change R6 to `R_2512_6332Metric` 1 W (e.g. C24920-class 2512, 10 Ω), so the PCB is ready if the option is needed;
  - or keep the 1206 and change the documented starting value to C11 ≤ 220–330 pF (0.15–0.22 W).

  Also note that fitting it costs about 0.7 W of efficiency (calc §3 does not include it).

---

## P3: cosmetic and minor (fix when convenient)

### Ratings and values
1. **R2–R5 clamp resistors at elevated board temperature.**
   - Typical load is 48²/4.7 k = 0.49 W each; with +50 % leakage it is 55²/4.7 k = 0.64 W.
   - UniOhm 2512 1 W derates linearly from 70 °C to 0 at 155 °C. At the ≈ 95 °C local board temperature (calc §8, 40 °C ambient) it is good for ≈ 0.71 W, so there is little margin at maximum leakage.
   - Option: 5 × 5.6 k (1.12 k, 0.43–0.54 W each), or accept the margin and bench-check per PLAN §10.5.
2. **D11 SMBJ45A breakdown is close to the typical clamp voltage.** Vbr is 50.0 V min against a typical Vc of 48 V. With high leakage it conducts every cycle and takes part of the 1.8–2.6 W clamp power in an SMB package.
   - This is as designed ("hard clamp"), but add a bench check of the D11 temperature to PLAN §10.3/§10.5.
3. **Output OVP and D7 overlap.** OVP trips at 56.3 V ±1.5 % (up to 57.1 V), while the D7 SMBJ51A Vbr min is 56.7 V. The TVS may start conducting before OVP on a high-tolerance unit. This is harmless (it helps), but worth knowing. It is unchanged in the 54 V variant with SMBJ58A.
4. **RAIL12 budget during OVP.**
   - Available supply is (56 − 12)/6.6 k = 6.7 mA. R32 = 1 k makes the U5 LED path draw ≈ 9 mA, and the U4 path draws up to 6.7 mA if U6 is fully on.
   - So RAIL12 falls to about 6–10 V during an OVP event, D9 drops out, and the Q5/R35 hysteresis current falls from 42 µA to about 17–33 µA. Hysteresis is then about 1.7–3.3 V instead of 4 V.
   - UVLO needs only about 0.15 mA of sink, so R32 = 3.3–4.7 k keeps U5 saturated (≥ 1.5 mA LED) and keeps RAIL12 up. Re-check in calc §7.
5. **Kelvin sense of R7 is not enforced.** CSP (R9.1) and Q1 source are one net, and U1 GND/EP and R7.2 are one PGND net. Consider two `NetTie_2` symbols (R7 pad → R9, R7 pad → U1 GND), so the Kelvin taps are fixed in the netlist rather than only in a text note.

### Fields and BOM
6. The **"Tolerance" field holds "1W"** on R2–R5, R19 and R20. The parts are ±5 % (25121WJ…), so the BOM column would be misleading. Use a `Power` field, or put "1W" in the value text.
7. **Values without voltage ratings** where it matters (schematic.md convention 10): C14 2.2u (16 V), C15 220n (25 V), C31/C34 1u (50 V), C12/C16/C17 (50 V). The parts are fine; only the displayed text is missing.

### Drawing
8. **TVS drawn as Zener.** D1, D7 and D11 use `Device:D_Zener`. `Device:D_TVS` (or `D_TVS_Small`) reads better and keeps pin 1 = K.
9. **Rendering issues:**
   - Value text overlaps the capacitor plates on the C2–C9 row and the C21–C30 row.
   - D1's "PGND" label touches the D4 value text.
   - On p.3 the title text runs past the title-block border.
   - On p.5 the FEEDBACK block rectangle overlaps the left inner frame.
   - On p.3 the U1 FB/GND/EP pins (8/4/13) are crammed at 2.54 mm pitch, the "GND" pin name is clipped, and the pin numbers touch the wire. Moving EP one grid step right, or drawing EP separately, fixes it.

### Stale or inconsistent text
10. **Stale documents:**
    - SCHEMATIC_NOTES item 7 says PLAN §1 is 19.3/17.7 V, but PLAN rev 2 already says 18.5/17.0 V.
    - PLAN §8 still says "same 4.7 k for R24 and the clamp".
    - PLAN §0/§5/§8 say about 22 extended types and $67; the schematic has 29 extended types, about $89.
    - Calc §7b uses R_bias = 1.0 k; R25 is 820 Ω, which leaves 4.07 mA for the LED instead of 4.33 mA. The margin is still about ×2.2.
    - Calc §5 says "per 1206 cap"; the parts are 1210.
11. **C29 land.** Lelon VKME 10 × 16.5 is placed on `CP_Elec_10x10.5`. The base-plate footprint is the same class, but confirm against the Lelon land drawing (16.5 mm can, vibration).

---

## Verified correct

### Netlist vs PLAN §6
Checked against KiCad's XML netlist, parsed independently:
- **Input:**
  - J1 → F1 → Q2 D(5–8); Q2 S(1–3) = VIN_P; Q2 G = R1 + D4.A.
  - D4 K = VIN_P (Vgs −15 V clamp). The body-diode direction is input → load.
  - D1, C2, then L1 to VIN; C1 (+) = VIN; C3–C8, C37 and C9 on VIN/PGND.
- **Power stage:**
  - T1 5/6 = VIN, 1/2 = SW, 7 = SEC, 12 = SGND; 3, 4, 8–11 are no-connect.
  - Q1 D = SW, S = CSP, G = GATE_Q; R7 CSP–PGND; R9 CSP–CS; C12 CS–PGND.
  - R8 GATE–GATE_Q; D6 A = GATE_Q, K = GATE (turn-off diode).
  - D2 A = SW, K = CLAMP; C10 and R2–R5 CLAMP–VIN; D11 K = CLAMP, A = VIN.
  - R6 SW–SNB_P, C11 SNB_P–PGND (DNP).
- **U1:**
  - Pins 1 BIAS (R10 from VIN, C13), 2 VCC (C14, R16, R12), 3 GATE, 4 GND, 5 CS, 6 COMP, 7 DITHOFF (R11 to PGND = dither on, R12 DNP to VCC), 8 FB = PGND (TI fig. 10-10 opto mode; the minimum COMP clamp is disabled), 9 SS, 10 RT, 11 PGOOD NC, 12 UVLO, 13 EP = PGND.
  - Q3 E = COMP, B = SS, C = PGND (as PMP22764 Q100).
  - U4 C/E = COMP/PGND; U5 C/E = UVLO/PGND.
  - D5 → R17/R18/C36 → Q4 (C = UVLO).
  - C18 VIN–SGND, C19 PGND–SGND.
- **Secondary:**
  - D3 A (pads 1 + 2) = SEC, K (pad 3) = VO1.
  - R19 ∥ R20 + C20 snubber across D3.
  - C21–C24, C25/C26 (+) on VO1; L2; C27, C28, C29 (+), C30, D7 K, J2.1, R21 (with D8 K = SGND), R22, R30 on VOUT.
- **Feedback:**
  - R22–R23 / D9 / C31 RAIL12 shunt rail; R24 / U4.A / R25.
  - U6 K = FB_K, A = SGND, REF = FB_REF.
  - R26 from **VO1** (R30 from VOUT); R27; R28 + C32; C33.
  - D10 BAT54S: 1 = FB_K, 3 = SS2, 2 = RAIL12. Pin order and soft-start behaviour as in PMP22764 D8.
  - R29 / C34.
  - U7 / R30 / R31 / C35 / R32 / U5.A / R33.
  - Q5 E = RAIL12, B–R34–OVP_K, C–R35–OVP_REF. Hysteresis sign is correct: Q5 turns on when U7 sinks.
- **Barrier:** with T1, U4, U5, C18 and C19 removed, the net graph splits into exactly two parts: 23 primary nets (with PGND) and 18 secondary nets (with SGND). Each of those five parts has pins on both sides.

### Flyback polarity
- Dots are on T1 pins 5/6 (VIN) and 12 (SGND). With Q1 on, pin 7 is negative, so D3 blocks; it conducts in the off-time. This is correct flyback phasing.
- It matches the winding diagram: P/2a 6→1, P/2b 5→2, S 12→7, all wound in the same direction.

### Pin and pad mapping against datasheets and footprints
- **LM51561 WSON-12 (DSS0012B):** pins 1–12 as in table 7-1. Footprint EP = pad 13, 1.0 × 2.65 mm, matching the TI land pattern.
- **BSC070N10NS5 on `Infineon_PG-TDSON-8`:** pads 1–3 = S, 4 = G, all "5" pads (5–8 + slug) = D.
- **AO4485 on the stock IRF7404 symbol:** 1–3 S, 4 G, 5–8 D, P-channel, SOIC-8.
- **V10P20 TO-277A:** symbol pins 1, 2 = A, 3 = K. Footprint pads 1, 2 are small (1.4 × 1.27) and pad 3 is the 4.8 × 4.72 tab, which is the cathode.
- **CJ431 (C3113):** JCET datasheet p.1, SOT-23: **1 REF, 2 CATHODE, 3 ANODE**. It matches the custom symbol; KiCad's TL431DBZ would have been wrong.
- **MMBT3904 / MMBT3906:** 1 B, 2 E, 3 C.
- **BAT54S:** 1 A1, 2 K2, 3 common. **BAT54WS** on SOD-323 with pad 1 = K.
- **LTV-817S on SMDIP-4_W9.53mm:** 1 A, 2 K, 3 E, 4 C. The split units A/B share the reference.
- **Diodes, zeners, TVS and LED** (Device:D / D_Zener / D_Schottky / LED, pin 1 = K) on D_SMA / D_SMB / SOD-123 / SOD-323 / LED_0805, where pad 1 = cathode mark. All orientations were checked in the netlist.
- **Electrolytics:** C1, C25, C26 and C29 have pin 1 (+) on the positive rail.
- **J2 VH:** pin 1 = VOUT.
- **T1 footprint against the TDK B65814C1512T001 hole arrangement** (viewed in the mounting direction):
  - pins 1–6 at x = +13.97, with 1 at the bottom and 6 at the top;
  - pins 7–12 at x = −13.97, with 7 at the top and 12 at the bottom;
  - pitch 3.81 / 3.81 / 5.08 / 3.81 / 3.81, Ø 1.6 mm;
  - ground (clamp) holes Ø 1.3 + 0.1 at (0, ±13.97);
  - all match. Row spacing is 27.94 mm.
- **F1 JFC2410 land:** 2.5 × 3.0 mm pads, 3.0 mm gap. It covers the 6.1 × 2.5 mm body terminals.
- **All 29 footprints** exist in the stock library or in `pcb.pretty`.

### Assembly flags
- In_bom = no and in_pos = no on T1, J1, J2, C18, C19, H1–H4 and TP1–TP6.
- dnp = yes on R6, C11 and R12.
- `export_jlcpcb.sh` drops both the excluded parts and the DNP parts.

### LCSC numbers
All 62 unique numbers were looked up on jlcsearch (`review_scratch/sch/lcsc_check.txt`). MPN, value, voltage, dielectric and package match in every case, and the B/P/E class fields match.
- Spot-checked items include: C337485 10 µF 50 V X7R 1210, C2803392 2.2 µF 100 V X7R 1210, C97969 220 nF 250 V, C58965 220 pF 1 kV C0G 1206, C27675 220 pF C0G, C875585 7 mΩ 2 W, C33178 4.7 k 1 W 2512, C24920 100 Ω 1 W 2512, C784374 V10P20 TO-277A, C534364 BSC070N10NS5, C5183843 AO4485, C3198066 LM51561DSSR, C3113 CJ431, C109227 LTV-817S-TA1-C, C720171 SMBJ45A, C284023 SMBJ51A, C116960 SMBJ30A, C136390 8 A 2410 fuse, C454663 / C487415 / C178594 electrolytics, C5189744 / C5189746 CYA0630, and C5160428 Y2 1 nF P10.
- Stock could not be confirmed: jlcsearch returned `stock: null`.

### Voltage and power ratings against node voltages
- **Input side:**
  - VIN-side MLCCs and C1: 50 V against 27.6 V nominal and a 48.4 V SMBJ30A surge clamp.
  - C9: 100 V.
  - C10: 250 V across CLAMP–VIN (≤ 65 V).
  - C11: 2 kV.
- **Output side:**
  - C20: 1 kV across D3.
  - VO1/VOUT MLCCs: 100 V (DC bias is in calc: 2 × 2.2 µF counted as 2.2 µF).
  - Hybrid and alu output caps: 80 V against 56 V OVP.
  - Small caps: ≥ 25 V on ≤ 12 V nodes.
- **Semiconductors:**
  - Q1: 100 V against ≤ 83–88 V.
  - D2 ES2D: 200 V against ≤ 90 V.
  - D3: 200 V against 103 V flat plus ringing.
  - Q2: 40 V against 27.6 V, or 24 V reversed.
  - U1 BIAS: 65 V absolute maximum.
  - BAT54S / BAT54WS: 30 V against ≤ 12 V.
  - CJ431: 36 V.
  - LTV-817S VCEO: 35 V.
- **Resistors:**
  - R7: 0.2 W of 2 W.
  - R19/R20: about 0.3 W of 1 W.
  - R22/R23 1206: 0.10–0.15 W of 0.25 W, about 22 V each.
  - R21 0805: 43 mW, 46 V.
  - R14/R26/R30 0603: ≤ 54 V of 75 V.
- **Controller-related values:** C14 is 2.2 µF (effective ≈ 1 µF at 6.85 V, within the datasheet's 1–4.7 µF). RT 86.6 k gives 252 kHz. The UVLO divider gives 18.4 V on.

### ERC and geometry
- ERC with `--severity-all`: 0 violations on all 5 sheets.
- `sch_tool.py check`: 0 geometry issues and 0 off-grid pins on every sheet.
- Lint: ≤ 3 % of pins are label-only (only the hierarchical GATE, CS, SEC and VO1 pins).
- Blocks are drawn as circuits, power uses power symbols, and the barrier line is drawn through T1 and C18/C19.
