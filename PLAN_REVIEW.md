# 48V_Supply: independent review of PLAN rev 1 and calc/CALCULATIONS.md

Reviewer: independent power-electronics review, 2026-11-25. Inputs read: spec.txt, PLAN.md, calc/CALCULATIONS.md and calc/design_calc.py, diagrams/*.svg (rendered), research/controller.md, parts.md, magnetics_lowprofile.md, the LM5156/LM51561 datasheet (SNVSBI6), SNVA866A, PMP22764 schematic/BOM (TIDM847/848) and test report (TIDT115), and the RM10 data. Scratch work (text extracts, renders and a sensitivity copy of the model) is in `review_scratch/`. No existing file was changed.

## Verdict

The topology, controller choice, transformer polarity, slope compensation, current-limit/flux margin and most of the netlist are sound and track the TI PMP22764 reference closely.
**Two P1 problems must be fixed before the schematic is frozen:**
1. **The opto feedback cannot regulate.** As specified, the LED can get at most about 0.75 mA, but COMP needs about 1.6–2.0 mA of opto sink current. With rank-C parts at minimum CTR, and in many typical units at light load, the output will run up to the OVP.
2. **The thermal claim of ≤ 97 °C at 50 °C ambient is not credible** for 6.2 W on an 80 × 46 mm board in still air. PMP22764 already reaches 82–88 °C hot spots at 22 °C ambient. This affects the board size, the X5R input capacitors and the input electrolytic's life.

Several P2 items (leakage/clamp margin, loop sensitivity to C29's ESR, UVLO tolerance, input OVP accuracy, CS filter, Y-cap footprint, window fill, a stale feedback diagram) should be fixed in the same pass.

---

## P1: must fix before schematic/layout

### P1-1 Opto/TL431 DC operating point: the LED current is too small to pull COMP down

**What is wrong.** With FB grounded, COMP is pulled up two ways:
- by R16 = 3.3 k from VCC (6.5–7.0 V, DS §8.5);
- by the internal transconductance amplifier, which sources its maximum current all the time (180 µA typ at VCOMP = 1.2 V, DS §8.5).

The PWM comparator compares the CS signal plus 0.17 V offset with 0.142·VCOMP (DS Fig. 9-18/9-19). So:
- zero power is at VCOMP ≈ 1.1–1.2 V;
- full load at 20.4 V is at VCOMP ≈ 1.9 V.

The opto must therefore sink:

| Condition | Opto collector current needed |
|---|---|
| No load (COMP 1.1 V, VCC 7.0 V) | (7.0 − 1.1)/3.3 k + 0.18 mA = **1.97 mA** |
| Full load (COMP 1.9 V, VCC 6.5 V) | 1.57 mA |

On the secondary side, the most LED current available is:

I_LED,max = (V_RAIL − V_KA,min − V_F)/R24 − V_F/R25 = (12 − 2.5 − 1.05)/4.7 k − 1.05/1 k ≈ **0.75 mA**

- At the zener's lower limit (BZT52C12, 11.4 V) this drops to 0.62 mA.
- Rank C is 200–400 % only at I_F = 5 mA. At about 0.7 mA the LTV-817 CTR is roughly 0.6–0.7× of that, so the minimum is about 1.3. Aged, it is about 1.0.
- That gives about 0.7–1.0 mA of collector current against 1.6–2.0 mA needed.

The loop model (`feedback()`) is purely small-signal and never checks this DC condition. Compare PMP22764:
- its LED runs from a rail of about 17 V through 2.49 k with no bias shunt, so I_LED,max is about 5 mA;
- its COMP pull-up is 2.49 k from a 5.1 V zener node.

**Consequence.** The converter sits at the COMP clamp or at high power and cannot regulate. The output rises to the 56.3 V OVP and the unit bursts on OVP. This happens for minimum-CTR parts at any load, and for typical parts at light load.

**Fix** (re-checked in a copy of the model: margins are essentially unchanged):

| Ref | Change |
|---|---|
| R24 | 4.7 k → **1.5 k** (I_LED,max ≈ 4.2 mA at an 11.4 V rail) |
| R28 | 47 k → **15 k** |
| C32 | 22 nF → **68 nF** (keeps the zero at 156 Hz) |
| C33 | 1 nF → **3.3 nF** (keeps the HF gain) |

- R16 stays at 3.3 k. That satisfies the TI rule R_PU > (V_PU − 2.5 V)/1.6 mA (SNVA866 Eq. 27): at the clamp, 1.36 mA + 0.18 mA = 1.54 mA.
- R22/R23 (2 × 3.9 k) can stay. In regulation the zener still gets about 2–3 mA. During a full-sink transient the rail sags to about 9 V and the LED still has more than 3 mA.
- Model results with these values and C29 ESR = 0.15 Ω: PM 50–68°, GM 10.7–20.7 dB, fc 0.7–3.4 kHz. That matches today's table.
- Add a DC operating-point check to the script: CTR_min(I_F)·I_LED,max ≥ 1.5 × [(VCC_max − 1.0 V)/R16 + 0.2 mA].

### P1-2 Thermal estimate: the board is too small for 6.2 W in still air at 50 °C

**What is wrong.** CALCULATIONS §8 adds a per-part θJA to 50 °C ambient, as if each part were alone on a large JEDEC board. It ignores the whole board's temperature rise.

**Evidence.**
- Total dissipation is 6.15 W at 20.4 V (and that is the optimistic model; see P2-1). The board is 80 × 46 mm, which is 37 cm² per side.
- The usual natural-convection rule, ΔT ≈ (P[mW]/A[cm²])^0.833, gives about 70 K average board rise. A radiation + convection estimate (h ≈ 12 W/m²K over about 100 cm² including T1 and the electrolytics) gives about 50 K.
- PMP22764 (TIDT115 §3.3) measured on a larger 93 × 46 mm board with 6.8 W at about 22 °C ambient:

  | Location | Measured |
  |---|---|
  | Primary FET / clamp area | 82–88 °C |
  | Secondary area | 76–78 °C |
  | Board bottom | 65–69 °C |

  That is a **+55–65 K** hot-spot rise.
- Scaled to 50 °C ambient, expect hot spots of about **105–120 °C**, not 66–97 °C.

**Consequences.**
- C2–C8 are X5R parts (CL31A106KBHNNNE), rated to 85 °C only.
- The input electrolytic EEE-FT1H221AP is rated 2000 h at 105 °C, which is months at these temperatures.
- The 2512 clamp resistors derate to about 0.6 W at 100 °C.
- The LM51561 is fine (TJ 150 °C abs).

**Fix (choose one, before layout):**
- (a) Limit the rated ambient to 25–35 °C for 72 W continuous and write that into §1 row 10.
- (b) Grow the board to at least about 100 × 60 mm with solid copper pours on L1 and L4. D3, R2–R5, Q1 and R19/R20 should sit on large pours on their quiet nets: the D3 tab is VO1, the R2–R5 pours are VIN/CLAMP.
- (c) Specify forced air.

In all cases:
- Change the input MLCCs to X7R: 10 µF 50 V 1210, for example Taiyo Yuden UMK325AB7106KM as in PMP22764 (choose an LCSC equivalent).
- Change C1 to a long-life part. Options:
  - a 105 °C / ≥ 5000 h electrolytic such as Panasonic FR/FK, with ESR ≥ 0.15 Ω for damping;
  - a hybrid plus a 0.15–0.22 Ω series resistor.
- Redo §8 with a board-level term:

  T_part = T_amb + ΔT_board + P_part·θ_local

  where θ_local is about 10–20 K/W on 4 cm² of copper and ΔT_board is about 7–10 K/W × P_total.

---

## P2: should fix

### P2-1 Leakage estimate is optimistic; clamp loss, VDS and efficiency all depend on it

**What is wrong.**
- The Llk formula (74 nH winding + 12 nH leads) uses bw = 10.3 mm, but the primary layers span only 7.8 mm.
- The two paralleled halves have different MLT, roughly 42 mm inner and 57 mm outer. They do not share AC current equally, and the loop between them adds leakage.
- Terminating two parallel halves on four pins and PCB copper typically costs more than 12 nH.
- The plan's own bench limit is Llk ≤ 130 nH.

**Evidence** (Vc solved with R = 1.175 k fixed; `review_scratch/model/sens.py`):

| Llk | Vc at 20.4 V | P_clamp | Per 2512 resistor | VDS at 27.6 V (steady state) |
|---|---|---|---|---|
| 86 nH | 48 V | 1.97 W | 0.49 W | 74 V |
| 130 nH | 56 V | 2.63 W | 0.66 W | 81 V |
| 200 nH | 65 V | 3.62 W | 0.91 W | 90 V |
| 250 nH | 71 V | 4.31 W | 1.08 W | 95 V |

- Overload bursts add about 4–8 V. A 33 V input just below an OVP that trips high (see P2-4) adds about 6 V. Clamp-diode forward recovery and the drain–clamp loop inductance add more.
- With 130–200 nH, the 100 V BSC070N10NS5 is left with only 5–10 % margin. η(24 V) falls to about 90.5–91.3 %, which is roughly PMP22764's 91.2 %. The 92 % headline is therefore the optimistic end.

**Fix.**
- Keep 92 % only as the "86 nH" case. State the expected range as about 90.5–92 %.
- Footprint for **4 × 2512 plus 2 spare positions**, or use 2 × 2.2 k 2 W (2512 wide-terminal or 2010 2 W), so each resistor stays below 50 % of its derated rating at 100 °C.
- Add an **RCD-Zener option**: an SMBJ33A footprint in series with R, as already listed in parts.md, to hard-limit Vc to about 53 V and VDS to about 81 V at 27.6 V.
- Make Llk ≤ 130 nH a pass/fail item in §10 step 1, with the action "fit the Zener clamp" if it fails.

### P2-2 Loop margins are very sensitive to C29's ESR (estimated, not datasheet)

**What is wrong.** The post filter is inside the loop: R26 senses VOUT, and the model includes it correctly. CALCULATIONS §5 quotes the post-filter resonance as 72 kHz, but that is L2 against the 2.2 µF ceramics only. The resonance that matters is L2 against C29 (220 µF):

f = 1/(2π√(2.2 µH × 222 µF)) = **7.2 kHz**

That is only about 2× the crossover. It is damped only by C29's ESR, which is assumed at 0.15 Ω [EST]; the Lelon VKME datasheet gives no ESR.

**Evidence** (baseline values, CTR 4):

| C29 ESR | PM | GM |
|---|---|---|
| 0.05 Ω (hot) | 38° | — |
| 0.30 Ω (cold, −20 °C) | — | 6.9 dB |

**Fix.**
- Get C29's real impedance/ESR curve, or measure it. Re-run the model at ESR 0.05 / 0.15 / 0.4 Ω and at Copto 1.5 / 3.3 / 6.8 nF. With Copto 6.8 nF, PM is already down to 41°.
- If margins fall below 45° / 8 dB, either:
  - add a defined damping leg (for example 22 µF hybrid + 0.33 Ω at VOUT), or
  - split the feedback: DC through R26 from VOUT, AC through a small capacitor from VO1.
- Correct the "72 kHz" text.

### P2-3 UVLO start threshold can exceed the 20.4 V minimum input

**What is wrong.**
- V_UVLO(rising) is 1.425–1.575 V (DS §8.5).
- With 174 k / 14.7 k at 1 %, V_on is 18.0–**20.6 V**, so a worst-case unit may not start at the specified 20.4 V minimum.

**Fix.** Change R15 to **15.4 k**:

| | Typical | Worst case |
|---|---|---|
| V_on | 18.4 V | 19.7 V max |
| V_off | 17.0 V | 15.5 V min |

At 15.5 V and 72 W the input current is about 5.2 A, which is still below the 8 A fuse and within the current limit. Check that the 24 V source tolerates it.

### P2-4 Input OVP threshold is poorly defined (zener at about 60 µA, no hysteresis)

**What is wrong.**
- D5 (BZT52C30, 28–32 V at its test current) is biased at only about 60 µA by R17/R18 = 10 k/10 k: 0.6 V/10 k plus base current. In that soft-knee region Vz is lower.
- The trip point is therefore Vz + 1.2 V ≈ 28.5–33 V. At the low end that is only about 1 V above V_in,max = 27.6 V plus ripple.
- Q4 works linearly near the threshold, so UVLO/SYNC is held near 1.45 V by a slowly varying sink.

**Fix.**
- Change R17/R18 to **2.2 k / 2.2 k**. Zener current at the trip point becomes about 0.3 mA. Trip ≈ Vz + 1.2 V ≈ 29–33 V, which sits between V_in,max and the SMBJ30A breakdown (33.3 V min).
- Add **10 nF across R18** (Q4_B–PGND) to reject surge spikes.
- Alternatively, use a TL431 comparator with a PNP level shift for ±2 %.

Either way, document that the OVP must trip before the TVS conducts. See P2-1 for the VDS case just below the trip point.

### P2-5 Current-sense filter time constant is 2.4× PMP22764's and about 7× the datasheet's typical

**What is wrong.**
- R9 (RSL = 715 Ω) is also the filter R, with C12 = 470 pF at the CS pin, so τ = 336 ns.
- The topology itself is the same as PMP22764: R7 = 0 Ω at the pin, C20 = 470 pF and R8 = 301 Ω, so τ = 141 ns there.
- DS §9.3.8 recommends RF 10–200 Ω and CF 100 pF–2 nF. It warns that the current limit is not valid for t_on < 2·RF·CF, which is 672 ns here.
- The filter lag makes the true peak current overshoot by Sn·τ: 0.76 A at 20.4 V and 1.03 A at 27.6 V.
- It also slows the cycle-by-cycle response during a short. Note that hiccup counting only starts after soft start has finished (DS §9.3.11), so a start into a short runs for about 20–30 ms on cycle-by-cycle limiting alone.
- The LM5156 datasheet specifies no leading-edge blanking. The RC filter is the only defence against the turn-on spike, so some filtering is needed, just not 336 ns.

**Fix.**
- Change C12 to **220 pF C0G** (τ = 157 ns, about PMP22764). R9 stays at 715 Ω because Se/Sf = 0.82 needs it.
- Bpk at I_LIM,max plus lag stays below 270 mT.
- Add to §10: start-up into a shorted output and a short applied at 27.6 V, watching the drain current with a current probe for staircase saturation.

### P2-6 Y-capacitor footprint violates the plan's own 3 mm isolation rule; parts are not safety-rated

**What is wrong.** The KiCad `C_1808_4520Metric` pads are at ±2.075 mm with a 1.55 mm length, so the pad-to-pad gap is **2.6 mm**. That is below the plan's 3.0 mm P↔S clearance/creepage DRC, and parts.md asks for about 4 mm. CC1808KKX7REBB102 is rated 3 kV DC, not for AC across a barrier.

For functional 1500 VAC isolation per IEEE 802.3 (1500 Vrms 60 s, or 2250 VDC, or 2.4 kV impulse) it is electrically adequate, and PMP22764 uses 2.2 nF 2 kV DC 1812 parts. The issue is creepage, not voltage.

**Fix.**
- Either use a **1812 Y2-certified part** (for example Murata GA343QR7GD102KW01L, 1 nF Y2 1812; about 3.2 mm gap with a trimmed land plus a 1 mm routed slot under the body),
- or keep the 1808 with a custom footprint (short pads, ≥ 3.2 mm gap) and a PCB slot under it.

In both cases, include the Y caps in the §10 step 7 hipot. Expect about 1.1 mA leakage, which is fine.

### P2-7 Transformer window too full for hand winding

**What is wrong.**
- Height: 3.67–3.76 mm of 4.0 mm (92–94 %), with Litz 75 × 0.1 at 1.30 mm OD in two layers. This ignores lead crossovers, Litz flattening and bulging, and the PTFE sleeves on leads that cross S (winding.svg step 3).
- Breadth: the secondary needs 12 × 0.825 = 9.9 mm of 10.3 mm. The TIW cannot be guaranteed to lie in one layer.

**Fix.**
- Make the "fallback" the plan:
  - **Litz 60 × 0.1 mm** (OD about 1.2 mm), as magnetics_lowprofile.md proposed. Build becomes about 3.5 mm (87 %), with about +0.1 W primary copper loss.
  - **TIW 0.5 mm** (OD about 0.71 mm, 8.5 mm wide), +0.15 W.
- Route the P/2a finish and P/2b start leads through the RM side openings, not across the window.
- Re-run Llk for the new geometry.

### P2-8 Input bulk C1 ripple current at or above its rating

**What is wrong.**
- C1 sits after L1, in parallel with the converter-side ceramics, so it shares the 252 kHz ripple (3.66 A rms total).
- Its share is |Zcer|/|ESR + Zcer|. With 6 ceramics of about 3.5 µF each (Zcer ≈ 30 mΩ):

  | C1 ESR | Ripple current |
  |---|---|
  | 0.18 Ω | 0.50 A |
  | 0.12 Ω | 0.73 A |

- The rating is 0.67 A at 100 kHz / 105 °C.
- Combined with P1-2, the lifetime is unacceptable.

**Fix.** Use the long-life part from P1-2. Alternatively, move C1 to VIN_P (before L1): it still damps the filter there, but no longer takes the switching ripple. If you move it, re-run the Middlebrook check with the new location.

### P2-9 Feedback diagram does not match the netlist (§6 is the source of truth)

**What is wrong.** `diagrams/feedback.svg` shows values that differ from §6:

| Item | Diagram | §6 netlist |
|---|---|---|
| COMP pull-up | Rpu 4.99 k | R16 3.3 k |
| COMP capacitor | 1 nF | C17 470 pF |
| R_LED | 2.2 k | R24 4.7 k |
| Rz/Cz | 22 k + 22 nF | R28 47 k + C32 22 nF |

The diagram also omits R25, C33, the BAT54S/R29/C34 secondary soft start and the Q3 symbol. Anyone drawing the schematic from the figure gets a different loop.

**Fix.** Regenerate after the P1-1 changes. Generate the values from `design_calc.py` P[] so the two cannot drift.

---

## P3: nice to have

1. **Output OVP has no hysteresis.**
   - U7 works as a linear amplifier, so near 56.3 V U5 partially conducts and holds UVLO/SYNC near 1.45 V. The result is burst operation and possible false SYNC edges (pulldowns longer than 150 ns are taken as clock).
   - It is still safe: each restart goes through the 65 µs delay plus soft start (DS §9.3.1/9.4).
   - For a clean hiccup, add about 1 V of hysteresis with an MMBT3906: E = RAIL12, B via 10 k to OVP_K, C via 220 k into OVP_REF.
   - The OVP draws about 9 mA through R32 against a 4.6 mA rail. The rail collapses to about 7 V, but U5 still gets 3–4 mA, which is enough.
2. **Secondary soft-start timing depends on LED current.**
   - C34 is charged both by R29 and by the LED/R25 current through D10.
   - With R24 = 1.5 k (P1-1), SS2 ramps in about 2–3 ms, so the primary soft start (C15, about 30 ms) dominates. That is fine.
   - If a real secondary soft start is wanted, raise C34 to 4.7 µF.
   - SS2 only re-arms when the rail collapses (Vout < about 12 V). After an OVP burst it is only partly re-armed. Acceptable.
3. **TL431 bias.**
   - R25 = 1 k gives 0.9–1.05 mA (LED Vf 0.9–1.05 V hot to cold). That is at the CJ431 Ika,min of 1 mA. Total cathode current with LED current is ≥ 1.4 mA, so it is OK.
   - Use 820 Ω for margin.
   - Iref × R26 (2–4 µA × 100 k) shifts Vout by +0.2–0.4 V. Either note it or use R26/R27 = 49.9 k / 2.74 k.
4. **Load step at 20.4 V and hiccup.**
   - The current-limit headroom is 11.6 A versus 9.7 A needed (+20 %). Hiccup fires after 64 cycles (254 µs) in limit.
   - With an aged CTR (fc ≈ 1.2 kHz), the loop takes about 130 µs to recover, so a 0→1.5 A step at 20.4 V could trip hiccup and drop all PoE ports.
   - Add to §10 step 4: a 0.15→1.5 A step at 20.4 V with no hiccup.
5. **Reverse-polarity FET.**
   - The AO4485's Rds(on) is 12–15 mΩ (parts.md), but the model uses 6 mΩ. That adds about 0.1–0.15 W at 20.4 V.
   - No device protects Q2 from negative surges on VIN_F. Optionally add an SMBJ30CA at J1 as noted in parts.md.
6. **Availability.** The SMBJ30A C5249627 is listed as not indexed / no stock. Pick a stocked second source (C116960 / C127564) for the BOM.
7. **Core isolation.**
   - The clamp tabs are mid-footprint, 12.9 mm from both rows, which is fine.
   - Treat the core as primary potential: Litz with only enamel/serving can touch the core at the slots.
   - Keep ≥ 3 mm through air from the core body to the pin 7–12 pads and land patterns. Where the stated about 2.4 mm applies, it passes a 1500 VAC functional hipot (about 2.1 kVpk) but breaks the plan's own 3 mm rule.
   - The Kapton on the secondary-facing core sides is good. Keep it and include it in the T1 hipot.
8. **802.3 power note.**
   - The 54 V variant fixes the Type 2 voltage, but 72 W covers only 2 × 30 W (or 4 × 18 W) at Type 2. Say so.
   - The 54 V variant's 61.6 V OVP exceeds the 57 V PSE range. Check the PSE controller's VPWR abs max (often 70–80 V).
   - At 54 V, Se/Sf drops to about 0.73 and Vc/(Vc − Vor) rises. Re-run the model for the variant rather than asserting that "all parts support it".
9. **Small corrections.**
   - CALCULATIONS §4 says "measure pri+aux shorted", but there is no auxiliary winding.
   - §2 says "leading-edge blanking", but the LM5156 datasheet specifies none. The RC filter is the only defence.
   - The plan's ripple figure is the switching component only. PMP22764 measured 82 mVpp, mostly HF spikes. Plan the CM path (Y caps at the hot loops) and the probing method; the 50 mVpp spec is likely met but not "4 mV".
10. **Hot-plug.** Hot-plugging J1 on a long 24 V cable rings C2 (10 µF) up to about 2 × Vin. The SMBJ30A and the input OVP cover it, but add the event to the §10 bench list.

---

## Verified as correct

**Netlist against the LM5156/LM51561 datasheet**
- BIAS from VIN via 10 Ω + 1 µF; BIAS operating ≤ 60 V, and the 48 V surge is below the 65 V abs max.
- VCC 2.2 µF, within the recommended 1–4.7 µF.
- GATE through 2.2 Ω with a BAT54WS bypass, oriented correctly (anode at the gate, fast turn-off).
- GND and EP to PGND.
- DITHOFF to GND turns DRSS on.
- FB = GND gives opto mode (SNVA866 Fig. 3-2). The minimum COMP clamp is disabled in this mode (DS §9.3.9).
- PGOOD can be left NC.
- RT 86.6 k gives 252 kHz (DS Eq. 5).
- UVLO divider equations (DS Eq. 1/2) are correct.

**PNP primary soft start** (E = COMP, B = SS, C = PGND) matches DS Fig. 9-8 and PMP22764 Q100. SS is pulled low in standby, on hiccup, in UVLO and in TSD, so every restart is soft.

**Stopping through UVLO** (Q4 and U5) is a safe stop and restart:
- switching stops immediately (DS §9.3.6);
- the device shuts down after 35 µs below EN;
- restart is the 65 µs start-up plus soft start.

**Hiccup** is as stated: 64 cycles in limit, 32 768 cycles off (130 ms), counted only after soft start.

**CS network topology** (slope resistor in series, CF at the pin) is the same as PMP22764. The Se/Sf = 0.82 calculation and Qp = 0.79 are correct. Even at ±25 % ISLOPE tolerance, Se/Sf stays at 0.75–0.89.

**Current limit vs flux**
- I_LIM min 11.6 A at Dmax versus 9.7 A needed. It is still 11.2 A with ISLOPE at its maximum.
- Bpk is 247 mT at I_LIM,max with Lp +3 % and Amin (264 mT including the filter lag), below N87's about 390 mT at 100 °C.
- ΔB is 87 mT. Core loss is small.

**Transformer**
- Polarity: VIN at dots 5/6, SW at 1/2, secondary dot at 12 (SGND), pin 7 to D3's anode. During the on-time pin 7 sits at −2·Vin, so D3 is reverse-biased: this is a correct flyback.
- Leakage formula for P/2–S–P/2 with paralleled halves: the coefficient µ0·MLT/bw·Np²/4 was re-derived and is correct. The bw caveat is in P2-1.
- Dowell m = 0.5 for the interleaved secondary is correct.

**Operating points**
- D, Ipk, rms currents and the CCM/DCM boundary were spot-checked: 20.4 V gives D 0.544, Ipk 9.49 A.
- The RHPZ is 54 kHz (n² applied correctly).
- The plant is the SNVA866 Table 5-1 model with the real two-stage output network. The post filter is inside the loop.
- The DCM model (Ro/2 pole) is reasonable.

**Secondary side**
- Snubber across D3 (50 Ω / 220 pF, 0.59 W split over 2 × 2512) and the D3 ratings (200 V versus 103 V flat-top) are fine.
- The output MLCC derating (2.2 µF 100 V X7R at 48 V ≈ 1.1 µF) is consistent.
- Hybrid ripple (about 0.8 A each versus 1.55 A) is fine.
- The 12 V rail gives the claimed "no fast lane": the zener's dynamic impedance is much smaller than the 7.8 k feed.
- BAT54S pinout and soft-start release are correct (SS2 → 12 V > FB_K).
- R22/R23 dissipate 83 mW each in 1206, which is fine.
- The OVP set point is 56.3 V (2.495 × (1 + 100/4.64)). The plan correctly notes that the SMBJ51A (VBR 56.7 V min) is for transients only.

**Input side**
- The reverse-polarity P-FET orientation is correct: drain at the input, body diode conducting input to load, gate pulled to PGND through 100 k, BZT52C15 limiting Vgs to −15 V (AO4485 Vgs ±20 V).
- The TVS sits after the FET (a unidirectional part is correct there).
- Fuse: 8 A time-lag, 125 V / 50 A interrupt.
- Middlebrook: −5.3 Ω input impedance versus a 0.18 Ω filter peak is ample margin. L1 Isat (12/15 A) is fine.
- The surge case is correct: SMBJ30A clamps to about 48 V, below the BIAS abs max, and the 50 V MLCCs and electrolytic survive it.

**Isolation parts**
- The LTV-817S SMDIP-4 W9.53 pads have a 7.5 mm gap, fine against 3 mm.
- TIW (TEX-E) provides reinforced insulation on its own.
- The opto 5 kV rating is fine.
- The transformer rows are 27.94 mm apart.
- Y-cap hipot leakage is 1.13 mA.

**Spec items met on paper:** isolation (with the P2-6 footprint fix), ripple, transient, efficiency ≥ 90 % (with less margin than claimed, see P2-1), UVLO/OVP/OCP/short-circuit hiccup, output OVP, and the 30 mm height.

**PoE voltage:** 48 V covers the 802.3af Type 1 PSE range of 44–57 V; 4 × 15.4 W = 61.6 W fits within 72 W.
