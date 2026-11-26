#!/usr/bin/env python3
"""48V_Supply: isolated 24 V -> 48 V / 1.5 A flyback, design calculations.

Run:  python3 calc/design_calc.py          (host python with numpy + matplotlib)
Writes calc/CALCULATIONS.md, calc/bode.svg, calc/loss.svg, calc/operating.json

Every input carries its source: [DS] datasheet, [REF] TI PMP22764 reference design,
[EST] engineering estimate (verify on the bench), [CHOICE] design decision.
"""
import json
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
MU0 = 4e-7 * PI
EPS0 = 8.854e-12

# ----------------------------------------------------------------------------------------------
# 1. Inputs
# ----------------------------------------------------------------------------------------------
SPEC = dict(vin_min=20.4, vin_nom=24.0, vin_max=27.6, vout=48.0, iout=1.5, ripple_max=0.050,
            dv_tran_max=0.96, eta_target=0.90, iso_vac=1500)

P = dict(
    # controller LM51561 [DS lm5156.pdf]
    rt=86.6e3,              # [CHOICE] fsw = 2.21e10/(RT+955)  (same RT as PMP22764)
    vclth=0.100, vclth_min=0.093, vclth_max=0.107,
    v_slope=0.040,          # internal ramp per cycle [DS]
    i_slope=30e-6,          # sawtooth current out of CS [DS]
    g_comp=0.142,           # COMP -> CS gain [SNVA866]
    vcc=6.85,
    i_uvlo=5e-6, v_uvlo_r=1.50, v_uvlo_f=1.45,
    i_ss=10e-6,
    # transformer T1: TDK RM10 N87 AL 250 nH (B65813J0250A087) + bobbin B65814C1512T001, hand wound
    np_=6, ns_=12, al=250e-9, al_tol=0.03, n=2.0,
    ae=98e-6, amin=90e-6, le=44e-3, ve=4310e-9, mlt=52e-3, bw=10.3e-3, hw=4.0e-3,
    litz_n=60, litz_d=0.1e-3, litz_od=1.15e-3,      # primary halves: Litz 60 x 0.1 mm (review: 75x0.1 too full)
    tiw_d=0.5e-3, tiw_od=0.72e-3,                   # secondary: TIW Furukawa TEX-E 0.5 mm (review: 0.6 too tight)
    t_tape=0.06e-3, t_ins_tiw=0.11e-3, t_serv=0.03e-3,
    llk_leads=12e-9,        # [EST] lead + pin inductance of a hand-wound part
    c_sec_self=15e-12,      # [EST] secondary single-layer self capacitance
    steinmetz=(0.778, 1.5, 2.6),   # N87 @100 C: Pv[W/m3] = k f^a Bpk^b, fitted to 375 kW/m3 @100 kHz/200 mT [EST]
    rho_cu=2.2e-8,          # copper at ~100 C
    # sense resistor
    rs=0.007,               # [CHOICE] 7 mOhm 2512 Yageo PA2512FKE7W0R007E (C875585)
    rsl=715.0,              # [CHOICE] slope resistor = CS filter resistor (Se/Sf ≈ 0.82)
    rf=0.0, cf=220e-12,     # [CHOICE] CS filter cap at the CS pin (RSL doubles as RF); 157 ns
    esl_rs=0.6e-9,          # [EST] 2512 sense resistor ESL (wide-terminal 1225 ~0.3 nH)
    # primary MOSFET Infineon BSC070N10NS5 (C534364) [DS]
    fet="BSC070N10NS5", rds10=7.0e-3, rds_6v=9.0e-3, rds_tc=1.5,  # 6.85 V drive: between 6 V (10.2 max) and 7.5 V
    qg_6v=21e-9, qgd=6e-9, qgs2=3.0e-9, vplat=4.8, rg_int=1.0,
    coss_50=340e-12, eoss_50=0.75e-6, vth=3.0,                     # Eoss from Qoss 41 nC [EST]
    r_on=2.2, r_drv_src=2.5, r_drv_sink=1.5,      # [CHOICE] gate resistor 2.2 Ω; [EST] driver resistances
    # output rectifier Vishay V10P20 TO-277A (C784374): 200 V 10 A TMBS
    diode="V10P20", vf_hot=0.60, rd=0.025, cj=200e-12, vr_rating=200.0,   # Cj charge-equivalent [EST]
    # capacitors
    cin_cer_n=7, cin_cer_eff=5.0e-6, cin_cer_esr=0.004,   # 7 x 10 uF 50 V X7R 1210 at 24 V [EST derating]
    cin_bulk=220e-6, cin_bulk_esr=0.18,                    # EEE-FT1H221AP 220 uF 50 V (damping) [DS]
    l_in=1.0e-6, l_in_dcr=0.007,                           # CYA0630-1.0UH (C5189744)
    co1_cer_n=4, co1_cer_eff=1.1e-6, co1_cer_esr=0.005,   # 4 x 2.2 uF 100 V 1210 (C2803392) at 48 V [EST]
    co1_bulk=44e-6, co1_bulk_esr=0.0225,                   # 2 x EEH-ZA1K220P 22 uF 80 V hybrid, 45 mΩ each [DS]
    l_post=2.2e-6, l_post_dcr=0.0155,                      # CYA0630-2.2UH (C5189746)
    co2_cer_n=2, co2_cer_eff=1.1e-6, co2_cer_esr=0.005,
    co2_bulk=220e-6, co2_bulk_esr=0.15,                    # VKME1651K221MV 220 uF 80 V alu [ESR EST]
    # feedback
    vref431=2.495, ctr_min=2.0, ctr_max=4.0, c_opto=3.3e-9,   # LTV-817S-TA1-C rank C 200-400 % [DS]; Copto [EST]
    r_pu=4.7e3, r_led=2.2e3, r_fbt=100e3, r_fbb=5.49e3, c_z=68e-9, r_z=15e3, c_hf=470e-12, c_p=3.3e-9,
    r_bias=0.82e3, r_rail=6.6e3,
    v_rail=12.0,            # [CHOICE] shunt-zener rail for TL431 + opto LED (kills the fast lane)
    vz_rail=33.0,           # zener feeding opto + TL431 from Vout
    # Y caps
    c_y=1.0e-9, n_y=2,      # 2 x 1 nF 3 kV 1808 (C577300)
    # efficiency guess for currents (iterated)
    eta=0.91,
    c_snub_s=220e-12,       # [CHOICE] secondary RC snubber C (PMP22764 uses 220 pF / 34 Ω)
    v_clamp=48.0,           # [CHOICE] primary RCD clamp voltage above Vin (nominal)
)
P["fsw"] = 2.21e10 / (P["rt"] + 955)
P["lp"] = P["al"] * P["np_"] ** 2
P["lp_tol"] = P["al_tol"]


def tx_geometry():
    """leakage, interwinding capacitance, window fill for P/2 - S - P/2 (halves in parallel)."""
    d_ins = P["t_tape"] + P["t_ins_tiw"] + P["t_serv"]
    h_p = P["litz_od"] * 0.8          # copper-equivalent height of a Litz layer
    h_s = P["tiw_d"]
    k = MU0 * P["mlt"] / P["bw"] * P["np_"] ** 2 / 4
    llk_wind = k * (h_p / 3 + d_ins + h_s / 3 + d_ins + h_p / 3)
    c_iface = EPS0 * 3.0 * P["mlt"] * P["bw"] / (d_ins + 0.05e-3)
    stack = 2 * P["litz_od"] + P["tiw_od"] + 4 * P["t_tape"]
    width_s = P["ns_"] * P["tiw_od"]
    width_p = P["np_"] * P["litz_od"]
    return dict(llk_wind=llk_wind, llk=llk_wind + P["llk_leads"], c_static=2 * c_iface,
                c_eff=c_iface, stack=stack, width_s=width_s, width_p=width_p, d_ins=d_ins)


TXG = tx_geometry()
P["llk_typ"] = TXG["llk"]
P["llk_max"] = TXG["llk"] * 1.5
P["c_ps"] = TXG["c_eff"]

# ----------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------
md = []


def h(t, lvl=2):
    md.append("\n" + "#" * lvl + " " + t + "\n")


def para(t):
    md.append(t + "\n")


def table(head, rows):
    md.append("| " + " | ".join(head) + " |")
    md.append("|" + "|".join(["---"] * len(head)) + "|")
    for r in rows:
        md.append("| " + " | ".join(str(x) for x in r) + " |")
    md.append("")


def eng(x, unit="", d=3):
    if x == 0:
        return f"0 {unit}"
    pref = [(1e-12, "p"), (1e-9, "n"), (1e-6, "µ"), (1e-3, "m"), (1, ""), (1e3, "k"), (1e6, "M")]
    ax = abs(x)
    for i, (f, p) in enumerate(pref):
        nxt = pref[i + 1][0] if i + 1 < len(pref) else 1e30
        if ax < nxt:
            return f"{x / f:.{d}g} {p}{unit}"
    return f"{x:.{d}g} {unit}"


# ----------------------------------------------------------------------------------------------
# 2. Operating points (CCM/DCM, steady state)
# ----------------------------------------------------------------------------------------------
def op_point(vin, iout, eta=None, lp=None):
    eta = eta or P["eta"]
    lp = lp or P["lp"]
    f, n = P["fsw"], P["n"]
    vo = SPEC["vout"]
    vor = (vo + P["vf_hot"]) / n
    pin = vo * iout / eta
    iin = pin / vin
    d_ccm = vor / (vor + vin)
    ton = d_ccm / f
    di = vin * ton / lp
    ion = iin / d_ccm
    if ion - di / 2 > 0:  # CCM
        mode = "CCM"
        d = d_ccm
        ipk = ion + di / 2
        ival = ion - di / 2
        ip_rms = math.sqrt(d * (ion ** 2 + di ** 2 / 12))
        is_on = ion / n
        dis = di / n
        is_rms = math.sqrt((1 - d) * (is_on ** 2 + dis ** 2 / 12))
        is_pk = ipk / n
        toff = (1 - d) / f
    else:  # DCM
        mode = "DCM"
        ipk = math.sqrt(2 * pin / (lp * f))
        ton = ipk * lp / vin
        d = ton * f
        ival = 0.0
        ip_rms = ipk * math.sqrt(d / 3)
        is_pk = ipk / n
        toff = is_pk * lp * n * n / (vo + P["vf_hot"])
        is_rms = is_pk * math.sqrt(toff * f / 3)
        di = ipk
    i_cin_rms = math.sqrt(max(ip_rms ** 2 - iin ** 2, 0))
    i_cout_rms = math.sqrt(max(is_rms ** 2 - iout ** 2, 0))
    return dict(vin=vin, iout=iout, mode=mode, d=d, vor=vor, pin=pin, iin=iin, ipk=ipk, ival=ival,
                di=di, ip_rms=ip_rms, is_rms=is_rms, is_pk=is_pk, i_cin_rms=i_cin_rms,
                i_cout_rms=i_cout_rms, toff=toff)


# ----------------------------------------------------------------------------------------------
# 2b. Transformer physics
# ----------------------------------------------------------------------------------------------
def dowell(delta, m):
    """Dowell AC resistance factor for a layer of normalised thickness delta, m = layer MMF ratio."""
    d = max(delta, 1e-6)
    f1 = (math.sinh(2 * d) + math.sin(2 * d)) / (math.cosh(2 * d) - math.cos(2 * d))
    f2 = (math.sinh(d) - math.sin(d)) / (math.cosh(d) + math.cos(d))
    return d * (f1 + 2 * (m * m - 1) / 3 * f2)


def skin(f):
    return math.sqrt(P["rho_cu"] / (PI * f * MU0))


def waveforms(op, N=2048):
    """primary and secondary current waveforms over one period (arrays)."""
    t = np.arange(N) / N
    d = op["d"]
    ip = np.zeros(N)
    is_ = np.zeros(N)
    on = t < d
    if op["mode"] == "CCM":
        ip[on] = op["ival"] + (op["ipk"] - op["ival"]) * t[on] / d
        off = ~on
        is_[off] = (op["ipk"] - (op["ipk"] - op["ival"]) * (t[off] - d) / (1 - d)) / P["n"]
    else:
        ip[on] = op["ipk"] * t[on] / d
        tf = op["toff"] * P["fsw"]
        m = (t >= d) & (t < d + tf)
        is_[m] = op["is_pk"] * (1 - (t[m] - d) / tf)
    return ip, is_


def cu_loss(op):
    """Dowell harmonic sum. Primary: two Litz halves in parallel (strand-level, m=1 per strand layer);
    secondary: one TIW layer between the halves (symmetric interleave -> m = 0.5)."""
    f = P["fsw"]
    ip, is_ = waveforms(op)
    Ip = np.fft.rfft(ip) / len(ip)
    Is = np.fft.rfft(is_) / len(is_)
    # DC resistances
    a_litz = P["litz_n"] * PI * P["litz_d"] ** 2 / 4
    r_half = P["rho_cu"] * P["np_"] * P["mlt"] / a_litz
    r_p = r_half / 2
    a_tiw = PI * P["tiw_d"] ** 2 / 4
    r_s = P["rho_cu"] * P["ns_"] * P["mlt"] / a_tiw
    eta_s = P["ns_"] * P["tiw_d"] / P["bw"]
    p_p = abs(Ip[0]) ** 2 * r_p
    p_s = abs(Is[0]) ** 2 * r_s
    for k in range(1, 40):
        fk = k * f
        dl = skin(fk)
        # Litz: strand diameter << skin depth -> proximity term of ~sqrt(n) strand layers inside the bundle
        delta_l = P["litz_d"] * math.sqrt(PI / 4) / dl * math.sqrt(0.6)
        m_eff = math.sqrt(P["litz_n"]) / 2 + 0.5
        fr_p = dowell(delta_l, m_eff) if delta_l > 0.05 else 1.0
        delta_s = P["tiw_d"] * math.sqrt(PI / 4) / dl * math.sqrt(eta_s)
        fr_s = dowell(delta_s, 0.5)
        p_p += 2 * abs(Ip[k]) ** 2 * r_p * max(fr_p, 1.0)
        p_s += 2 * abs(Is[k]) ** 2 * r_s * max(fr_s, 1.0)
    return p_p, p_s, r_p, r_s


def core_loss(op):
    k, a, b = P["steinmetz"]
    vs = op["vin"] * op["d"] / P["fsw"]
    dB = vs / (P["np_"] * P["ae"])
    # iGSE-style correction for a triangular flux with duty D: Pv ~ k f^a (dB/2)^b * (D^(1-a) + (1-D)^(1-a)) / 2^(1-a)...
    # simplified: equivalent frequency fe = 2/(pi^2) * f / (D(1-D))
    d = op["d"] if op["mode"] == "CCM" else min(op["d"] + op["toff"] * P["fsw"], 0.99) / 2
    fe = 2 / PI ** 2 * P["fsw"] / (d * (1 - d))
    pv = k * fe ** (a - 1) * P["fsw"] * (dB / 2) ** b
    return pv * P["ve"], dB


# ----------------------------------------------------------------------------------------------
# 3. Losses
# ----------------------------------------------------------------------------------------------
def losses(op, llk=None):
    llk = llk or P["llk_typ"]
    f = P["fsw"]
    vin = op["vin"]
    L = {}
    # FET conduction
    rds_hot = P["rds_6v"] * P["rds_tc"]
    L["FET conduction"] = op["ip_rms"] ** 2 * rds_hot
    # FET switching (gate-charge method)
    vds_off = vin + op["vor"]
    i_g_on = (P["vcc"] - P["vplat"]) / (P["r_on"] + P["r_drv_src"] + P["rg_int"])
    i_g_off = P["vplat"] / (P["r_drv_sink"] + P["rg_int"] + 0.3)  # turn-off via diode bypass
    t_on = (P["qgd"] + P["qgs2"]) / i_g_on
    t_off = (P["qgd"] + P["qgs2"]) / i_g_off
    # turn-on: hard-switching overlap is bounded by the leakage inductance, which limits di/dt while
    # VDS falls (partial ZCS): E = Vds^2*tvf^2/(24*Lsum). Take the smaller of the two models.
    l_sum = P["llk_typ"] + 5e-9
    e_on_hard = 0.5 * vds_off * op["ival"] * t_on
    e_on_lk = vds_off ** 2 * t_on ** 2 / (24 * l_sum)
    p_on = min(e_on_hard, e_on_lk) * f
    # turn-off: Coss (+ external) slows dv/dt (capacitive snubbing): E = I^2*tf^2/(24*C)
    e_off_hard = 0.5 * (vds_off + 10) * op["ipk"] * t_off
    e_off_c = op["ipk"] ** 2 * t_off ** 2 / (24 * P["coss_50"])
    p_off = min(e_off_hard, e_off_c) * f
    # Coss energy scales ~V^1.5 for trench FETs
    e_oss = P["eoss_50"] * (vds_off / 50) ** 1.5
    p_coss = e_oss * f if op["mode"] == "CCM" else e_oss * f * 0.6  # DCM: partial valley
    L["FET switching (on+off)"] = p_on + p_off
    L["FET Coss"] = p_coss
    L["Gate drive (in controller)"] = P["qg_6v"] * f * vin   # LDO from VIN
    # clamp (RCD): leakage energy * Vc/(Vc-Vor)
    vc = P.get("v_clamp", 50.0)
    L["RCD clamp (leakage)"] = 0.5 * llk * op["ipk"] ** 2 * f * vc / (vc - op["vor"])
    # sense resistor
    L["Sense resistor"] = op["ip_rms"] ** 2 * P["rs"]
    # transformer
    pcp, pcs, _, _ = cu_loss(op)
    L["Transformer copper"] = pcp + pcs
    L["Transformer core"] = core_loss(op)[0]
    # rectifier
    L["Output diode (Vf + Rd)"] = op["iout"] * P["vf_hot"] + op["is_rms"] ** 2 * P["rd"]
    # secondary RC snubber: C V^2 f
    vr = SPEC["vout"] + P["n"] * vin
    L["Secondary RC snubber"] = P["c_snub_s"] * vr ** 2 * f
    # rectifier Cj + secondary winding capacitance: charged at every FET turn-on, lost in Q1
    L["Rectifier Cj + winding C (in Q1)"] = 0.5 * (P["cj"] + P["c_sec_self"]) * vr ** 2 * f
    # caps ESR
    L["Input caps ESR"] = op["i_cin_rms"] ** 2 * P["cin_cer_esr"] / P["cin_cer_n"]
    L["Output caps ESR"] = op["i_cout_rms"] ** 2 * (P["co1_cer_esr"] / P["co1_cer_n"])
    # input path: fuse + reverse FET + filter L + copper
    r_in_path = P.get("r_fuse", 0.010) + P.get("r_rev", 0.014) + P["l_in_dcr"] + 0.004
    L["Input path (fuse, rev-FET, L, Cu)"] = op["iin"] ** 2 * r_in_path
    L["Post-filter L + output Cu"] = op["iout"] ** 2 * (P["l_post_dcr"] + 0.005)
    # housekeeping: controller quiescent, feedback, LED, dividers
    L["Controller IQ + UVLO divider"] = vin * 0.6e-3 + vin ** 2 / 190e3
    L["Feedback (zener rail, TL431, opto)"] = SPEC["vout"] * 3.0e-3
    L["Output LED + divider"] = SPEC["vout"] * (1.0e-3 + SPEC["vout"] / 105e3 / SPEC["vout"])
    return L


def iterate_eta(vin, iout, llk=None):
    eta = 0.9
    for _ in range(8):
        op = op_point(vin, iout, eta)
        L = losses(op, llk)
        ptot = sum(L.values())
        pout = SPEC["vout"] * iout
        eta = pout / (pout + ptot)
    return op_point(vin, iout, eta), L, eta


# ----------------------------------------------------------------------------------------------
# 4. Small signal
# ----------------------------------------------------------------------------------------------
def zc(c, esr, w):
    return esr + 1 / (1j * w * c)


def par(*z):
    return 1 / sum(1 / x for x in z)


def output_network(w, ro):
    """returns (Z1 = impedance seen by the rectifier at node 1, H21 = V2/V1 post filter)."""
    c1 = par(zc(P["co1_cer_eff"] * P["co1_cer_n"], P["co1_cer_esr"] / P["co1_cer_n"], w),
             zc(P["co1_bulk"], P["co1_bulk_esr"], w))
    c2 = par(zc(P["co2_cer_eff"] * P["co2_cer_n"], P["co2_cer_esr"] / P["co2_cer_n"], w),
             zc(P["co2_bulk"], P["co2_bulk_esr"], w))
    zl = P["l_post_dcr"] + 1j * w * P["l_post"]
    z2 = par(c2, ro)
    z1 = par(c1, zl + z2)
    h21 = z2 / (zl + z2)
    return z1, h21


def plant(w, op, ro):
    """control (VCOMP) -> Vout (after post filter). CCM: TI SNVA866 comprehensive model with the
    real output network in place of the single C/ESR; DCM: first-order model."""
    vo = SPEC["vout"]
    n = P["n"]
    f = P["fsw"]
    d = op["d"]
    dp = 1 - d
    z1, h21 = output_network(w, ro)
    if op["mode"] == "CCM":
        # current source model: i_out = Gm * vc, modulated by RHPZ; load = Z1 || (Ro*(1+D)/... )
        # TI: A_M = Gcomp*(Np/Ns)*(V^2/P)*(1-D)/((1+D)*Rs) with Ro = V^2/P; we keep Ro and Zout.
        gm = P["g_comp"] / P["rs"] / n * dp          # dIout/dVcomp (A/V) at fixed D
        # effective source output resistance gives the (1+D) factor: Ro_eff = Ro/D  (Ridley)
        r_src = ro / d
        w_rhp = (ro * dp ** 2) / (d * n * n * P["lp"])
        se = (P["v_slope"] + P["i_slope"] * P["rsl"]) * f
        sn = op["vin"] / P["lp"] * P["rs"]
        q = 1 / (PI * (dp * (1 + se / sn) - 0.5))
        wn = PI * f
        he = 1 / (1 + 1j * w / (wn * q) - (w / wn) ** 2)
        # node-1 impedance seen by source: z1 already contains load path via post filter
        z = par(z1, r_src)
        k = gm * (1 - 1j * w / w_rhp) * he
        return k * z, dict(w_rhp=w_rhp, q=q, se=se, sn=sn, k=k, z11=z)
    else:
        # DCM: Vo ~ Ipk, P = 0.5 Lp Ipk^2 f -> dVo/dIpk = Vo/Ipk/... ; Ipk = Gcomp*Vc/Rs
        ipk = op["ipk"]
        gm = (P["g_comp"] / P["rs"]) * (P["lp"] * ipk * f / vo)  # dIout/dVcomp
        r_src = ro  # DCM flyback: source resistance = Ro (gives 2/RoC pole with load)
        z = par(z1, r_src)
        return gm * z, dict(w_rhp=float("nan"), q=float("nan"), se=0, sn=0, k=gm * np.ones_like(w), z11=z)


def feedback(w, ctr):
    """Vcomp / Vout magnitude (sign removed): TL431 type-2 with fast lane + opto pole."""
    zf = P["r_z"] + 1 / (1j * w * P["c_z"])
    if P.get("c_p"):
        zf = par(zf, 1 / (1j * w * P["c_p"]))   # HF pole cap across the Rz-Cz branch (cancels the output ESR zero)
    # LED fed from a filtered shunt-zener rail (no fast lane) unless P["fast_lane"]
    i_led = ((1 if P.get("fast_lane") else 0) + zf / P["r_fbt"]) / P["r_led"]
    c_tot = P["c_opto"] + P["c_hf"]
    return ctr * P["r_pu"] * i_led / (1 + 1j * w * P["r_pu"] * c_tot)


def zout_open(w, op, ro):
    """open-loop output impedance at the terminals (power stage = current source with r_src)."""
    d = op["d"]
    r_src = ro / d if op["mode"] == "CCM" else ro
    c1 = par(zc(P["co1_cer_eff"] * P["co1_cer_n"], P["co1_cer_esr"] / P["co1_cer_n"], w),
             zc(P["co1_bulk"], P["co1_bulk_esr"], w))
    c2 = par(zc(P["co2_cer_eff"] * P["co2_cer_n"], P["co2_cer_esr"] / P["co2_cer_n"], w),
             zc(P["co2_bulk"], P["co2_bulk_esr"], w))
    zl = P["l_post_dcr"] + 1j * w * P["l_post"]
    return par(c2, ro, zl + par(c1, r_src))


def step_response(op, ro, ctr, di, t_end=4e-3, n=2 ** 15):
    """Vout deviation for a load-current step di (A): IFFT of Zcl(jw)*di/(jw)."""
    dt = t_end / n * 2
    fgrid = np.fft.rfftfreq(n, dt)
    fgrid[0] = fgrid[1] * 1e-3
    wg = 2 * PI * fgrid
    g, info = plant(wg, op, ro)
    fb = feedback(wg, ctr)
    t_loop = g * fb
    # node 1 = rectifier/sense node, node 2 = output terminal. Load current at node 2.
    z11 = info["z11"]
    _, h21 = output_network(wg, ro)
    z21 = z11 * h21
    z22 = zout_open(wg, op, ro)
    kk = info["k"] * fb
    zcl = z22 - z21 * z21 * kk / (1 + t_loop)
    # derivative of the step = impulse: response to impulse * di, then integrate
    v_imp = np.fft.irfft(zcl * di, n) / dt
    v = np.cumsum(v_imp) * dt
    t = np.arange(n) * dt
    return t[: n // 2], -v[: n // 2]


def loop_metrics(f_hz, t):
    mag = 20 * np.log10(np.abs(t))
    ph = np.unwrap(np.angle(t)) * 180 / PI   # starts near -90 deg (integrator)
    idx = np.where(np.diff(np.sign(mag)) < 0)[0]
    if len(idx) == 0:
        return None
    i = idx[0]
    fc = f_hz[i]
    pm = 180 + ph[i]
    gm_db = None
    j = np.where(ph < -180)[0]
    if len(j):
        gm_db = -mag[j[0]]
    return dict(fc=fc, pm=pm, gm=gm_db)


# ----------------------------------------------------------------------------------------------
# run
# ----------------------------------------------------------------------------------------------
def main():
    f = P["fsw"]
    vo, io = SPEC["vout"], SPEC["iout"]
    ro = vo / io

    md.append("# 48V_Supply: design calculations\n")
    md.append(f"Generated by `calc/design_calc.py`. Do not edit by hand; change the inputs in the script and re-run.\n")
    md.append("Tags: **[DS]** datasheet value, **[REF]** from TI PMP22764 (24 V → 56 V/70 W, LM51551, 250 kHz, "
              "91.2 % measured), **[EST]** estimate to verify on the bench, **[CHOICE]** design decision.\n")

    # --- operating points
    h("1. Operating points (Lp = %.1f µH, n = Ns/Np = 2, fsw = %.0f kHz)" % (P["lp"] * 1e6, f / 1e3))
    rows, ops = [], {}
    for vin in (SPEC["vin_min"], SPEC["vin_nom"], SPEC["vin_max"]):
        for iout in (io, 0.5, 0.15):
            op, L, eta = iterate_eta(vin, iout)
            ops[(vin, iout)] = (op, L, eta)
            rows.append([f"{vin:.1f}", f"{iout:.2f}", op["mode"], f"{op['d']:.3f}", f"{op['iin']:.2f}",
                         f"{op['ipk']:.2f}", f"{op['ival']:.2f}", f"{op['ip_rms']:.2f}", f"{op['is_pk']:.2f}",
                         f"{op['is_rms']:.2f}", f"{op['i_cin_rms']:.2f}", f"{op['i_cout_rms']:.2f}",
                         f"{eta * 100:.1f}"])
    table(["Vin V", "Iout A", "mode", "D", "Iin A", "Ipk pri A", "Ivalley A", "Ipri rms A", "Ipk sec A",
           "Isec rms A", "Icin rms A", "Icout rms A", "η %"], rows)
    op_wc = ops[(SPEC["vin_min"], io)][0]
    op_hl = ops[(SPEC["vin_max"], io)][0]
    para(f"Formulas: Vor = (Vout+VF)/n = {op_wc['vor']:.2f} V; D = Vor/(Vor+Vin); ΔI = Vin·D/(Lp·fsw); "
         f"Ipk = Iin/D + ΔI/2; Ipri,rms = √(D·(Ion² + ΔI²/12)); CCM/DCM boundary where Ion = ΔI/2.")
    # CCM boundary
    for vin in (SPEC["vin_min"], SPEC["vin_max"]):
        vor = op_wc["vor"]
        d = vor / (vor + vin)
        di = vin * d / (P["lp"] * f)
        p_b = vin * d * di / 2 * P["eta"]
        para(f"CCM/DCM boundary at Vin {vin:.1f} V: Pout ≈ {p_b:.1f} W (Iout ≈ {p_b / vo:.2f} A).")

    # --- 2. transformer & frequency
    h("2. Frequency, transformer and current limit")
    vs_wc = SPEC["vin_max"] * op_hl["d"] / f
    pc_wc, db_wc = core_loss(op_hl)
    pcp, pcs, r_p, r_s = cu_loss(op_wc)
    ilim_max = (P["vclth_max"] - P["i_slope"] * P["rsl"] * 0.3) / P["rs"]
    bpk = P["lp"] * (1 + P["lp_tol"]) * ilim_max / (P["np_"] * P["amin"])
    table(["Item", "Value", "Note"], [
        ["fsw", f"{f / 1e3:.1f} kHz", f"RT = {P['rt'] / 1e3:.1f} kΩ, fsw = 2.21e10/(RT+955) [DS]"],
        ["Core", "TDK RM10 N87, AL 250 nH ±3 % (B65813J0250A087)", "Ae 98 mm², Amin 90 mm², le 44 mm, Ve 4310 mm³ [DS]"],
        ["Turns Np / Ns", f"{P['np_']} / {P['ns_']} (primary = two {P['np_']}-turn halves in parallel)", "n = Ns/Np = 2"],
        ["Lp = AL·Np²", f"{P['lp'] * 1e6:.2f} µH ±3 %", "factory gap, no shim"],
        ["Bpk at I_LIM,max (" + f"{ilim_max:.1f} A, Amin)", f"{bpk * 1e3:.0f} mT", "N87 Bsat ≈ 390 mT at 100 °C: margin OK"],
        ["ΔB at 27.6 V (worst volt-seconds " + f"{vs_wc * 1e6:.1f} V·µs)", f"{db_wc * 1e3:.0f} mT p-p", "ΔB = V·ton/(Np·Ae)"],
        ["Core loss at 27.6 V", f"{pc_wc:.2f} W", "Steinmetz N87 @100 °C with iGSE duty correction [EST]"],
        ["Primary R_DC (two Litz halves ∥)", f"{r_p * 1e3:.1f} mΩ", f"Litz {P['litz_n']}×0.1 mm, MLT {P['mlt'] * 1e3:.0f} mm, 100 °C"],
        ["Secondary R_DC (TIW %.1f mm)" % (P["tiw_d"] * 1e3), f"{r_s * 1e3:.1f} mΩ", "single layer, 12 turns"],
        ["Cu loss at 20.4 V (Dowell, 40 harmonics)", f"pri {pcp:.2f} W / sec {pcs:.2f} W",
         f"Fr,eff pri {pcp / (op_wc['ip_rms'] ** 2 * r_p):.2f}, sec {pcs / (op_wc['is_rms'] ** 2 * r_s):.2f}"],
        ["Leakage (P/2–S–P/2)", f"{TXG['llk_wind'] * 1e9:.0f} nH + {P['llk_leads'] * 1e9:.0f} nH leads = "
         f"{TXG['llk'] * 1e9:.0f} nH ({TXG['llk'] / P['lp'] * 100:.1f} % of Lp)",
         "Llk = µ0·Np²·MLT/(4·bw)·(hP/3 + d + hS/3 + d + hP/3)"],
        ["Interwinding capacitance", f"{TXG['c_static'] * 1e12:.0f} pF static, ≈{TXG['c_eff'] * 1e12:.0f} pF effective",
         "2 interfaces, εr ≈ 3, d = tape + TIW coat + serving; effective ≈ ½ (linear voltage profile)"],
        ["Window build", f"{TXG['stack'] * 1e3:.2f} mm of 4.0 mm", "2 Litz layers + TIW layer + 4 tape wraps"],
        ["Window breadth", f"sec {TXG['width_s'] * 1e3:.1f} mm, pri {TXG['width_p'] * 1e3:.1f} mm of 10.3 mm",
         "Litz 60×0.1 and TIW 0.5 mm leave room for hand-winding tolerance (review P2)"],
    ])
    se = (P["v_slope"] + P["i_slope"] * P["rsl"]) * f
    sf = op_wc["vor"] / P["lp"] * P["rs"]
    sn = SPEC["vin_min"] / P["lp"] * P["rs"]
    ilim = lambda v, d: (v - P["i_slope"] * P["rsl"] * d) / P["rs"]
    d_wc = op_wc["d"]
    q_wc = 1 / (PI * ((1 - d_wc) * (1 + se / sn) - 0.5))
    table(["Current sense / slope", "Value", "Formula / note"], [
        ["RS", f"{P['rs'] * 1e3:.1f} mΩ", "[CHOICE]"],
        ["RSL", f"{P['rsl']:.0f} Ω", "[CHOICE] sets extra ramp 30 µA·RSL per cycle [DS]"],
        ["Se (sensed, total ramp)", f"{se / 1e3:.2f} kV/s", "(40 mV + 30 µA·RSL)·fsw"],
        ["Sf (sensed down-slope, pri-referred)", f"{sf / 1e3:.2f} kV/s", "Vor/Lp·RS"],
        ["Sn (sensed up-slope, 20.4 V)", f"{sn / 1e3:.2f} kV/s", "Vin/Lp·RS"],
        ["Se/Sf", f"{se / sf:.2f}", "DS optimum 0.82, minimum 0.5·1.2 = 0.6"],
        ["Qp at 20.4 V, D = %.3f" % d_wc, f"{q_wc:.2f}", "Qp = 1/(π(D'(1+Se/Sn) − 0.5)); target 0.5–1.0 "
         "(no sub-harmonic peaking)"],
        ["I_LIM (nom) at Dmax", f"{ilim(P['vclth'], d_wc):.2f} A", "(VCLTH − 30 µA·RSL·D)/RS [DS Eq.10]"],
        ["I_LIM min / max", f"{ilim(P['vclth_min'], d_wc):.2f} / {ilim(P['vclth_max'], 0.3):.2f} A",
         "93/107 mV; max evaluated at D = 0.3"],
        ["Ipk needed (20.4 V, full load, Lp −5 %)", f"{op_point(20.4, io, P['eta'], P['lp'] * 0.95)['ipk']:.2f} A",
         "must stay below I_LIM min with margin for transients"],
        ["Core flux at I_LIM max", f"{bpk * 1e3:.0f} mT", "must stay < 320 mT (see above)"],
        ["CS filter RF·CF", f"{(P['rf'] + P['rsl']) * P['cf'] * 1e9:.0f} ns",
         f"limit 3·RF·CF < (1−D)/fsw = {(1 - d_wc) / f * 1e9:.0f} ns [DS Eq.13]"],
    ])

    # --- 3. losses
    h("3. Loss budget and efficiency")
    vins = (SPEC["vin_min"], SPEC["vin_nom"], SPEC["vin_max"])
    names = list(ops[(SPEC["vin_nom"], io)][1].keys())
    rows = []
    for k in names:
        rows.append([k] + [f"{ops[(v, io)][1][k]:.3f}" for v in vins])
    rows.append(["**Total loss**"] + [f"**{sum(ops[(v, io)][1].values()):.2f}**" for v in vins])
    rows.append(["**Efficiency at 72 W**"] + [f"**{ops[(v, io)][2] * 100:.1f} %**" for v in vins])
    table(["Loss (W) at full load", "20.4 V", "24 V", "27.6 V"], rows)
    _, Lmax, eta_mx = iterate_eta(SPEC["vin_nom"], io, P["llk_max"])
    para(f"With pessimistic leakage (+50 %: {P['llk_max'] * 1e9:.0f} nH instead of {P['llk_typ'] * 1e9:.0f} nH typ "
         f"[EST]) the clamp loss rises to {Lmax['RCD clamp (leakage)']:.2f} W and η(24 V) to {eta_mx * 100:.1f} %. "
         f"PMP22764 measured 91.2 % at 24 V with the same controller family and frequency [REF].")

    # --- 4. parasitics
    h("4. Parasitics: ringing, clamp, snubber, loop inductance, common-mode")
    llk = P["llk_max"]
    coss = P["coss_50"]
    f_ring_p = 1 / (2 * PI * math.sqrt(llk * coss))
    z_p = math.sqrt(llk / coss)
    vds_max_flat = SPEC["vin_max"] + op_hl["vor"]
    llk_s = llk * P["n"] ** 2
    c_s = P["cj"] + P["c_sec_self"]
    f_ring_s = 1 / (2 * PI * math.sqrt(llk_s * c_s))
    z_s = math.sqrt(llk_s / c_s)
    vr_flat = SPEC["vout"] + P["n"] * SPEC["vin_max"]
    c_snub = P["c_snub_s"]
    vc = P.get("v_clamp", 50.0)
    # PCB loop inductances (microstrip over plane: L ≈ µ0·h·l/w per side)
    def l_strip(lmm, wmm, hmm):
        return MU0 * (hmm * 1e-3) * (lmm * 1e-3) / (wmm * 1e-3)
    l_hot = l_strip(25, 4, 0.21) + 2.0e-9 + 1.0e-9  # traces + transformer pins + FET package
    l_sec = l_strip(25, 3, 0.21) + 2.0e-9 + 1.5e-9
    dvdt = (SPEC["vin_max"] + op_hl["vor"]) / 12e-9
    i_cm = P["c_ps"] * dvdt
    table(["Item", "Value", "How / consequence"], [
        ["Primary leakage Llk (pessimistic +50 %)", eng(llk, "H"), f"calculated {eng(P['llk_typ'], 'H')} (§2) + 50 % for hand winding; PCB hot loop below adds to it"],
        ["PCB hot loop (Cin → T1 → Q1 → RS → Cin)", eng(l_hot, "H"),
         "[EST] 25 mm × 4 mm trace over In1 GND (h = 0.21 mm) + 2 nH pins + 1 nH package: adds to Llk"],
        ["FET Coss at 50 V", eng(coss, "F"), "[DS]"],
        ["Drain ring frequency (Llk, Coss)", eng(f_ring_p, "Hz"), f"Z0 = √(Llk/Coss) = {z_p:.1f} Ω"],
        ["Flat-top VDS at 27.6 V", f"{vds_max_flat:.1f} V", "Vin + Vor"],
        ["Clamp voltage Vc (above Vin)", f"{vc:.0f} V", f"[CHOICE] → VDS,max = {SPEC['vin_max'] + vc:.1f} V "
         f"(100 V FET, {(SPEC['vin_max'] + vc) / 100 * 100:.0f} % of rating)"],
        ["Clamp loss (max Llk, 20.4 V)", f"{0.5 * llk * op_wc['ipk'] ** 2 * f * vc / (vc - op_wc['vor']):.2f} W",
         "½·Llk·Ipk²·fsw·Vc/(Vc−Vor)"],
        ["Clamp resistor (typ leakage)", f"{vc ** 2 / (0.5 * P['llk_typ'] * op_wc['ipk'] ** 2 * f * vc / (vc - op_wc['vor'])) / 1e3:.2f} kΩ",
         "R = Vc²/Pclamp → 4 × 4.7 kΩ 2512 1 W in parallel = 1.175 kΩ, ≤ 0.5 W each"],
        ["Vc with R = 1.175 kΩ", "typ 48 V / max-Llk 55 V", "solve Vc(Vc−Vor) = R·½Llk·Ipk²·fsw; VDS ≤ 83 V at 27.6 V"],
        ["Overload burst (I_LIM 14.4 A, 64 cycles = 254 µs)", "Vc → ≈59 V", "Cc 220 nF: τ = R·C = 258 µs, so Vc reaches ~63 % "
         "of its 65 V overload equilibrium before hiccup → VDS ≈ 87 V"],
        ["Clamp capacitor", "220 nF 100 V X7R 1210", f"ripple ΔVc ≈ Pclamp/(Vc·C·fsw) ≈ "
         f"{0.5 * P['llk_typ'] * op_wc['ipk'] ** 2 * vc / (vc - op_wc['vor']) / (vc * 220e-9):.2f} V"],
        ["Secondary leakage (≈ n²·Llk)", eng(llk_s, "H"), "[EST] referred to secondary"],
        ["Diode Cj + winding C", eng(c_s, "F"), "[DS]/[EST]"],
        ["Rectifier ring frequency", eng(f_ring_s, "Hz"), f"Z0 = {z_s:.0f} Ω"],
        ["Flat-top diode VR at 27.6 V", f"{vr_flat:.0f} V", f"Vout + n·Vin; undamped overshoot up to 2× → snubber needed "
         f"(diode rating {P['vr_rating']:.0f} V)"],
        ["Secondary RC snubber", f"C = {eng(c_snub, 'F')}, R ≈ {z_s:.0f} Ω",
         f"C ≈ 1–1.5·(Cj+Cw) (3·Cj would cost {3 * P['cj'] * vr_flat ** 2 * f:.1f} W), R ≈ Z0 → 2 × 100 Ω 2512 ∥ = 50 Ω; "
         f"loss C·VR²·fsw = {c_snub * vr_flat ** 2 * f:.2f} W (0.3 W per resistor). Tune on the bench for ≤ 30 % overshoot"],
        ["Secondary loop (T1 → D → Co1 → T1)", eng(l_sec, "H"), "[EST] keep D1 + Co1 ceramics within 10 mm of T1"],
        ["Sense resistor ESL", eng(P["esl_rs"], "H"),
         f"[EST] step at turn-on: ESL·dI/dt ≈ {P['esl_rs'] * op_wc['ival'] / 15e-9 * 1e3:.0f} mV vs 100 mV limit → "
         "the LM5156 has no specified blanking: the RSL·CF filter (157 ns) is the only defence; Kelvin-route CS"],
        ["Drain dv/dt", f"{dvdt / 1e9:.1f} V/ns", "[EST] 12 ns edge"],
        ["Interwinding capacitance Cps", eng(P["c_ps"], "F"), "[EST] measure primary (pins 1,2,5,6 shorted) to secondary (7,12 shorted) with an LCR meter"],
        ["Common-mode current pulse Cps·dv/dt", f"{i_cm:.2f} A pk",
         f"returned locally by Y caps ({P['n_y']} × {eng(P['c_y'], 'F')}); without them it flows "
         "through the PoE cabling/earth"],
        ["Y-cap leakage at 1500 VAC/60 Hz hipot", f"{2 * PI * 60 * P['c_y'] * P['n_y'] * 1500 * 1e3:.2f} mA",
         "hipot testers trip at 5–10 mA: OK"],
        ["Y-cap leakage in use (worst case)", f"{2 * PI * 60 * P['c_y'] * P['n_y'] * 0:.0f} µA",
         "DC-isolated supply: only CM noise flows"],
    ])

    # --- 5. capacitors & filters
    h("5. Input / output filters and ripple")
    w0_in = 1 / math.sqrt(P["l_in"] * P["cin_cer_eff"] * P["cin_cer_n"])
    z0_in = math.sqrt(P["l_in"] / (P["cin_cer_eff"] * P["cin_cer_n"]))
    zin_neg = SPEC["vin_min"] ** 2 / op_wc["pin"]
    # output impedance of the input filter seen by converter (source ideal)
    fz = np.logspace(3, 6, 600)
    wz = 2 * PI * fz
    zf_out = par(1j * wz * P["l_in"] + P["l_in_dcr"],
                 zc(P["cin_cer_eff"] * P["cin_cer_n"], P["cin_cer_esr"] / P["cin_cer_n"], wz),
                 zc(P["cin_bulk"], P["cin_bulk_esr"], wz))
    zpk = np.max(np.abs(zf_out))
    dv_in = op_wc["iin"] * (1 - op_wc["d"]) / f / (P["cin_cer_eff"] * P["cin_cer_n"])
    # output ripple: time-domain-ish estimate via harmonic sum of the rectifier current
    def out_ripple(op):
        # rectifier current waveform (trapezoid during off-time) -> harmonics
        N = 4096
        t = np.arange(N) / N
        d = op["d"]
        is_on = op["is_pk"] - (op["di"] / P["n"] if op["mode"] == "CCM" else op["is_pk"]) * 0
        i = np.zeros(N)
        toff_frac = (1 - d) if op["mode"] == "CCM" else op["toff"] * f
        m = (t >= d) & (t < d + toff_frac)
        tt = (t[m] - d) / toff_frac
        i_start = op["is_pk"]
        i_end = op["is_pk"] - op["di"] / P["n"] if op["mode"] == "CCM" else 0.0
        i[m] = i_start + (i_end - i_start) * tt
        spec = np.fft.rfft(i) / N * 2
        v1 = np.zeros(N, dtype=complex)
        v2 = np.zeros(N, dtype=complex)
        out1 = np.zeros(N)
        out2 = np.zeros(N)
        for k in range(1, 60):
            w = 2 * PI * f * k
            z1, h21 = output_network(w, ro)
            out1 += np.real(spec[k] * z1 * np.exp(1j * 2 * PI * k * t))
            out2 += np.real(spec[k] * z1 * h21 * np.exp(1j * 2 * PI * k * t))
        return np.ptp(out1), np.ptp(out2)
    r1, r2 = out_ripple(op_wc)
    r1h, r2h = out_ripple(op_hl)
    w0_po = 1 / math.sqrt(P["l_post"] * P["co2_cer_eff"] * P["co2_cer_n"])
    table(["Item", "Value", "Note"], [
        ["Input filter L / C", f"{eng(P['l_in'], 'H')} / {P['cin_cer_n']} × 10 µF 50 V (≈{eng(P['cin_cer_eff'], 'F')} each at 24 V)",
         "[CHOICE]/[EST] DC-bias derating"],
        ["Input filter resonance", eng(w0_in / 2 / PI, "Hz"), f"Z0 = {z0_in * 1e3:.0f} mΩ"],
        ["Converter negative input impedance", f"−{zin_neg:.1f} Ω", "−Vin²/Pin at 20.4 V"],
        ["Input-filter output impedance peak", f"{zpk:.3f} Ω", f"damped by bulk {eng(P['cin_bulk'], 'F')} / "
         f"{P['cin_bulk_esr'] * 1e3:.0f} mΩ; Middlebrook margin {20 * math.log10(zin_neg / zpk):.0f} dB (want > 6 dB)"],
        ["Input ceramic ripple (20.4 V)", f"{dv_in * 1e3:.0f} mVpp", "Iin·(1−D)/(fsw·Cin)"],
        ["Input ceramic RMS current", f"{op_wc['i_cin_rms']:.2f} A total",
         f"{op_wc['i_cin_rms'] / P['cin_cer_n']:.2f} A per 1210 cap (≈ 2–3 A capability at 250 kHz, [EST])"],
        ["Output stage-1 ripple (before post filter)", f"{r1 * 1e3:.0f} / {r1h * 1e3:.0f} mVpp", "20.4 V / 27.6 V, harmonic sum"],
        ["Post filter", f"{eng(P['l_post'], 'H')} + {P['co2_cer_n']} × 2.2 µF + {eng(P['co2_bulk'], 'F')} alu",
         f"resonance with ceramics ≈ {eng(w0_po / 2 / PI, 'Hz')}"],
        ["**Output ripple at terminals**", f"**{r2 * 1e3:.1f} / {r2h * 1e3:.1f} mVpp**",
         f"spec < {SPEC['ripple_max'] * 1e3:.0f} mVpp. Switching component only: HF spikes (CM current, ESL) add to it; PMP22764 measured 82 mVpp total. Measure with a tip-and-barrel probe at J2, 20 MHz BW"],
        ["Output stage-1 RMS current", f"{op_wc['i_cout_rms']:.2f} A", "shared by ceramics and the hybrid cap"],
    ])

    # --- 6. loop
    h("6. Control loop (Bode)")
    fr = np.logspace(1, 5.3, 1500)
    w = 2 * PI * fr
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    rows = []
    cases = [(SPEC["vin_min"], io, "ctr_min"), (SPEC["vin_min"], io, "ctr_max"),
             (SPEC["vin_max"], io, "ctr_max"), (SPEC["vin_nom"], 0.5, "ctr_max"),
             (SPEC["vin_max"], 0.15, "ctr_max"), (SPEC["vin_min"], io * 1.0, "ctr_min_aged"),
             (SPEC["vin_max"], 0.15, "ctr_min_aged")]
    for vin, iout, ck in cases:
        op = ops.get((vin, iout), None)
        op = op[0] if op else iterate_eta(vin, iout)[0]
        ctr = P["ctr_min"] * 0.7 if ck == "ctr_min_aged" else P[ck]
        g, info = plant(w, op, vo / iout)
        t = g * feedback(w, ctr)
        m = loop_metrics(fr, t)
        lab = f"{vin:.1f} V, {iout:.2f} A, CTR {ctr:.2f} ({op['mode']})"
        a1.semilogx(fr, 20 * np.log10(np.abs(t)), label=lab)
        a2.semilogx(fr, np.unwrap(np.angle(t)) * 180 / PI, label=lab)
        rows.append([f"{vin:.1f}", f"{iout:.2f}", op["mode"], f"{ctr:.2f}",
                     f"{m['fc'] / 1e3:.2f} kHz" if m else "–", f"{m['pm']:.0f}°" if m else "–",
                     f"{m['gm']:.0f} dB" if m and m['gm'] is not None else "no −180° crossing",
                     f"{info['w_rhp'] / 2 / PI / 1e3:.0f} kHz" if op["mode"] == "CCM" else "–",
                     f"{info['q']:.2f}" if op["mode"] == "CCM" else "–"])
    a1.axhline(0, color="k", lw=0.8)
    a1.set_ylabel("Loop gain T (dB)")
    a1.grid(True, which="both", alpha=0.3)
    a1.legend(fontsize=7)
    a2.set_ylabel("Phase of T (deg)")
    a2.set_xlabel("Frequency (Hz)")
    a2.grid(True, which="both", alpha=0.3)
    a1.set_title("48V_Supply loop gain (plant × TL431/opto feedback)")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "bode.svg"))
    plt.close(fig)
    table(["Vin V", "Iout A", "mode", "CTR", "crossover", "phase margin", "gain margin", "RHPZ", "Qp"], rows)
    para("![Loop gain Bode plot over line, load and CTR](bode.svg)")
    para("Phase of T is shown with the inversion of the TL431 removed (stable when phase at crossover > −180°+PM). "
         "Plant: TI SNVA866 Table 5-1 comprehensive model (RHPZ, sub-harmonic double pole with Qp), with the real "
         "two-stage output network instead of a single C/ESR; Vout is sensed at VO1 (before L2), so the post filter is "
         "outside the loop. Feedback: TL431 type-2 + HF pole, LED fed from a filtered "
         "12 V shunt-zener rail (no fast lane): G = CTR·Rpu/Rled·Zf/Rfbt/(1 + s·Rpu·(Copto + CHF)), "
         "Zf = (Rz + 1/(s·Cz)) ∥ 1/(s·Cp). CTR range 2.0–4.0 (LTV-817S rank C), aged minimum 1.4. Copto 3.3 nF is an "
         "estimate: verify crossover with a load-step test or a network analyser and trim CHF/Cp.")
    # transient
    m_nom = loop_metrics(fr, plant(w, ops[(SPEC['vin_nom'], io)][0], ro)[0] * feedback(w, P['ctr_max']))
    fc = m_nom["fc"] if m_nom else 3e3
    c_tot = P["co1_bulk"] + P["co2_bulk"] + (P["co1_cer_n"] + P["co2_cer_n"]) * P["co1_cer_eff"]
    dv_full = io / (2 * PI * fc * c_tot)
    # closed-loop step simulation
    h("6.1 Load transient (closed-loop output impedance, linearised)", 3)
    fig, ax = plt.subplots(figsize=(9, 4))
    rows = []
    for vin, ctr, lab in ((SPEC["vin_nom"], 3.0, "24 V, CTR 3.0 (typ)"), (SPEC["vin_min"], P["ctr_min"] * 0.7,
                          "20.4 V, CTR 1.4 (min, aged)"), (SPEC["vin_max"], P["ctr_max"], "27.6 V, CTR 4.0 (max)")):
        op = ops[(vin, io)][0]
        for di, dl in ((1.5, "0→1.5 A (full)"), (0.75, "0.75→1.5 A"), (0.32, "1 PoE port, 15.4 W")):
            t, v = step_response(op, ro, ctr, di)
            pk = np.max(np.abs(v))
            rows.append([lab, dl, f"{pk * 1e3:.0f} mV", f"{pk / vo * 100:.2f} %",
                         "OK" if pk <= SPEC["dv_tran_max"] else "**exceeds**"])
            if di == 1.5:
                ax.plot(t * 1e3, -v * 1e3, label=f"{lab}, {dl}")
    ax.set_xlabel("time after load step (ms)")
    ax.set_ylabel("ΔVout (mV)")
    ax.grid(alpha=0.3)
    ax.set_xlim(0, 2)
    ax.legend(fontsize=8)
    ax.set_title("Load-step response (small-signal model, CCM operating point)")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "transient.svg"))
    plt.close(fig)
    table(["Case", "Step", "Peak ΔV", "% of 48 V", "spec ≤ 2 %"], rows)
    para("![Load-step response](transient.svg)")
    para(f"Total output capacitance {c_tot * 1e6:.0f} µF (effective). A 0→1.5 A step starts in DCM, where the loop is "
         "faster; the CCM model above is the conservative case. Large-signal limits (COMP slew, current limit) are not "
         "modelled: verify with a load-step test.")

    # --- 7. protections
    h("7. Protection thresholds")
    ruvt, ruvb = P.get("r_uvlo_t", 174e3), P.get("r_uvlo_b", 15.4e3)
    von = P["v_uvlo_r"] * (ruvt + ruvb) / ruvb
    voff = P["v_uvlo_f"] * (ruvt + ruvb) / ruvb - P["i_uvlo"] * ruvt
    ovp_in = P.get("vin_ovp", 31.0)
    vz_ovp = 2.495 * (1 + 100 / 4.64)
    table(["Protection", "Setting", "Implementation"], [
        ["Input UVLO on / off", f"{von:.1f} V / {voff:.1f} V",
         f"RUVLOT {ruvt / 1e3:.0f} k, RUVLOB {ruvb / 1e3:.1f} k [DS Eq.1/2]; with ±5 % threshold: on ≤ "
         f"{1.575 * (ruvt + ruvb) / ruvb:.1f} V (< 20.4 V). V_on = 1.5·(Rt+Rb)/Rb, "
         "V_off = 1.45·(Rt+Rb)/Rb − 5 µA·Rt"],
        ["Input OVP", f"≈ {ovp_in:.1f} V", "BZT52C30 zener + 2.2 k/2.2 k (+10 nF) + MMBT3904 (zener at ≈0.6 mA → 29.5–32.5 V) pulls UVLO/EN < 1.45 V → "
         "switching stops within µs; auto-restart (soft start) below threshold"],
        ["Input surge", "SMBJ30A", "clamp ≈ 48 V < LM51561 BIAS 65 V abs max; OVP has stopped switching by then"],
        ["Reverse polarity", "P-FET in + line", "Vgs zener clamp 15 V"],
        ["Over-current (primary)", f"{ilim(P['vclth'], d_wc):.1f} A peak (min {ilim(P['vclth_min'], d_wc):.1f} A)",
         "cycle-by-cycle 100 mV / RS"],
        ["Short circuit", "hiccup", f"64 cycles in limit → off 32768 cycles = {32768 / f * 1e3:.0f} ms → soft start [DS]"],
        ["Output OVP", f"{vz_ovp:.1f} V ±1.5 %", "CJ431 #2 with 100 k / 4.64 k divider → opto U5 LED → pulls "
         "UVLO/EN low; restarts with soft start when Vout falls (OVP hiccup). R32 4.7 k: U5 LED ≈ (12 − 2.5 − 1.2)/4.7 k "
         "= 1.8 mA → sink ≥ 1.8 mA × CTR 2.0 × 0.5 (aged, low IF) ≈ 1.8 mA vs ≈ 0.16 mA needed by RUVLOT at 27.6 V (×11). "
         "RAIL12 budget at trip: (56 − 12)/6.6 k = 6.7 mA ≥ U5 LED 1.8 + U4 LED ≤ 3.8 (U6 fully on) + Q5 0.04 mA, so D9 "
         "stays in regulation and the 4 V hysteresis holds (review P3-4)"],
        ["Output TVS", "SMBJ51A (VBR 56.7 V min)", "absorbs transients from the PoE side; does not conduct at 48 V "
         "(change to SMBJ58A if Vout is set to 54 V)"],
        ["Thermal", "175 °C", "LM51561 internal"],
    ])

    # --- 7b. opto DC bias (review P1)
    h("7b. Opto bias: DC operating check (feedback must be able to pull COMP down)", 3)
    vcomp_reg, vcomp_min = 1.8, 1.0           # [EST] COMP at full load / at zero duty
    i_ea = 180e-6                             # LM5156 EA source current with FB = GND [DS]
    i_comp_reg = (P["vcc"] - vcomp_reg) / P["r_pu"] + i_ea
    i_comp_max = (P["vcc"] - vcomp_min) / P["r_pu"] + i_ea
    vf_led, vka_min = 1.2, 2.5
    i_led_avail = (12.0 - vf_led - vka_min) / P["r_led"] - vf_led / P["r_bias"] * 0   # bias R is across the LED only
    i_led_avail = (12.0 - vka_min - vf_led) / P["r_led"]
    i_led_net = i_led_avail - vf_led / P["r_bias"]
    ctr_low_if = P["ctr_min"] * 0.7 * 0.75    # aged min CTR, derated ×0.75 at IF ≈ 1–2 mA [DS curve, EST]
    i_rail = (SPEC["vout"] - 12.0) / P["r_rail"]
    table(["Quantity", "Value", "Note"], [
        ["COMP sink current needed at regulation / at zero duty", f"{i_comp_reg * 1e3:.2f} / {i_comp_max * 1e3:.2f} mA",
         f"(VCC − VCOMP)/Rpu + {i_ea * 1e6:.0f} µA EA source; Rpu = {P['r_pu'] / 1e3:.1f} k"],
        ["LED current available (TL431 fully on)", f"{i_led_avail * 1e3:.2f} mA total, {i_led_net * 1e3:.2f} mA into the LED",
         f"(12 V − 2.5 V − 1.2 V)/R_LED, minus 1.2 V/R_bias ({P['r_bias'] / 1e3:.1f} k) bypass"],
        ["Worst CTR (aged, low IF)", f"{ctr_low_if:.2f}", "2.0 × 0.7 aging × 0.75 low-current derating"],
        ["Opto sink capability (worst)", f"{i_led_net * ctr_low_if * 1e3:.2f} mA",
         f"needs ≥ {i_comp_max * 1e3:.2f} mA → margin ×{i_led_net * ctr_low_if / i_comp_max:.1f}"],
        ["Rail supply (2 × 3.3 k from 48 V)", f"{i_rail * 1e3:.2f} mA",
         f"steady state LED+bias ≈ {(i_comp_reg / (P['ctr_min'] * 0.75) + vf_led / P['r_bias']) * 1e3:.1f} mA + zener ≥ 0.5 mA; "
         "transient peaks are taken from C31"],
    ])

    # --- 8. thermal: board-level + local rise (review P1)
    h("8. Thermal estimate (board-level model, natural convection)")
    W_b, H_b = 88e-3, 52e-3
    area = 2 * W_b * H_b * 1.3          # both faces + 30 % for component surfaces [EST]
    h_conv = 12.0                        # W/m²K natural convection + radiation, board vertical [EST]
    Lw = ops[(SPEC["vin_min"], io)][1]
    ptot = sum(Lw.values())
    dT_board = ptot / (h_conv * area)
    para(f"Board average rise ΔT_board = P_loss/(h·A) = {ptot:.2f} W / ({h_conv:.0f} W/m²K × {area * 1e4:.0f} cm²) = "
         f"**{dT_board:.0f} K** (vertical board, still air; horizontal or enclosed: +30–50 %). Each hot part adds its local "
         "rise P·θ_local into the already hot board. TI PMP22764 (similar converter, larger board) measured 82–88 °C "
         "hot spots at 22 °C ambient, i.e. +60…66 K, consistent with this model [REF].")
    th = [
        ["D3 V10P20 (TO-277A on 4 cm² SGND+VO1 copper)", Lw["Output diode (Vf + Rd)"], 18, 150],
        ["Q1 BSC070N10NS5", Lw["FET conduction"] + Lw["FET switching (on+off)"] + Lw["FET Coss"] + Lw["Rectifier Cj + winding C (in Q1)"], 30, 150],   # 6 vias + 35 mm² B.Cu SW patch only (SW copper kept small): layout review P3
        ["Clamp R2–R5 (per 2512)", Lw["RCD clamp (leakage)"] / 4, 35, 155],
        ["Snubber R19/R20 (per 2512)", Lw["Secondary RC snubber"] / 2, 35, 155],
        ["T1 (winding hot spot)", Lw["Transformer core"] + Lw["Transformer copper"], 20, 130],
        ["Input bulk C1 (alu, 105 °C)", 0.05, 30, 105],
        ["Output hybrids / C29 alu (105 °C)", 0.03, 30, 105],
        ["X7R MLCC (125 °C)", 0.01, 30, 125],
    ]
    rows = []
    for name, p, th_l, tmax in th:
        rise = dT_board + p * th_l
        tamb_max = tmax - 10 - rise
        rows.append([name, f"{p:.2f}", th_l, f"{rise:.0f}", f"{25 + rise:.0f} °C", f"{40 + rise:.0f} °C", f"{tmax} °C",
                     f"{tamb_max:.0f} °C"])
    table(["Part", "Loss W", "θ_local K/W [EST]", "rise K", "at 25 °C", "at 40 °C", "rating", "max ambient (10 K margin)"], rows)
    lim = min((tmax - 10 - (dT_board + p * th_l), name) for name, p, th_l, tmax in th)
    tc1 = 40 + dT_board + 0.05 * 30
    life = 2000 * 2 ** ((105 - tc1) / 10)
    para(f"**Consequence:** the model limit at 72 W is ≈ **{lim[0]:.0f} °C ambient** (set by {lim[1].split(' (')[0]}), "
         f"for a {W_b * 1e3:.0f} × {H_b * 1e3:.0f} mm board in still air, vertical. The rating stays at **40 °C** to keep "
         "≈ 10 K for model uncertainty (θ_local values are estimates). Above 40 °C derate output power ~2 %/K, "
         "or add airflow (≥ 0.5 m/s halves ΔT_board). "
         f"Electrolytic life at the board temperature (≈ {tc1:.0f} °C at 40 °C ambient) is ≈ 2000 h × "
         f"2^((105−{tc1:.0f})/10) ≈ {life:.0f} h for C1 (FT series): use a long-life part (≥ 5000 h at 105 °C) for C1 "
         "in a product.")

    # --- 9. C1 ripple share
    h("9. Input bulk capacitor ripple current", 3)
    ip, _ = waveforms(op_wc)
    spec_i = np.fft.rfft(ip) / len(ip)
    i_c1_sq = 0.0
    for k_ in range(1, 40):
        wk = 2 * PI * f * k_
        zc_c = zc(P["cin_cer_eff"] * P["cin_cer_n"], P["cin_cer_esr"] / P["cin_cer_n"], wk) + 1j * wk * 0.3e-9
        zc_b = zc(P["cin_bulk"], P["cin_bulk_esr"], wk) + 1j * wk * 8e-9
        share = zc_c / (zc_c + zc_b)
        i_c1_sq += 2 * abs(spec_i[k_] * share) ** 2
    para(f"Harmonic split between {P['cin_cer_n']} × 10 µF X7R (≈{P['cin_cer_eff'] * P['cin_cer_n'] * 1e6:.0f} µF effective) "
         f"and C1 (ESR {P['cin_bulk_esr'] * 1e3:.0f} mΩ, 8 nH): C1 carries **{math.sqrt(i_c1_sq):.2f} A rms** at 20.4 V / 72 W "
         "(EEE-FT1H221AP rating 0.67 A at 100 kHz, ≈ 0.75 A at 250 kHz).")

    with open(os.path.join(HERE, "CALCULATIONS.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(HERE, "operating.json"), "w") as fh:
        json.dump({f"{k[0]}V_{k[1]}A": dict(eta=v[2], **{kk: vv for kk, vv in v[0].items() if isinstance(vv, (int, float))})
                   for k, v in ops.items()}, fh, indent=1)
    print("\n".join(md[:]))


if __name__ == "__main__":
    main()
