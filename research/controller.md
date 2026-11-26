# Flyback controller selection: 24 V → 48 V / 1.5 A isolated (PoE PSE supply)

Research date: 2026-11-25. Author: research agent (controller sub-task).
Datasheets are in `research/ds/`. Text was extracted with `pdftotext -layout` and the figures were checked as rendered pages.

The design this targets (lead designer's tentative choice): CCM peak-current-mode flyback at about 150 kHz, low-side 100 V N-FET, Np:Ns = 1:2, Lp ≈ 22 µH, Ipk ≈ 9 A, current limit 11–12 A, Dmax ≈ 0.55, opto + TL431 feedback, and **no auxiliary winding**.

---

## 1. Recommendation (TL;DR)

| Role | Part | LCSC | JLC stock* | Unit price* | JLC type |
|---|---|---|---|---|---|
| **Recommended** | **TI LM51561DSSR** (LM5156 family, hiccup version), WSON-12 3×2 mm | **C3198066** | 1339 | $1.695 | Extended |
| Runner-up (pin-compatible drop-in) | TI LM51551DSSR (LM5155 family, hiccup version), WSON-12 3×2 mm | C778612 | 1413 | $1.067 | Extended |
| Stock-rich fallback (no hiccup) | TI LM5155DSSR | C545416 | 10473 | $1.542 | Extended |
| Fallback, no hiccup, hand-solderable package | TI LM5156HPWPR, HTSSOP-14-EP | C2867852 | 2409 | $2.465 | Extended |

\*Stock and price come from the JLC mirror API (`jlcsearch.tscircuit.com`) on 2026-11-25. The jlcpcb.com part page confirms that C3198066 is an **Extended** part (it showed no stock or price). The price is the mirror's single unit price. Check stock again before ordering. None of the candidates is a JLC Basic or Preferred part.

**Why LM51561 (LM5156 family):**
- **BIAS goes up to 60 V operating and 65 V abs max.** The 24 V input feeds BIAS directly, with no aux winding and no pre-regulator. A standard SMBJ33A input TVS clamps at about 53 V, which is still below 65 V abs max.
- **Hiccup overload protection is built in** (LM51561 suffix "1"): 64 cycles at current limit → off for 32 768 cycles → restart with soft start. The hiccup counter only runs after soft start is finished, which LM5155 does not do. That helps the start-up into a large Cout on the 48 V side.
- **Line UVLO pin with programmable hysteresis**: 1.5 V / 1.45 V threshold plus a switched 5 µA current source. The same pin is the EN/shutdown and SYNC input.
- **The datasheet directly supports the topology we want.** Figure 10-10 ("Secondary-Side Regulated Isolated Flyback") shows BIAS fed from VSUPPLY with no aux winding, FB tied to GND, the opto transistor pulling COMP down, a pull-up resistor from VCC to COMP, and an optional PNP primary-side soft start from SS. The datasheet says *"The minimum COMP clamp is disabled when FB is connected to ground in flyback topology."* App note SNVA866 (LM5155/LM51551, same core) gives the full opto design procedure.
- Other features: 100 mV ±7 % current-limit threshold (low sense-resistor loss at 9–12 A), 1.5 A peak gate driver, programmable slope compensation, 100 kHz–2.2 MHz, a tiny package, and about $1.70.
- **There is no dedicated input OVP pin, and FB-OVP can't be used with opto feedback.** Both OVPs are done by pulling the UVLO/EN pin low (see §6). This is the main weak point, and every cheap candidate shares it.

**PCB tip (dual-source footprint):** LM5155x and LM5156x share the DSS WSON-12 pinout. The only differences are pin 4 (PGND vs GND) and pin 7 (AGND on LM5155, DITHOFF on LM5156). **Route pin 7 to GND** and either part works: LM5156 then runs with spread spectrum ON, and LM5155 sees its AGND. If you want to be able to turn dither off on LM5156, use two 0 Ω options on pin 7 (to GND or to VCC). Never fit the VCC option with an LM5155 in place, because that shorts VCC to AGND.

---

## 2. Candidate comparison

Legend: ✔ = yes, ✘ = no, (n.v.) = not verified from a datasheet in this session (from memory or distributor text only).

| Part | VIN / BIAS operating (abs max) | Gate drive | Line UVLO pin w/ hyst. | Input OVP pin | OCP | Slope comp | Max duty | fsw | Opto hookup | Package | JLC (C#, stock, $) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **LM51561 / LM5156** | 3.5–60 V (**65 V**) | VCC 6.85 V, 1.5 A pk | ✔ 1.5 V / 5 µA | ✘ (use UVLO pulldown) | cycle-by-cycle 100 mV; **hiccup on LM51561** | fixed 40 mV ramp + RSL (30 µA saw) | 90 % (DMAX1) | 100 k–2.2 MHz | FB=GND, opto on COMP, R pull-up to VCC (DS Fig 10-10) | WSON-12 3×2 (DSS) | C3198066 1339 $1.70 (LM51561); C3187944 153 $1.29 (LM5156) |
| LM51561H / LM5156H | same, 65 V | same | ✔ | ✘ | as above | as above | 90 % | same | same | HTSSOP-14-EP | C2867852 LM5156HPWPR 2409 $2.46 (no hiccup); C2867851 LM51561HPWPR **15** $4.04 |
| **LM51551 / LM5155** | 3.5–45 V (**50 V**) | VCC 6.85 V, 1.5 A pk | ✔ 1.5 V / 5 µA | ✘ | 100 mV c-b-c; **hiccup on LM51551** (counts during SS too) | as LM5156 | 90 % | 100 k–2.2 MHz | same as LM5156 (DS Fig 10-10, SNVA866) | WSON-12 3×2 (DSS) | C778612 1413 $1.07 (LM51551); C545416 10473 $1.54 (LM5155) |
| TPS40210 / 40211 | 4.5–52 V (**52 V**, no margin) | BP 8 V, **0.4 A** only | ✘ (DIS/EN 1.3 V, 130 mV hyst only) | ✘ | 150 mV ±20 %, OC → SS discharge & retry (hiccup-like) | fixed internal (620 mV ramp) | ~ (tOFFmin 200 ns) | 35 k–1 MHz (RC) | FB ref 0.7 V; opto on COMP (n.v. TI recommendation) | HVSSOP-10 / VSON-10 | C14728 3936 $1.28 |
| UCC28C42/43 (UC3842/43 clones) | VDD ≤ 18 V op, **20 V abs** → needs pre-regulator from 24 V | ±1 A, rail = VDD | ✘ (fixed VDD UVLO: 43 = 8.4/7.6 V; 42 = 14.5/9 V) | ✘ | 1.0 V CS threshold (high Rs loss → needs CS divider/CT), c-b-c only, no hiccup unless VDD bootstrapped | external (ramp from RT/CT via transistor) | ~100 % (42/43); **44/45 = 50 % → unusable** | ≤1 MHz | classic: FB=GND, opto pulls COMP (EA source ~1 mA) | SOIC-8 | UCC28C43DR C111694 42541 $0.47; UCC28C42DR C471877 2554 $0.49; UC3843B clones ~$0.10–0.38, huge stock |
| LM5022 | 6–60 V (**65 V**) | VCC 7 V, 1 A | ✔ 1.25 V / 20 µA | ✘ | **0.5 V** CS, c-b-c only, **no hiccup** | internal | 90 % | ≤2.2 MHz | voltage-mode EA, opto on COMP (n.v.) | VSSOP-10 (RθJA 161 °C/W) | C97040 6494 $1.97 |
| LM5020-1 | ≤100 V (**100 V**) | VCC 7.7 V, 1 A | ✔ 1.25 V / 20 µA | ✘ | 0.5 V CS, c-b-c only | ✔ (-1 version) | 80 % (-1) / 50 % (-2) | ≤1 MHz | ✔ FB=GND disables EA, internal 5 kΩ pull-up to 5 V on COMP | VSSOP-10 / WSON-10 | C527475 **86** $3.07; poor stock |
| LM5021-1 | VIN **30 V abs**, fixed 20 V VIN UVLO, made for an aux-bootstrap offline design | 0.7 A | ✘ (fixed) | ✘ | 0.5 V c-b-c + hiccup | ✔ (-1) | 80 % | ≤1 MHz | ✔ direct opto (5 kΩ internal pull-up) | VSSOP-8 | C2872420 26033 $1.14 → **not suitable** (30 V abs max, VIN UVLO design) |
| LT3757 / LT3757A | 2.9–40 V (40 V) (n.v.) | INTVCC ~7.2 V (n.v.) | ✔ SHDN/UVLO w/ 2 µA hyst (n.v.) | ✘ | c-b-c, no hiccup (n.v.) | internal | ~ (n.v.) | 100 k–1 MHz | opto via VC/FBX (n.v.) | MSOP-10-EP | C117124 1261 $5.99 (expensive) |
| LT3758 | 5.5–100 V (n.v.) | ~7.2 V (n.v.) | ✔ (n.v.) | ✘ | c-b-c (n.v.) | internal | — | — | as LT3757 | MSOP-10-EP / DFN-10 | C671496 **48** $9.48 → poor |
| MAX17596 / 17595 | 4.5–36 V (n.v.) | (n.v.) | ✔ EN/UVLO | **✔ OVI pin** (n.v.) | hiccup (n.v.) | ✔ | — | 100 k–1 MHz | ✔ isolated flyback refs exist | TQFN-16 3×3 | **Not stocked at LCSC/JLC** (mirror returns nothing; only MAX17597ATE+T C2650246 with stock 0) |
| LM5157 / LM5158 | integrated 50 V / 85 V switch | — | ✔ | ✘ | — | — | — | — | — | WQFN-16 | ✘ switch current limit (≤ 3.26 A for LM5158) is far below our 9–12 A primary peak, so ruled out |
| NCP1034 | — | — | — | — | — | — | — | — | — | SOIC-16 | C145178 11438 $3.35. This is a 100 V **synchronous buck** controller (n.v.), wrong topology, so ruled out |

**Verdict.** The LM5155/LM5156 family is the only choice that meets all four of these at once: runs straight from 24 V with surge margin, hiccup OCP, line UVLO with hysteresis, and a low-mV current sense. It is also cheap and stocked at JLC.
- UCC28C43 is the classic low-cost fallback, but it needs a 12 V pre-regulator for VDD, external slope compensation, a CS attenuator and external UVLO and hiccup circuits. That is more parts and more risk.
- TPS40210 is limited by its weak 0.4 A driver, a 52 V abs max equal to its operating max, and no real UVLO pin.

---

## 3. Recommended part: LM51561 (and LM51551) key data

Datasheets:
- LM5156/LM51561 SNVSBI6 (Jan 2021): https://www.ti.com/lit/ds/symlink/lm5156.pdf → `research/ds/lm5156.pdf`
- LM5156H/LM51561H HTSSOP: https://www.ti.com/lit/ds/symlink/lm5156h.pdf → `research/ds/lm5156h.pdf`
- LM5155/LM51551 SNVSB75E (Aug 2023): https://www.ti.com/lit/ds/symlink/lm5155.pdf → `research/ds/lm5155.pdf`
- App note SNVA866A "How to Design an Isolated Flyback Using the LM5155": https://www.ti.com/lit/an/snva866a/snva866a.pdf → `research/ds/snva866_LM5155_isolated_flyback.pdf`. It covers a 24 V-in flyback with opto, FB=GND, using LM51551.
- Other datasheets downloaded for comparison: `tps40210.pdf`, `ucc28c43.pdf`, `lm5022.pdf`, `lm5020.pdf`, `lm5021.pdf`.

### 3.1 Absolute max / operating (LM5156x, DSS)
| Pin | Abs max | Note |
|---|---|---|
| BIAS | −0.3…**65 V** (operating 3.5–60 V) | LM5155x: **50 V** abs, 45 V op |
| UVLO/SYNC/EN | −0.3…VBIAS+0.3 | operating 0–60 V |
| VCC | 18 V or VBIAS+0.3 | 6.85 V regulated, ≥35 mA limit (typ 110 mA) |
| FB | 4.0 V (LM5155: 3.8 V) | |
| SS, RT | 3.8 V | "not specified to have an external voltage applied" |
| CS | 0.3 V DC, −1 V 50 ns | |
| COMP | internal clamp, ≤1.6 mA into clamp | |
| PGOOD, DITHOFF | 18 V | |
| TJ | −40…150 °C (operating to 125 °C) | |

Thermal: RθJA 63.1 °C/W (JEDEC), 41.5 °C/W on the EVM. Bias current is 490 µA typ, and shutdown current is 2.6 µA.

### 3.2 Pinout: WSON-12 DSS (LM5156x / LM5155x)
| Pin | LM5156x name | LM5155x name | Function |
|---|---|---|---|
| 1 | BIAS | BIAS | Supply input of the VCC LDO. Connect to Vin (24 V) through an RC filter (e.g. 10 Ω + 0.1–1 µF) |
| 2 | VCC | VCC | 6.85 V LDO output and gate-driver supply. Fit 1–4.7 µF to GND. It is also the opto pull-up source |
| 3 | GATE | GATE | N-FET gate drive (1.5 A peak source/sink, internal 1 MΩ to GND) |
| 4 | GND | PGND | Power ground. Run it directly to the sense-resistor ground |
| 5 | CS | CS | Current sense (+ side of RS). RSL / RF-CF network goes here |
| 6 | COMP | COMP | gm EA output and PWM control input. **Connect the opto collector here** |
| 7 | **DITHOFF** | **AGND** | LM5156: GND = spread spectrum ON, VCC = OFF. LM5155: analog GND |
| 8 | FB | FB | **Tie to GND** for opto feedback (this disables the min-COMP clamp) |
| 9 | SS | SS | Soft-start cap (10 µA). In the opto configuration it is used with a PNP clamp on COMP |
| 10 | RT | RT | Frequency-set resistor to GND (pin regulated to 0.5 V) |
| 11 | PGOOD | PGOOD | Open drain. Meaningless with FB=GND (always "UV"), so leave it NC or tie to GND |
| 12 | UVLO/SYNC/EN | UVLO/SYNC | Line UVLO divider, EN, SYNC. **This is also where input and output OVP shutdown go** |
| EP | EP | EP | Connect to GND plane with vias |

### 3.3 Electrical key numbers (LM5156x; LM5155x identical unless noted)
- VREF (FB) 1.00 V ±1 %. EA gm = 2 mA/V, COMP source ≥180 µA. COMP clamp 2.5/2.8 V rising and 1.0/1.1 V falling (the min clamp is disabled when FB = GND).
- Current-limit threshold V_CLTH = **100 mV** (93–107 mV).
- Soft-start current I_SS = 10 µA (9–11). SS pull-down 55 Ω.
- fsw 100 kHz–2.2 MHz. t_ON(min) ≈ 50 ns at 2.2 MHz (longer at low fsw, see Eq. 12).
- DMAX1 = 1 − 0.1·fSYNC/fRT → **90 %** without sync. DMAX2 = 1 − 100 ns·fsw → 98.5 % at 150 kHz. The effective limit is the lower one, 90 %.
- Slope compensation: fixed internal ramp V_SLOPE = 40 mV peak per cycle, plus an optional programmable sawtooth current of 30 µA peak out of CS into R_SL (R_SL max 2 kΩ per DS; the app note says ≤1 kΩ).
- UVLO: rising 1.50 V (1.425–1.575), falling 1.45 V, hysteresis current I_UVLO = 5 µA (4–6). EN threshold 0.52 V rising / 0.49 V falling. Below EN for >35 µs → shutdown.
- Hiccup (LM51561 / LM51551 only): 64 current-limit cycles → off for 32 768 cycles → soft-start restart. The counter is reset by 8 consecutive cycles without current limit. LM51561 counts only **after soft start is finished**, while LM51551 also counts **during** soft start.
- FB-OVP: 110 % of VREF. It can't be used with FB = GND (opto), so output OVP has to be external.
- Thermal shutdown at 175 °C with 15 °C hysteresis.
- Spread spectrum (LM5156 only): dual random. Low-frequency triangular modulation (±~7.8 %, the figure shows 0.156·fsw span) plus cycle-by-cycle random modulation. Duty is corrected cycle by cycle to limit output ripple. It is disabled when external SYNC is used.

### 3.4 Design equations (datasheet numbers in brackets)

**Frequency [Eq. 5]:**
`RT = 2.21e10 / fRT − 955` (Ω, Hz)
→ for 150 kHz: RT = 146.4 kΩ → **147 kΩ** (E96) → fsw ≈ 149.4 kHz.

**Line UVLO [Eq. 1, 2]:**
`RUVLOT = (VON·(VUVLO_F/VUVLO_R) − VOFF) / IUVLO = (VON·0.967 − VOFF) / 5 µA`
`RUVLOB = VUVLO_R·RUVLOT / (VON − VUVLO_R) = 1.5 V·RUVLOT / (VON − 1.5 V)`
Example, ON = 19.5 V and OFF = 18.0 V: RUVLOT = 170 kΩ → **169 kΩ**, RUVLOB = 14.08 kΩ → **14.0 kΩ**. Check: VON = 1.5·(183/14) = 19.6 V, VOFF = 1.45·183/14 − 5 µA·169 k = 18.1 V.
Add C_UVLO (≈ 1–10 nF) for noise. Use the 3-resistor variant (Fig 9-4, R_UVLOS) if C_UVLO is large.

**Soft-start [Eq. 3/4]:**
- Boost: `tSS = CSS/ISS·(1 − VSUPPLY/VLOAD)·VREF`. SEPIC: `tSS = CSS/ISS·VREF`.
- **With an opto (FB = GND) SS does not control the output by itself.** Use one or both of these:
  - (a) **Primary-side SS** (DS Fig 9-8): a PNP with emitter on COMP, base on SS and collector on GND, which clamps V_COMP ≤ V_SS + V_EB. The ramp is about 10 µA/C_SS. With C_SS = 0.47 µF, COMP reaches 2.5 V after roughly 2.5 V·0.47 µF/10 µA ≈ 120 ms (estimate). Size it so the 48 V output reaches regulation before COMP is released.
  - (b) **Secondary-side SS** (DS Fig 9-9): RC + diodes across the TL431 so the reference "ramps up". This is recommended for a controlled V_out ramp into the PoE PSE.
- LM51561 hiccup counting starts only after SS finishes. That is another reason to keep SS long enough to charge C_out without sitting in current limit for long.

**Current sense / current limit [Eq. 10]:**
`IPEAK_CL = (VCLTH − 30 µA·RSL·(fRT/fSYNC)·D) / RS`
- Target I_LIM ≈ 11–12 A with RSL = 0 → RS = 0.1/11.5 = 8.7 mΩ. For example, 2 × 18 mΩ in parallel = 9 mΩ → 11.1 A, or 3 × 27 mΩ = 9 mΩ.
- RS loss: I_rms ≈ 5.4 A (my estimate at 20.4 V in: D ≈ 0.54, I_in ≈ 3.9 A, ΔI ≈ 3.3 A) → about 0.26 W.
- CS RC filter [Eq. 13]: RF 10–200 Ω, CF 100 pF–2 nF, with `3·RF·CF < (1−D)/fsw`. At 150 kHz and D = 0.54: RF·CF < 1.0 µs, so for example 100 Ω + 470 pF to 1 nF.

**Slope compensation [Eq. 6–9]:**
`ISLOPE = 30 µA·fRT/fSYNC`, `VSLOPE = 40 mV·fRT/fSYNC`
- Minimum (no sub-harmonic oscillation) [Eq. 8], with the flyback downslope referred to the primary, `Vr = (Vout+VF)·Np/Ns`:
  `0.5 · (Vr/Lp) · RS · 1.2 < 40 mV · fsw`
- Optimum, 82 % of downslope [Eq. 9]:
  `0.82 · (Vr/Lp) · RS = 30 µA·RSL·fsw + 40 mV·fsw`
- Worked example, my numbers to be checked by the designer: Vr = 48.7/2 = 24.35 V, Lp = 22 µH → 1.107 A/µs.
  - With RS = 8.7 mΩ: minimum = 0.6·1.107e6·0.0087 = 5.78 kV/s < 6.0 kV/s (40 mV·150 kHz). This is just OK with no RSL.
  - For 82 %: 0.82·1.107e6·0.0087 = 7.90 kV/s → RSL = (7.90k − 6.0k)/(30 µA·150 kHz) ≈ **420 Ω**.
  - That RSL lowers the current limit to (0.1 − 30 µA·420·0.54)/0.0087 ≈ **10.7 A** at D = 0.54.
- ⚠ **Discrepancy, not resolved.** SNVA866 Eq. 10 uses a more conservative criterion: `RS_MAX = VSL·LM·fSW / (1.66·(Np/Ns)·VLOAD)`. For our numbers that gives ≈ 3.3 mΩ, or with RSL (its Eq. 12/13) RS ≈ 5.3 mΩ and RSL ≈ 2.4 kΩ. The DS rule (Eq. 8/9) gives RS ≈ 9 mΩ and RSL ≈ 420 Ω. The difference is a factor of about 2.8 in the required ramp. **Check with TI's "LM5155 Flyback Controller Quick Start Calculator"** (Excel, TI site) before fixing RS, RSL and Lp. Raising Lp (e.g. 33 µH) or adding RSL (≤1–2 kΩ) both give margin.

**Gate-charge limit [Eq. 18]:** `QG@VCC · fsw < 35 mA` → Qg < 233 nC at 150 kHz, easily met.
- Driver voltage is only **6.85 V**. Choose a 100 V FET with R_DS(on) specified at V_GS = 4.5–6 V (logic or "standard-level, 6 V rated" parts).
- IC dissipation from 24 V: P ≈ 27.6 V·(0.5 mA + Qg·fsw). With Qg = 40 nC: ≈ 0.18 W → ΔT ≈ 11 °C (RθJA 63 °C/W). No aux winding needed.

**Opto feedback (SNVA866 §3.9, DS Fig 10-10), adapted to 48 V out without an aux winding:**
- FB → GND. COMP → opto collector, opto emitter → GND. R_PULLUP from **VCC** (6.85 V) to COMP.
- `R_PULLUP > (V_PULLUP − V_COMP_max)/1.6 mA = (6.85 − 2.5)/1.6 mA ≈ 2.7 kΩ`. Use 4.99–10 kΩ.
- R_PULLUP × C_opto (≈ nF) sets a pole. Keep f_cross below that pole and below about 1/5 of f_RHPZ.
- `R_LED ≤ (V_OUT − V_REF431 − V_F) · R_PULLUP · CTR_min / (V_PULLUP − V_CE(sat))`
- SNVA866 Eq. 30: `R_COMP = (N_S/N_P)·2π·C_OUT·R_S·f_cross·R_LED / (G_COMP·CTR_max·(1−D))` with **G_COMP = 0.142**.
- `C_COMP` from Eq. 31, a zero at the geometric mean of f_cross and the plant LF pole.
- C_COMP and R_COMP go from COMP to GND (in series). An optional C_HF goes in parallel.
- ⚠ **TL431 cathode limit:** V_KA max is 36–37 V for TL431/ATL431. On a 48 V output the TL431 cathode can exceed that. Feed the opto LED and TL431 from a **12–15 V zener-shunt rail** off the 48 V (the standard "zener-fed opto" arrangement), or cascode the TL431. Add a ~1 kΩ resistor across the opto LED so the TL431 gets ≥1 mA bias.

### 3.5 Package / land pattern (DSS0012B, WSON 3.0 × 2.0 mm, 0.8 mm max height)
- Body 2.0 (1.9–2.1) × 3.0 (2.9–3.1) mm. 12 pins at 0.5 mm pitch, 6 per long side. Thermal pad 1.0 × 2.65 mm (package, ±0.1).
- TI example land pattern (DS p. "EXAMPLE BOARD LAYOUT"):
  - 12 pads, **0.5 × 0.25 mm**, pitch 0.5 mm, pad rows centred at ±0.95 mm (row centre-to-centre 1.9 mm).
  - EP land about 1.0 × 2.65 mm (drawing shows (2.65) and (1.075)), with optional Ø0.2 mm vias.
  - Non-solder-mask-defined pads preferred, 0.05 mm mask expansion.
- Stencil: EP split into 2 apertures of 1.17 × 0.95 mm (83 % coverage), 0.125 mm stencil.
- **KiCad stock footprint (verified in the installed lib):** `Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65` (or the `..._ThermalVias` version). Its pads are 0.5 × 0.25 mm at x = ±0.95, y = −1.25…+1.25, and the EP is 1.0 × 2.65 mm. That matches the TI land pattern. Footprint descr cites the TI LM27762 datasheet, same DSS package.
- HTSSOP alternative (LM5156H/LM51561H): `Package_SO:Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.155x3.255mm` is a candidate. The HTSSOP pinout differs and was **not checked** against the LM5156H datasheet (`ds/lm5156h.pdf`, §7).

---

## 4. Runner-up: LM51551DSSR (C778612)

- Same core, same equations, same pinout. Pin 4 is PGND and pin 7 is AGND.
- **BIAS is 45 V operating and 50 V abs max.** A plain 33 V TVS (≈53 V clamp) on the 24 V rail exceeds 50 V at full surge current. With LM5155x, use SMBJ28A/30A (Vc ≈ 45–48 V), or put a series R + 36–39 V zener on BIAS (BIAS draws only a few mA).
- Hiccup counting is also active during soft start, so SS must be short enough not to trip it, or C_out charging has to stay below I_LIM.
- Cheaper ($1.07) with similar JLC stock (1413). LM5155DSSR (no hiccup) has 10k+ stock if hiccup is dropped.

---

## 5. Others: why not chosen

- **UCC28C43 / UC3843 clones**: cheapest ($0.10–0.47, huge stock).
  - VDD is only 20 V abs max (18 V operating), so it needs a ~12 V pre-regulator from 24 V (zener + NPN or an LDO).
  - Fixed VDD UVLO, so a line UVLO needs extra parts.
  - CS threshold is 1.0 V: 87 mΩ at 11.5 A means about 2.5 W loss, so it needs a CS divider or current transformer.
  - No hiccup in an input-powered VDD configuration, and slope compensation must be external.
  - UCC28C44/45 limit duty to <50 %, so they **can't** reach D = 0.55.
- **TPS40210/11**:
  - 52 V abs max is the same as the operating max.
  - Driver is only 0.4 A, too weak for a 100 V FET switching 9 A at 150 kHz.
  - No precise line UVLO; DIS/EN is 1.3 V max with 25–220 mV hysteresis.
  - The 150 mV ±20 % OC threshold gives a poor current-limit tolerance.
- **LM5022**: 65 V abs, UVLO pin with 20 µA hysteresis, but a 0.5 V CS threshold, no hiccup, and a VSSOP-10 with 161 °C/W.
- **LM5020-1**: excellent for opto (internal 5 kΩ pull-up, FB=GND), 100 V, UVLO pin, but JLC stock is 86/51 pcs at $2.4–3.1, the CS threshold is 0.5 V, and there is no hiccup.
- **LM5021**: VIN is 30 V abs and VIN UVLO is fixed at 20 V. It is built for an offline aux bootstrap, so it is not suitable.
- **LT3757/LT3758**: $6–9, LT3758 stock is very low, and there is no hiccup (n.v.).
- **MAX17596**: nice feature set (OVI input-OVP pin, hiccup), but **not available at LCSC/JLC**.

---

## 6. Protection implementation with LM51561

| Function | How | Notes |
|---|---|---|
| Input UVLO | UVLO/EN divider (§3.4) | Hysteresis comes from the 5 µA source plus 50 mV |
| **Input OVP** | Vin divider → **TLV431/TL431 (or comparator, or zener+NPN)** pulling the UVLO/EN pin below 1.45 V when V_in > ~30–32 V | DS Fig 9-16 shows an LMV431 pulling UVLO ("inverted UVLO"), the same mechanism. Give it hysteresis (e.g. a resistor from the shunt output). Pulled below 1.45 V → standby: switching stops immediately and SS is grounded. Below 0.49 V for >35 µs → full shutdown. Release → 65 µs delay → soft start |
| Input surge | TVS on Vin (e.g. SMBJ33A for LM5156, SMBJ28A/30A for LM5155) + RC on BIAS | Check the FET V_DS budget at surge too: Vin_surge + Vr + leakage spike |
| OCP / short circuit | 100 mV cycle-by-cycle + **hiccup** (LM51561). At 150 kHz: 64 cycles ≈ 0.43 ms on, 32 768 cycles ≈ **218 ms** off | Secondary short → primary current limit → hiccup. Peak I_LIM ≈ 10.7–11.1 A with the numbers above |
| **Output OVP** | 2nd optocoupler. Secondary: zener (≈ 54–56 V; check the PSE controller's abs max) + R → LED. Primary: transistor **pulls the UVLO/EN pin to GND** (parallel to the UVLO bottom resistor) | ✔ Verified behaviour (DS §9.3.1/§9.3.5, Fig 9-10 remote shutdown): UVLO < 1.45 V → switching stops immediately. When V_out falls and the opto releases → restart with soft start, so a stuck-open main loop gives an automatic "OVP hiccup". For a **latch**, add a 2-transistor SCR latch on the primary that holds UVLO low until Vin is cycled. An **alternative** is to OR the OVP opto onto COMP (a backup regulation loop that clamps V_out). It is simpler but does not stop switching |
| OVP via SS pin | Pulling SS low only helps if the PNP SS clamp is fitted (it then clamps COMP to ~0.7 V → no switching). DS says SS is "not specified to have an external voltage applied". Pulling it to GND through a transistor is likely fine but **not explicitly supported** → prefer UVLO/EN | |
| Thermal | Internal TSD at 175 °C | |

---

## 7. Open points / not verified

1. The slope-compensation factor discrepancy between DS Eq. 8/9 and SNVA866 Eq. 10/12 (§3.4). Resolve it with TI's quick-start calculator or a SIMPLIS/PSpice run (TI offers LM5155 models).
2. The LM5156 HTSSOP-14 pinout was not extracted; only the WSON-12 pinout is given above.
3. Rows marked (n.v.) for LT3757/LT3758/MAX17596/NCP1034 come from memory or distributor text and were not checked against datasheets in this session.
4. JLC stock and prices are a mirror snapshot from 2026-11-25. Recheck them on jlcpcb.com before ordering. C3198066's "Extended" status was confirmed on jlcpcb.com.
5. Exactly when LM51561 considers soft start "finished" (which arms hiccup) is not specified numerically in the datasheet.
6. How spread spectrum (LM5156, DITHOFF = GND) affects the <50 mVpp output ripple spec is not quantified. Keep the pin-7 option to disable it (pin 7 → VCC, LM5156 only).
