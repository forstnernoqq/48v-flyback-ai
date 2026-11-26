"""placement.py: stage-1 placement of the 48V_Supply board (pure python, shared by place.py and plan_view.py).

Board coordinates in mm, origin = top-left corner of the board outline; place.py adds OFFSET.
Rotation = KiCad orientation in degrees (counter-clockwise on screen). Local (x, y) -> board:
    (x cos t + y sin t, -x sin t + y cos t)   (screen y points down)
"""
import math

W, H = 88.0, 52.0          # board outline (rounded corners R = 2)
CORNER_R = 2.0
OFFSET = (100.0, 100.0)    # board top-left in KiCad page coordinates

# T1 (RM10 former): primary pins 1-6 at local x = +13.97, secondary 7-12 at -13.97
T1X, T1Y = 45.85, 20.4
GAP_X0, GAP_X1 = T1X - 12.67, T1X - 9.67   # 3 mm isolation strip (copper free, all layers)
GAPC = (GAP_X0 + GAP_X1) / 2


def g(v, step=0.05):
    return round(round(v / step) * step, 3)


P = {}   # ref -> (x, y, rot)


def put(ref, x, y, rot=0):
    P[ref] = (g(x), g(y), rot)


def build():
    P.clear()
    t1_top, t1_bot = T1Y - 15.365, T1Y + 15.365
    t1_l, t1_r = T1X - 17.845, T1X + 17.845
    # ================================================================ T1 + parts across the gap
    put('T1', T1X, T1Y, 0)
    # Y caps: pad 1 = primary (VIN / PGND) right of the gap, pad 2 = SGND left (rot 180 -> pad 2 at x - 10)
    put('C18', GAPC + 5.0, 2.6, 180)                       # VIN - SGND, top, near T1 pins 5/6 + VIN caps
    put('C19', GAPC + 5.0, H - 2.4, 180)                   # PGND - SGND, bottom, toward Q1 / R7 return
    # optos: pins 1/2 (LED, secondary) left of the gap, 3/4 (transistor, primary) right
    put('U5', GAPC, t1_bot + 2.885, 0)                     # output OVP -> UVLO
    put('U4', GAPC, t1_bot + 2.885 + 5.72, 0)              # feedback -> COMP

    # ================================================================ (a) primary hot loop: caps column, Q1, R7
    cx = t1_r + 2.405                                      # VIN pads (pad 1) face T1 pins 5/6
    for i, r in enumerate(['C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C37']):
        put(r, cx, 6.75 + i * 3.35, 0)
    qx, qy = t1_r + 2.905, 6.75 + 6 * 3.35 + 1.645 + 3.775
    put('Q1', qx, qy, 90)                                  # drain slug up/left to SW pins 1/2, S S S G below
    put('R7', qx + 1.0, qy + 3.725 + 2.0, 0)               # pad 1 CSP under the sources, pad 2 PGND right
    ry = qy + 3.725 + 2.0
    # clamp: D2 anode on the SW copper right of Q1, C10 / D11 next to the cathode; R2-R5 along the top edge
    put('D2', qx + 2.865 + 3.595, qy - 0.675, 180)
    put('C10', qx + 2.865 + 7.19 + 1.7, qy - 0.675, 90)
    put('D11', qx + 7.3, qy + 5.475, 270)                  # below D2/C10, K (CLAMP) top
    for i, (r, rot) in enumerate((('R2', 180), ('R3', 0), ('R4', 180), ('R5', 0))):
        put(r, 41.55 + 3.875 + i * 7.8, 2.3, rot)
    put('C9', cx + 4.3, 8.4, 180)                            # 100 nF HF bypass at T1 pins 5/6
    # drain RC snubber (DNP) under T1's SW corner
    put('R6', t1_r - 3.9, t1_bot + 2.1, 180)               # pad 1 (SW) right
    put('C11', t1_r - 3.9 - 3.875 - 2.4, t1_bot + 2.1, 180)
    # (b) gate cell: R8 / D6 between Q1 gate and U1, R9 (Kelvin from R7 pad 1) + C12 at U1 CS
    gy = ry + 1.975 + 1.6
    put('R9', qx - 0.4, gy, 270)
    put('R8', qx + 1.905, gy, 90)
    put('D6', qx + 4.0, gy, 90)                             # stage 2: 0.1 up, VCC track passes under D6.1
    put('C12', qx - 2.0, gy, 90)
    ux, uy = qx + 1.65, gy + 3.3
    put('U1', ux, uy, 270)
    # stage 2: BIAS (outer pin 1) leaves straight east into C13; VCC (pin 2) goes up and over C13 to C14 (+ via to
    # B.Cu for R16 / R12 on the left); R10 lies horizontal, BIAS end fed through the C13 / C14 inter-pad channel.
    put('C13', ux + 2.65, uy, 270)                          # BIAS (pin 1)
    put('C14', ux + 4.3, uy, 270)                           # VCC (pin 2)
    put('R10', ux + 6.65, uy, 180)                          # BIAS pad left, VIN pad right (-> TP1 via)
    by = uy + 3.175
    # stage 2: row spread so DITH / SS / RT / UVLO fan out (SS via between R11 and C15, UVLO above R13)
    put('R12', ux - 3.95, by, 90)                           # DITH - VCC (DNP)
    put('R11', ux - 2.45, by, 270)                          # DITH - PGND
    put('C15', ux - 0.65, by, 270)                          # SS
    put('R13', ux + 1.2, by, 270)                           # RT
    put('C16', ux + 3.3, by, 270)                           # UVLO filter
    put('R15', ux + 4.95, by, 270)                          # UVLO bottom
    put('R14', ux + 6.6, by, 90)                            # VIN -> UVLO
    put('Q3', ux - 6.65, uy, 180)                      # SS clamp on COMP (stage 2: rot 180, COMP pin in line with U1.6)
    put('R16', ux - 3.3, uy, 90)                      # VCC -> COMP
    put('C17', ux - 5.7, gy, 90)                       # COMP filter (stage 2: above Q3 COMP pin)
    put('TP3', 43.3, 49.2, 0)
    put('TP4', 43.3, 46.0, 0)

    # ================================================================ (d) input: J1 right edge, F1, Q2, D1/C2, L1
    jy = 17.05
    put('J1', W - 13.45, jy, 270)                            # pad 2 = VIN_RAW at jy - 5, pad 1 = PGND at jy
    put('F1', cx + 4.3, jy - 2.25, 270)                 # pad 1 (VIN_RAW) top, aligned with J1 pad 2
    put('Q2', cx + 2.345 + 0.06 + 3.745, jy + 7.55, 180)                     # drain (5-8) left under F1, sources right
    put('D1', W - 9.65, jy + 8.45, 90)                       # SMBJ30A, K = VIN_P bottom, A (PGND) top toward J1 PGND
    put('C2', W - 5.6, jy + 8.45, 90)
    put('D4', W - 2.9, jy + 7.95, 90)
    put('R1', W - 1.1, jy + 7.95, 90)
    put('L1', W - 4.8, qy + 5.43, 0)                       # VIN_P left (under D1/C2), VIN right
    put('C1', 53.3, H - 6.0, 0)
    put('TP1', W - 10.2, 44.3, 0)
    put('TP2', 77.0, 50.3, 0)                               # review P1-1: out of the Ø13 H4 keep-out

    # ================================================================ mounting holes
    put('H1', 3.8, 3.8); put('H2', W - 3.8, 3.8); put('H3', 3.8, H - 3.8); put('H4', W - 3.8, H - 3.8)

    # ================================================================ (c) secondary hot loop: D3, C21-C24, snubber
    put('D3', t1_l - 3.705, 10.95, 270)                     # anodes right toward pin 7, tab (VO1) left
    put('R19', t1_l - 4.05, 2.3, 180)
    put('R20', t1_l - 4.05, 6.25, 180)
    put('C20', t1_l - 9.4, 4.3, 270)
    scx = t1_l - 2.355
    for i, r in enumerate(['C21', 'C22', 'C23', 'C24']):
        put(r, scx, 15.35 + i * 3.35, 0)                    # VO1 pad left, SGND pad right (toward pin 12)
    # (e) output: C25/C26, L2, C29, J2, D7, C27/C28/C30
    put('C25', t1_l - 10.05, 19.9, 180)
    put('C26', t1_l - 10.05, 28.8, 180)
    put('L2', t1_l - 12.0, 11.85, 180)                       # VO1 right, VOUT left
    # review P1-1 (Ø13 hole keep-outs): the left column moved down 1.2-1.8 mm, TP5 / TP6 re-placed above H3
    put('C29', 5.9, 16.65, 270)                             # VOUT top, SGND bottom (VOUT pad 6.5 mm from H1)
    put('J2', 5.9, 25.75, 270)                             # pin 1 VOUT, pin 2 SGND below
    put('D7', 2.75, 36.0, 270)
    put('C27', 6.9, 34.5, 270)
    put('C28', 10.3, 34.5, 270)
    put('C30', 6.9, 38.3, 270)
    put('R21', 9.5, 38.5, 90)
    put('D8', 9.5, 42.0, 90)
    put('TP5', 2.75, 40.9, 0)
    put('TP6', 6.0, 41.05, 0)
    # (f) output OVP cell (near U5 LED pins) and feedback cell (near U4 LED pins): 0603 columns at 1.7 mm pitch
    xs = [26.75 - i * 1.7 for i in range(9)]
    for x, r in zip(xs, ['R32', 'R33', 'R34', 'R35', 'R30', 'R31', 'C35']):
        put(r, x, 35.0, 90)
    put('U7', 25.4, 39.3, 270)
    put('Q5', 21.65, 39.3, 270)
    put('U6', 25.4, 44.35, 90)                             # stage 2: REF + K at the bottom (FB_REF down, FB_K right)
    put('D10', 21.65, 44.35, 270)
    for x, r in zip(xs, ['R24', 'R25', 'R28', 'C32', 'C33', 'R26', 'R27']):
        put(r, x, 49.4, 90)
    put('R29', 18.25, 41.8, 90)
    put('C34', 16.55, 41.8, 90)
    put('R22', 14.2, 46.0, 90)
    put('R23', 11.6, 46.0, 90)
    put('D9', 13.3, 42.3, 0)
    put('C31', 12.9, 39.6, 0)
    # (g) input OVP (D5, R17, R18, C36, Q4) next to U5's UVLO pin
    put('Q4', 43.3, 38.2, 0)
    put('D5', 44.5, 42.3, 0)
    put('R17', 46.9, 38.2, 90)
    put('R18', 48.6, 38.2, 90)
    put('C36', 50.3, 38.2, 90)
    return P


def rot_pt(x, y, rot):
    t = math.radians(rot)
    c, s = round(math.cos(t), 9), round(math.sin(t), 9)
    return x * c + y * s, -x * s + y * c


build()
