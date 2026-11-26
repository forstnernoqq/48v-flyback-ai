#!/usr/bin/env python3
"""48V_Supply plan drawings. python3 diagrams/make_diagrams.py  -> diagrams/*.svg"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import Svg, C, res, cap, ind, gnd, zener_v, mosfet, tag, dim, text_w  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))


def diode_h(s, x1, y, x2, col="ink", label=None):
    """horizontal diode, anode at x1, cathode at x2 (x1 < x2)."""
    m = (x1 + x2) / 2
    s.line([(x1, y), (m - 8, y)], col)
    s.path(f"M{m-8},{y-8} L{m-8},{y+8} L{m+7},{y} Z", stroke=col, fill="#ffffff")
    s.line([(m + 7, y - 8), (m + 7, y + 8)], col, 1.8)
    s.line([(m + 7, y), (x2, y)], col)
    if label:
        s.text(m, y - 13, label, 10.5, "middle", fill="muted")


def diode_v(s, x, y1, y2, col="ink"):
    """vertical diode, anode y1 (top) -> cathode y2 (bottom)."""
    m = (y1 + y2) / 2
    s.line([(x, y1), (x, m - 8)], col)
    s.path(f"M{x-8},{m-8} L{x+8},{m-8} L{x},{m+7} Z", stroke=col, fill="#ffffff")
    s.line([(x - 8, m + 7), (x + 8, m + 7)], col, 1.8)
    s.line([(x, m + 7), (x, y2)], col)


def coil_v(s, x, y1, y2, col="ink", n=4, side=1):
    """vertical winding (humps to the side +1 right / -1 left)."""
    h = (y2 - y1) / n
    r = h / 2
    d = f"M{x},{y1} " + " ".join(f"a{r:.1f},{r:.1f} 0 0 {1 if side > 0 else 0} 0,{h:.1f}" for _ in range(n))
    s.path(d, stroke=col, sw=1.7)


# ------------------------------------------------------------------------------------------------
def block():
    s = Svg(1180, 520, "48V_Supply block diagram")
    s.text(20, 30, "Block diagram: isolated 24 V → 48 V / 1.5 A flyback (LM51561, 250 kHz)", 16, weight="bold")
    s.text(20, 50, "power path left → right; primary (PGND) left of the isolation barrier, secondary (SGND) right",
           11.5, fill="muted")
    y = 90
    s.box(20, y, 110, 90, "J1 input", ["20.4–27.6 V", "XT30 (THT)"], kind="ext")
    s.box(150, y, 140, 90, "Protection", ["fuse 8 A T", "rev. P-FET", "TVS SMBJ30A"], kind="pwr")
    s.box(310, y, 120, 90, "DM filter", ["1 µH + 220 µF", "+ 7×10 µF X7R"], kind="pwr")
    s.box(450, y, 160, 90, "Primary switch", ["BSC070N10NS5 100 V", "RCD clamp ≈48 V + TVS", "RS 7 mΩ"], kind="pwr")
    s.box(630, y - 10, 130, 110, "T1 flyback", ["hand-wound", "Np:Ns = 1:2", "Lp ≈ 10 µH", "TIW secondary"],
          kind="pwr", hand=True)
    s.box(780, y, 140, 90, "Rectifier", ["V10P20 200 V", "RC snubber", "44 µF hybrid+MLCC"], kind="pwr")
    s.box(940, y, 110, 90, "Post filter", ["2.2 µH", "220 µF + MLCC", "TVS SMBJ51A"], kind="pwr")
    s.box(1070, y, 95, 90, "J2 out", ["48 V 1.5 A", "JST VH"], kind="ext")
    for x1, x2 in ((130, 150), (290, 310), (430, 450), (610, 630), (760, 780), (920, 940), (1050, 1070)):
        s.line([(x1, y + 45), (x2, y + 45)], "pwr", 4, arrow=True)
    # barrier
    bx = 695
    s.line([(bx, 70), (bx, 490)], "warn", 2.2, dash="8 5")
    tag(s, bx, 508, "isolation barrier ≥ 1500 VAC, ≥ 3 mm gap all layers", col="warn")
    # control row
    yc = 250
    s.box(330, yc, 200, 100, "LM51561 controller", ["UVLO 18.5/17.0 V, hiccup OCP", "slope comp, soft start",
                                                     "FB = GND, COMP ← opto"], kind="dig")
    s.box(80, yc, 200, 100, "Input OVP", ["Vin > ≈31 V → pull", "UVLO/EN low (stop)"], kind="dig")
    s.box(600, yc + 15, 180, 70, "Opto U4 (feedback)", ["LTV-817S, 5 kV"], kind="dig")
    s.box(600, yc + 105, 180, 70, "Opto U5 (output OVP)", ["LTV-817S, 5 kV"], kind="dig")
    s.box(850, yc, 230, 100, "TL431 error amp", ["12 V shunt rail (no fast lane)", "type-2: 15 k + 68 nF ∥ 3.3 nF",
                                                 "Vout = 2.495·(1+100k/5.49k)"], kind="ana")
    s.box(850, yc + 120, 230, 70, "OVP comparator", ["2nd CJ431, trip ≈ 56 V"], kind="ana")
    # control lines
    s.line([(530, yc + 50), (600, yc + 50)], "dig", 1.8, dash="6 4", arrow_start=True)
    s.text(565, yc + 42, "COMP", 10, "middle", fill="dig")
    s.line([(850, yc + 50), (780, yc + 50)], "ana", 1.8, arrow=True)
    s.line([(850, yc + 155), (780, yc + 140)], "ana", 1.8, arrow=True)
    s.line([(600, yc + 140), (560, yc + 140), (560, yc + 85), (530, yc + 85)], "dig", 1.8, dash="6 4", arrow=True)
    s.text(470, yc + 140, "UVLO/EN pull-down", 10, "middle", fill="dig")
    s.line([(280, yc + 50), (330, yc + 50)], "dig", 1.8, dash="6 4", arrow=True)
    s.line([(530, y + 90), (530, yc)], "dig", 1.8, dash="6 4", arrow_start=True)
    s.text(536, yc - 20, "GATE, CS", 10, fill="dig")
    s.line([(1000, y + 90), (1000, yc)], "ana", 1.8, arrow=True)
    s.text(1006, yc - 20, "Vout sense", 10, fill="ana")
    s.line([(370, y + 90), (370, yc)], "dig", 1.8, dash="6 4", arrow=True)
    s.text(376, yc - 20, "VIN → BIAS, UVLO", 10, fill="dig")
    # Y caps
    s.box(600, 445, 180, 36, "Y2 caps 2 × 1 nF (THT)", [], kind="ext", ts=11)
    s.legend_item(30, 460, ("line", "pwr", None, 4), "power")
    s.legend_item(140, 460, ("line", "dig", "6 4", 1.8), "primary control")
    s.legend_item(300, 460, ("line", "ana", None, 1.8), "secondary sense")
    s.legend_item(30, 490, ("box", "hand_bg", "hand", "6 3"), "hand-wound / hand-fit")
    s.save(os.path.join(OUT, "block.svg"))


# ------------------------------------------------------------------------------------------------
def power_stage():
    s = Svg(1180, 560, "Power stage key circuit")
    s.text(20, 30, "Power stage: hot loops, clamp, snubber, sense (schematic level, not to scale)", 16, weight="bold")
    ytop, ybot = 110, 420
    # input
    s.text(30, ytop - 8, "VIN 24 V", 12, weight="bold", fill="pwr")
    s.line([(30, ytop), (330, ytop)], "pwr", 2.4)
    for x, lab in ((70, "Cbulk"), (150, "7×10 µF")):
        s.dot(x, ytop)
        cap(s, x, ytop, x, ybot)
        s.text(x - 6, (ytop + ybot) / 2 - 18, lab, 10.5, "end" if x == 70 and False else "middle", fill="muted")
    # transformer primary
    xp = 330
    s.dot(xp, ytop)
    s.line([(xp, ytop), (xp, 150)], "pwr", 2.4)
    coil_v(s, xp, 150, 250, "pwr", 4, side=1)
    s.dot(xp - 10, 156, 3, "ink")
    s.line([(xp, 250), (xp, 300)], "pwr", 2.4)
    s.text(xp - 70, 205, "Np (P/2 ∥ P/2)", 10.5, fill="muted")
    sw = (xp, 300)
    s.dot(*sw)
    s.text(xp - 40, 296, "SW", 11, weight="bold", fill="warn")
    # FET
    mosfet(s, xp - 10, 340, "N", col="pwr")    # D (xp,310) S (xp,370) G (xp-40,340)
    s.line([(xp, 300), (xp, 310)], "pwr", 2.4)
    s.text(xp + 18, 345, "Q1 BSC070N10NS5", 10.5, fill="muted")
    res(s, xp, 370, xp, ybot)
    s.text(xp + 12, 398, "RS 7 mΩ", 10.5, fill="muted")
    s.line([(30, ybot), (xp + 20, ybot)], "gnd", 2.4)
    gnd(s, 60, ybot)
    s.text(36, ybot + 30, "PGND", 11, weight="bold", fill="gnd")
    # gate
    s.line([(xp - 40, 340), (xp - 70, 340)], "dig", 1.6)
    res(s, xp - 70, 340, xp - 150, 340, col="dig")
    s.text(xp - 110, 330, "4.7 Ω", 10, "middle", fill="dig")
    s.text(xp - 190, 344, "GATE", 11, "middle", weight="bold", fill="dig")
    # CS
    s.dot(xp, 380)
    s.line([(xp, 380), (xp - 60, 380)], "dig", 1.6)
    res(s, xp - 60, 380, xp - 140, 380, col="dig")
    s.text(xp - 100, 400, "RSL 499 Ω", 10, "middle", fill="dig")
    s.line([(xp - 140, 380), (xp - 175, 380)], "dig", 1.6)
    s.text(xp - 205, 384, "CS", 11, "middle", weight="bold", fill="dig")
    cap(s, xp - 160, 380, xp - 160, ybot, col="dig")
    s.text(xp - 195, 405, "470 pF", 10, "middle", fill="dig")
    # RCD clamp
    xc = 470
    s.line([(xp, 300), (xc - 40, 300)], "pwr", 2)
    diode_h(s, xc - 40, 300, xc + 30, "pwr", "D2 ES2D")
    s.line([(xc + 30, 300), (xc + 60, 300)], "pwr", 2)
    s.dot(xc + 60, 300)
    s.line([(xc + 60, 300), (xc + 60, ytop + 40)], "pwr")
    s.line([(xc + 20, ytop + 40), (xc + 100, ytop + 40)], "pwr")
    cap(s, xc + 20, ytop + 40, xc + 20, ytop, "pwr")
    res(s, xc + 100, ytop + 40, xc + 100, ytop, "pwr", L=24)
    s.line([(xp, ytop), (xc + 100, ytop)], "pwr", 2.4)
    s.text(xc + 110, ytop + 25, "Rc 2 × 2512", 10, fill="muted")
    s.text(xc + 12, ytop + 58, "Cc 100 nF", 10, "end", fill="muted")
    tag(s, xc + 60, 340, "Vclamp ≈ Vin + 48 V", col="pwr")
    # DNP drain snubber
    s.line([(xp, 300), (xp + 40, 300), (xp + 40, 320)], "faint", 1.4, dash="4 3")
    s.text(xp + 48, 318, "DNP RC", 9.5, fill="faint")
    # hot loop
    s.path(f"M{150+12},{ytop+12} L{xp-12},{ytop+12} L{xp-12},{ybot-10} L{162},{ybot-10} Z", stroke="warn", sw=1.4,
           dash="5 4")
    tag(s, 250, 270, "hot loop 1 (minimise)", col="warn", fs=10)
    # barrier
    bx = 600
    s.line([(bx, 70), (bx, 470)], "warn", 2, dash="8 5")
    s.text(bx, 488, "isolation", 11, "middle", weight="bold", fill="warn")
    # secondary winding
    xs = 680
    coil_v(s, xs, 150, 250, "pwr", 4, side=-1)
    s.dot(xs + 10, 244, 3, "ink")
    s.line([(xs, 150), (xs, ytop), (760, ytop)], "pwr", 2.4)
    s.text(xs + 14, 205, "Ns = 2·Np (TIW)", 10.5, fill="muted")
    s.line([(xs, 250), (xs, ybot)], "gnd", 2.4)
    s.text(xs - 70, 104, "dot = SGND end (pin 8)", 9.5, fill="muted")
    diode_h(s, 760, ytop, 850, "pwr", "D3 V10P20")
    s.line([(850, ytop), (1130, ytop)], "pwr", 2.4)
    # snubber across diode
    s.line([(760, ytop), (760, 170)], "pwr")
    res(s, 760, 170, 820, 170, "pwr", L=22)
    cap(s, 820, 170, 850, 170, "pwr")
    s.line([(850, 170), (850, ytop)], "pwr")
    s.text(805, 195, "RC snubber 220 pF + 2×100 Ω", 9.5, "middle", fill="muted")
    for x, lab in ((890, "4×2.2 µF"), (950, "2×22 µF hybrid")):
        s.dot(x, ytop)
        cap(s, x, ytop, x, ybot)
        s.text(x, ybot + 18, lab, 9.5, "middle", fill="muted")
    ind(s, 990, ytop, 1050, "pwr")
    s.text(1020, ytop - 12, "L 2.2 µH", 10, "middle", fill="muted")
    for x, lab in ((1080, "220 µF"), (1110, "2×2.2µ")):
        s.dot(x, ytop)
        cap(s, x, ytop, x, ybot)
    s.text(1095, ybot + 18, "220 µF + 2×2.2 µF", 9.5, "middle", fill="muted")
    s.text(1140, ytop + 4, "48 V", 12, weight="bold", fill="pwr")
    s.line([(xs, ybot), (1130, ybot)], "gnd", 2.4)
    gnd(s, 1000, ybot)
    s.text(1030, ybot + 30, "SGND", 11, weight="bold", fill="gnd")
    s.path(f"M{xs+10},{ytop+12} L{960},{ytop+12} L{960},{ybot-10} L{xs+10},{ybot-10} Z", stroke="warn", sw=1.4,
           dash="5 4")
    tag(s, 800, 360, "hot loop 2 (minimise)", col="warn", fs=10)
    s.text(20, 520, "Parasitics shown in CALCULATIONS.md §4: Llk + PCB loop ≈ 90 nH rings with Coss (≈26 MHz); "
           "secondary leakage rings with Cj (≈19 MHz) → RC snubber.", 11, fill="muted")
    s.save(os.path.join(OUT, "power_stage.svg"))


# ------------------------------------------------------------------------------------------------
def feedback():
    s = Svg(1180, 470, "Feedback and protection key circuits")
    s.text(20, 30, "Feedback (TL431 + opto, type-2, no fast lane) and protections — schematic level", 16, weight="bold")
    # secondary: rail
    x0, y0 = 640, 80
    s.text(x0, y0 - 6, "VOUT 48 V", 11.5, weight="bold", fill="pwr")
    s.line([(x0, y0), (1140, y0)], "pwr", 2)
    res(s, 700, y0, 700, 150)
    s.text(710, 120, "Rrail 2×3.3 k", 10, fill="muted")
    s.dot(700, 150)
    s.line([(700, 150), (760, 150)])
    zener_v(s, 650, 150, 210)
    s.line([(650, 150), (700, 150)])
    gnd(s, 650, 210)
    s.text(600, 186, "12 V", 10, fill="muted")
    s.text(712, 165, "RAIL12", 10, weight="bold", fill="ana")
    res(s, 760, 150, 840, 150)
    s.text(800, 140, "RLED 2.2 k", 10, "middle", fill="muted")
    s.line([(840, 150), (860, 150), (860, 170)])
    s.text(866, 186, "opto U4 LED", 10, fill="dig")
    diode_v(s, 860, 170, 220, "dig")
    s.line([(860, 220), (860, 240)])
    s.dot(860, 240)
    s.text(870, 244, "K", 10, fill="muted")
    # TL431 symbol simplified
    s.rect(840, 260, 40, 40, stroke="ana", fill="ana_bg", rx=3)
    s.text(860, 285, "431", 10, "middle", weight="bold", fill="ana")
    s.line([(860, 240), (860, 260)])
    s.line([(860, 300), (860, 330)])
    gnd(s, 860, 330)
    # divider
    res(s, 1000, y0, 1000, 220)
    s.text(1010, 150, "Rfbt 100 k (from VO1)", 10, fill="muted")
    s.dot(1000, 220)
    res(s, 1000, 220, 1000, 320)
    s.text(1010, 275, "Rfbb 5.49 k", 10, fill="muted")
    gnd(s, 1000, 320)
    s.line([(1000, 220), (920, 220), (920, 280), (880, 280)], "ana")
    s.text(925, 213, "REF", 10, fill="ana")
    # comp network K-REF
    s.line([(860, 240), (940, 240)])
    res(s, 940, 240, 960, 240, L=14)
    s.text(890, 318, "Zf: 15 k + 68 nF ∥ 3.3 nF (K–REF)", 9.5, fill="muted")
    s.line([(960, 240), (970, 240)])
    cap(s, 970, 240, 990, 240)
    s.line([(990, 240), (995, 240), (995, 220)])
    # OVP
    s.text(660, 380, "OVP: VOUT → divider → CJ431 #2 (+PNP hysteresis) → opto U5 LED; trip 56.3 V, release ≈ 52 V", 11,
           fill="ana")
    # primary
    s.text(40, 80, "VCC 6.85 V", 11.5, weight="bold", fill="dig")
    s.line([(40, 88), (200, 88)], "dig", 1.8)
    res(s, 160, 88, 160, 170, "dig")
    s.text(170, 130, "Rpu 4.7 k", 10, fill="muted")
    s.dot(160, 170)
    s.line([(60, 170), (330, 170)], "dig", 1.8)
    s.text(60, 162, "COMP", 11, weight="bold", fill="dig")
    s.line([(330, 170), (330, 200)], "dig")
    s.text(352, 214, "opto U4 transistor", 10, fill="dig")
    s.line([(330, 240), (330, 330)], "dig")
    gnd(s, 330, 330)
    s.rect(316, 200, 28, 40, stroke="dig", fill="dig_bg", rx=3)
    cap(s, 240, 170, 240, 330, "dig")
    gnd(s, 240, 330)
    s.text(212, 260, "470 pF", 10, "end", fill="muted")
    s.text(60, 360, "Soft start: PNP (E→COMP, B→SS, C→PGND) clamps COMP ≤ VSS + 0.7 V; CSS 220 nF ≈ 30 ms", 10.5,
           fill="muted")
    s.text(60, 385, "UVLO/EN: 174 k / 15.4 k → on 18.5 V, off 17.0 V; pulled low by: input OVP (zener 30 V + NPN),",
           10.5, fill="muted")
    s.text(60, 403, "opto U5 (output OVP). Hiccup OCP: 64 cycles in limit → 130 ms off.", 10.5, fill="muted")
    # barrier
    s.line([(560, 60), (560, 440)], "warn", 2, dash="8 5")
    s.line([(344, 220), (860, 195)], "dig", 1.2, dash="3 3")
    s.text(560, 455, "isolation barrier", 10.5, "middle", weight="bold", fill="warn")
    s.save(os.path.join(OUT, "feedback.svg"))


# ------------------------------------------------------------------------------------------------
def winding():
    s = Svg(1180, 700, "T1 winding diagram")
    s.text(20, 30, "T1 winding diagram: TDK RM10 N87 AL250 (B65813J0250A087), former B65814C1512T001, 2 × clamp B65814B2203X000",
           14.5, weight="bold")
    s.text(20, 50, "Np = 6 (two halves in parallel), Ns = 12, Lp = 9.0 µH ±3 %. Interleaved P/2 – S – P/2. "
           "All windings wound in the SAME direction, each starting at its dot pin.", 11.5, fill="muted")
    # ---- A: cross-section to scale -----------------------------------------------------------
    k = 32.0                       # px per mm
    x0, y0 = 90, 110               # top-left of the window (core centre-leg side = left)
    bw, hw = 10.3, 4.0
    s.text(x0 - 60, 72, "A  window cross-section (to scale, 32 px/mm)", 12, weight="bold")
    s.rect(x0 - 20, y0 - 18, 20, bw * k + 36, stroke="ink", fill="#d1d5db", rx=0)      # former tube wall + centre leg
    s.text(x0 - 30, y0 + bw * k / 2, "former tube / centre leg", 10, "middle", fill="muted", rotate=-90)
    s.rect(x0, y0 - 18, hw * k + 20, 18, stroke="ink", fill="#e5e7eb", rx=0)              # top flange
    s.rect(x0, y0 + bw * k, hw * k + 20, 18, stroke="ink", fill="#e5e7eb", rx=0)          # base flange
    s.rect(x0 + hw * k + 20, y0 - 18, 16, bw * k + 36, stroke="ink", fill="#9ca3af", rx=0)  # core outer wall
    s.text(x0 + hw * k + 46, y0 + bw * k / 2, "core outer wall", 10, "middle", fill="muted", rotate=-90)
    s.text(x0 + 70, y0 + bw * k + 40, "base flange → pins → PCB", 10, "middle", fill="muted")
    x = x0
    litz, tiw, tape = 1.15, 0.72, 0.06

    def layer(xc, n, d, col, fill, start_bottom=True):
        pitch = d
        y_start = y0 + bw * k - (bw - n * pitch) / 2 * k
        for i in range(n):
            yy = y_start - (i + 0.5) * pitch * k
            s.circle(xc + d * k / 2, yy, d * k / 2 - 0.8, stroke=col, fill=fill, sw=1.2)
        return xc + d * k

    def tapes(xc, n=1):
        s.rect(xc, y0, n * tape * k + 1, bw * k, stroke="#a16207", fill="#fde68a", rx=0, sw=0.6)
        return xc + n * tape * k + 1
    x = layer(x, 6, litz, C["pwr"], "#fed7aa")
    s.text(x0 + litz * k / 2, y0 - 24, "P/2 a", 10.5, "middle", weight="bold", fill="pwr")
    x = tapes(x, 1)
    xs = x
    x = layer(x, 12, tiw, C["ana"], "#bbf7d0")
    s.text(xs + tiw * k / 2, y0 - 24, "S", 10.5, "middle", weight="bold", fill="ana")
    x = tapes(x, 1)
    xb = x
    x = layer(x, 6, litz, C["pwr"], "#fed7aa")
    s.text(xb + litz * k / 2, y0 - 24, "P/2 b", 10.5, "middle", weight="bold", fill="pwr")
    x = tapes(x, 2)
    s.text(x + 4, y0 - 24, "2× tape", 10, fill="#a16207")
    s.line([(x0, y0 + bw * k + 60), (x, y0 + bw * k + 60)], "muted", 1)
    s.text((x0 + x) / 2, y0 + bw * k + 76, f"build {(x - x0) / k:.2f} mm of 4.0 mm", 10.5, "middle", weight="bold", fill="muted")
    dim(s, x0 + hw * k + 70, y0, x0 + hw * k + 70, y0 + bw * k, "breadth 10.3 mm", fs=10)
    # ---- B: pin map (top view, mounting direction) ------------------------------------------
    cx, cy, q = 640, 330, 9.0       # mm -> px
    s.text(cx - 200, 72, "B  pin map, top view (view in mounting direction, as the PCB footprint)", 12, weight="bold")
    s.rect(cx - 16.5 * q, cy - 14.25 * q, 33 * q, 28.5 * q, stroke="faint", fill="#f9fafb", rx=4, dash="4 3")
    # core outline (RM10 approx)
    pts = [(-10.3, -6), (-5.5, -12.5), (5.5, -12.5), (10.3, -6), (10.3, 6), (5.5, 12.5), (-5.5, 12.5), (-10.3, 6)]
    s.path("M" + " L".join(f"{cx + px * q:.1f},{cy + py * q:.1f}" for px, py in pts) + " Z", stroke="#6b7280",
           fill="#e5e7eb", sw=1.2)
    s.circle(cx, cy, 5.5 * q, stroke="#6b7280", fill="#d1d5db", sw=1)
    s.text(cx, cy + 4, "RM10 core", 10, "middle", fill="muted")
    pins = {1: (13.97, 10.16), 2: (13.97, 6.35), 3: (13.97, 2.54), 4: (13.97, -2.54), 5: (13.97, -6.35),
            6: (13.97, -10.16), 7: (-13.97, -10.16), 8: (-13.97, -6.35), 9: (-13.97, -2.54), 10: (-13.97, 2.54),
            11: (-13.97, 6.35), 12: (-13.97, 10.16)}
    func = {6: ("VIN", "P/2a start •", "pwr"), 5: ("VIN", "P/2b start •", "pwr"), 2: ("SW", "P/2b end", "warn"),
            1: ("SW", "P/2a end", "warn"), 7: ("SEC", "S end → D3 anode", "ana"), 8: ("SGND", "S start •", "ana")}
    for n, (px, py) in pins.items():
        X, Y = cx + px * q, cy + py * q
        f = func.get(n)
        col = C[f[2]] if f else C["faint"]
        s.circle(X, Y, 8, stroke=col, fill="#ffffff" if not f else col, sw=1.6)
        s.text(X, Y + 4, str(n), 9.5, "middle", weight="bold", fill="#ffffff" if f else C["faint"])
        if f:
            if px > 0:
                s.text(X + 14, Y + 4, f"{f[0]}  ({f[1]})", 10, fill=f[2])
            else:
                s.text(X - 14, Y + 4, f"({f[1]})  {f[0]}", 10, "end", fill=f[2])
        else:
            s.text(X + (14 if px > 0 else -14), Y + 4, "NC", 9.5, "start" if px > 0 else "end", fill="faint")
    for py in (-13.97, 13.97):
        s.rect(cx - 5, cy + py * q - 3, 10, 6, stroke="ink", fill="#9ca3af", rx=1)
    s.text(cx, cy - 13.97 * q - 10, "clamp tab: no-net pad (core floating)", 9.5, "middle", fill="muted")
    s.rect(cx - 12.67 * q, cy - 16 * q, 3.0 * q, 32 * q, stroke="warn", fill="#fee2e2", rx=0, sw=1, dash="4 3", opacity=0.5)
    s.text(cx - 11.2 * q, cy + 16 * q + 16, "PCB isolation gap 3 mm (all layers)", 10, "middle", weight="bold", fill="warn")
    s.text(cx - 16 * q, cy - 16.3 * q, "secondary row", 10.5, weight="bold", fill="ana")
    s.text(cx + 16 * q, cy - 16.3 * q, "primary row", 10.5, "end", weight="bold", fill="pwr")
    # ---- C: steps ----------------------------------------------------------------------------
    s.text(20, 560, "C  winding steps (jig: mech/winding_jig.scad; count turns at the flange mark)", 12, weight="bold")
    steps = [
        "1. P/2a: Litz 60×0.1 mm, start at pin 6, 6 turns tight & side by side, finish at pin 1. One wrap polyester tape 25 µm×(2.5 mm wider than breadth).",
        "2. S: TIW 0.5 mm (TEX-E, OD ≈ 0.72 mm), start at pin 8, 12 turns single layer (8.6 of 10.3 mm), finish at pin 7. TIW needs no margin tape. One wrap of tape.",
        "3. P/2b: Litz 60×0.1 mm, start at pin 5, 6 turns, finish at pin 2. Two wraps of tape. Litz leads that cross the S layer: slide 0.3 mm PTFE sleeve over them.",
        "4. Tin leads (solder pot 380 °C for Litz), wrap 2 turns on the pin, solder. Insert core halves, fit both clamps (tabs on no-net pads). One wrap Kapton on the core sides facing pins 7–12.",
        "5. Check: Lp (pins 5+6 to 1+2, halves ∥) = 9.0 µH ±5 % @100 kHz; Llk (S shorted) ≤ 120 nH; Ns/Np 2.00; hipot 1.5 kVAC 1 min pins 1–6 vs 7–12.",
    ]
    for i, t in enumerate(steps):
        s.text(30, 585 + i * 21, t, 10.5, fill="ink")
    s.save(os.path.join(OUT, "winding.svg"))


# ------------------------------------------------------------------------------------------------
def placement():
    W, H, k = 80.0, 46.0, 11.0
    ox, oy = 40, 70
    s = Svg(int(W * k + 2 * ox + 260), int(H * k + oy + 90), "Placement estimate")
    s.text(20, 30, f"Placement estimate (to scale, top view, {W:.0f} × {H:.0f} mm, all SMD on top; T1/J1/J2 hand-fit THT)",
           15, weight="bold")
    s.text(20, 50, "Seated height: T1 ≈ 19 mm, C29 10×16.5 mm alu 16.5 mm, everything else < 11 mm → ≤ 22 mm total with PCB",
           11, fill="muted")
    X = lambda x: ox + x * k
    Y = lambda y: oy + y * k
    s.rect(X(0), Y(0), W * k, H * k, stroke="ink", fill="#ecfdf5", sw=2, rx=8)
    # isolation gap
    s.rect(X(27.3), Y(0), 3.0 * k, H * k, stroke="warn", fill="#fee2e2", sw=1, rx=0, dash="5 3")
    s.text(X(28.8), Y(H) + 18, "isolation gap 3 mm (all layers, keep-out)", 10.5, "middle", weight="bold", fill="warn")

    def part(x, y, w, h, lab, kind="pwr", hand=False, fs=9.5):
        s.rect(X(x), Y(y), w * k, h * k, stroke="hand" if hand else kind, fill="url(#hatch)" if hand else kind + "_bg",
               sw=1.4 if hand else 1.1, rx=2, dash="5 3" if hand else None)
        s.text(X(x + w / 2), Y(y + h / 2) + 3.5, lab, fs, "middle", fill="ink")

    def zone(x, y, w, h, lab, col):
        s.rect(X(x), Y(y), w * k, h * k, stroke=col, fill="none", sw=1.2, rx=4, dash="6 4")
        s.text(X(x) + 4, Y(y) + 12, lab, 10, weight="bold", fill=col)
    # T1
    part(23.5, 6.75, 33, 28.5, "", "ext", hand=True)
    s.text(X(40), Y(21) - 6, "T1 RM10 (hand-wound)", 11, "middle", weight="bold", fill="hand")
    s.text(X(40), Y(21) + 10, "33 × 28.5 mm, 19 mm high", 10, "middle", fill="muted")
    for i, yy in enumerate((10.84, 14.65, 18.46, 23.54, 27.35, 31.16)):
        s.circle(X(26.03), Y(yy), 0.9 * k, stroke="ana", fill="#ffffff", sw=1.2)
        s.circle(X(53.97), Y(yy), 0.9 * k, stroke="pwr", fill="#ffffff", sw=1.2)
    # primary
    zone(57, 0.5, 22.5, 45, "PRIMARY POWER", "pwr")
    part(58, 2, 20.5, 5.5, "clamp: D2, Cc 220 nF, 4 × Rc 2512", "pwr")
    part(58.5, 9, 3.5, 22, "6×10µ", "pwr", fs=8)
    part(63, 9, 6.6, 6.6, "L1 1µH", "pwr", fs=8.5)
    part(63, 16.5, 10.5, 10.5, "C1 220µ/50V", "pwr", fs=8.5)
    part(72, 28, 8, 10, "J1 XT30", "ext", hand=True, fs=8.5)
    part(70.5, 9, 5, 6, "Q2 rev", "pwr", fs=8)
    part(63, 28, 7.5, 4, "F1 8A", "pwr", fs=8)
    part(76, 9, 3.5, 6, "D1", "pwr", fs=8)
    part(56.5, 33, 6.2, 5.2, "Q1 FET", "pwr", fs=8.5)
    part(63.5, 33, 6.5, 3.4, "RS 7m", "pwr", fs=8)
    zone(31, 36, 40.5, 9.5, "CONTROL (PGND)", "dig")
    part(46, 38.5, 4, 4, "U1", "dig", fs=8.5)
    part(33, 38, 11, 6, "OVP/UVLO, SS", "dig", fs=8.5)
    part(51, 38, 11, 6, "RT, CS, COMP", "dig", fs=8.5)
    # crossing parts
    part(25.3, 37, 7, 6.5, "U4 opto", "dig", fs=8.5)
    part(25.3, 0.7, 7, 5.6, "U5 opto", "dig", fs=8.5)
    part(18, 1.0, 5, 2.4, "", "ext", fs=7)
    s.text(X(20.5), Y(4.6) + 3, "Y caps 1808 ×2", 8.5, "middle", fill="ext")
    part(26.5, 3.5 + 39.6, 4.5, 2.2, "", "ext", fs=7)
    # secondary
    zone(0.5, 0.5, 26.3, 45, "SECONDARY (SGND)", "ana")
    part(16, 7, 6.6, 5, "D3 V10P20", "pwr", fs=8.5)
    part(16, 13, 7, 3, "snubber", "pwr", fs=8)
    part(18.5, 17, 4, 10, "4×2.2µ", "pwr", fs=8)
    part(9, 7, 6.5, 6.5, "C25 22µ", "pwr", fs=8)
    part(9, 14, 6.5, 6.5, "C26 22µ", "pwr", fs=8)
    part(10, 21.5, 6.6, 6.6, "L2 2.2µ", "pwr", fs=8.5)
    part(1, 21, 8.5, 10.5, "C29 220µ", "pwr", fs=8)
    part(1, 32, 8, 9.5, "J2 VH", "ext", hand=True, fs=8.5)
    part(10, 29, 6, 3, "TVS", "pwr", fs=8)
    part(10, 33, 14.5, 11, "TL431 ×2, rail, divider, LED", "ana", fs=8.5)
    # legend
    lx = X(W) + 30
    s.text(lx, Y(0) + 10, "Zones (mm², from part outlines × 1.5)", 11.5, weight="bold")
    rows = [("primary power", "≈ 1000"), ("control strip", "≈ 380"), ("T1 (33 × 28.5)", "940"),
            ("secondary", "≈ 1050"), ("isolation gap", "138"), ("total", "3680 = 80 × 46")]
    for i, (a, b) in enumerate(rows):
        s.text(lx, Y(0) + 36 + i * 20, a, 10.5, fill="muted")
        s.text(lx + 210, Y(0) + 36 + i * 20, b, 10.5, "end", weight="bold")
    s.text(lx, Y(0) + 175, "Hot loop 1: C(in) column → T1 pins 5/6", 10, fill="warn")
    s.text(lx, Y(0) + 190, "  → pins 1/2 → Q1 → RS → PGND (In1)", 10, fill="warn")
    s.text(lx, Y(0) + 210, "Hot loop 2: T1 pin 7 → D3 → C(o1)", 10, fill="warn")
    s.text(lx, Y(0) + 225, "  → SGND (In1, secondary part) → pin 8", 10, fill="warn")
    s.text(lx, Y(0) + 250, "In1 = solid GND plane split at the", 10, fill="muted")
    s.text(lx, Y(0) + 265, "isolation gap (PGND | SGND)", 10, fill="muted")
    s.legend_item(lx, Y(0) + 300, ("box", "hand_bg", "hand", "5 3"), "hand-fit THT")
    s.save(os.path.join(OUT, "placement.svg"))


if __name__ == "__main__":
    block()
    power_stage()
    feedback()
    winding()
    placement()
    print("ok")
