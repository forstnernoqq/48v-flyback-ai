"""route.py: stage-2 signal routing of the 48V_Supply board (hand routes as data, re-runnable).

Usage (from pcb/, KiCad closed):  kpy gen/route.py in.kicad_pcb out.kicad_pcb
Points are board mm (origin = board top-left, like gen/placement.py) or pad references: 'U1.6' = pad centre,
('U1.6', dx, dy) = pad centre + offset. Pad references keep the routes valid after small part moves; absolute points
assume the stage-2 placement in placement.py. All segments are 0/45/90 degrees (scripts/angles.py checks it).

Layers: F.Cu over In1 (PGND / SGND) for every sensitive run (COMP, CS, FB_REF, the U1 pins); B.Cu (over In2) only for
short hops where two nets have to cross: VCC (U1 pin 2 is boxed in by GATE and BIAS), SS (U1 pin 9), UVLO (one
12 mm section under C1, crossing COMP and SS), LEDA, RAIL12, OVP_REF, VO1 -> R26.

Widths: signals 0.2; VCC / BIAS / CS 0.25 (gate-drive supply, sense); VIN / PGND stubs 0.3-0.4. Power currents
run in the stage-1 pours (copper.py), not here.
"""
import sys
import pcbnew

F, B = pcbnew.F_Cu, pcbnew.B_Cu
MM = pcbnew.FromMM
O = 100.0
KEEP = []
V45, V60 = (0.45, 0.2), (0.6, 0.3)

# ------------------------------------------------------------------------------------------------- primary (P)
ROUTES = [
    # --- CS: C12 / R9 filter at U1, R9.2 -> pin 5 at 45 deg (Kelvin pickup R7 -> R9.1 is stage-1 copper)
    ('CS', 0.25, F, ['C12.1', ('C12.1', 1.6, 0)]),
    ('CS', 0.2, F, ['R9.2', ('R9.2', 0.2, 0), ('R9.2', 1.3, 1.1), 'U1.5']),     # jog starts 0.2 right: 0.29 to U1.6
    # --- COMP: U1.6 -> R16.2 -> Q3.2 in one line, C17 above Q3.2, then the long run to U4.4 over In1 PGND
    ('COMP', 0.2, F, ['U1.6', ('Q3.2', 0.013, 0)]),
    ('COMP', 0.2, F, ['C17.1', (62.55, 43.9)]),
    ('COMP', 0.2, F, [(62.55, 43.9), (61.8, 43.9), (61.25, 43.35), (40.0, 43.35)]),
    ('COMP', 0.2, F, [(41.5, 43.35), (41.5, 48.5), (42.2, 49.2), 'TP3.1']),
    # --- VCC: pin 2 up and over C13 to C14; via to B.Cu, under U1 to R16 / R12 (DNP) on the left
    ('VCC', 0.25, F, ['U1.2', ('U1.2', 0, -0.35), ('U1.2', 0.25, -0.6), ('C14.1', -0.25, -0.775), ('C14.1', 0, -0.525), 'C14.1']),
    ('VCC', 0.25, F, [(72.55, 42.45), ('C14.1', 0, -0.525)]),
    ('VCC', 0.25, B, [(72.55, 42.45), (66.5, 42.45), (63.95, 45.0)]),
    ('VCC', 0.25, F, [(63.95, 45.0), (64.625, 45.675), 'R16.1']),
    ('VCC', 0.25, B, [(63.95, 45.0), (63.95, 49.6), (64.3, 49.95)]),
    ('VCC', 0.25, F, ['R12.1', (64.3, 49.95)]),
    # --- BIAS: pin 1 straight into C13; C13 -> R10 through the C13 / C14 inter-pad channel
    ('BIAS', 0.25, F, ['U1.1', ('U1.1', 1.4, 0)]),
    ('BIAS', 0.2, F, [(71.1, 44.4), (71.55, 44.85), 'R10.2']),
    # --- PGND around U1: EP -> C13.2 -> C14.2 -> via; GND pins into the EP
    ('PGND', 0.3, F, [(69.3, 45.0), (70.05, 45.0), (70.45, 45.4)]),
    ('PGND', 0.3, F, ['C13.2', 'C14.2']),
    ('PGND', 0.3, F, ['C14.2', ('C14.2', 0.725, 0), ('C14.2', 1.05, 0.325)]),
    ('PGND', 0.25, F, ['U1.8', ('U1.8', 0, -0.6)]),
    ('PGND', 0.25, F, ['U1.4', ('U1.4', 0, 0.6)]),
    ('PGND', 0.3, F, ['C17.2', 'C12.2']),
    ('PGND', 0.4, F, ['Q3.3', ('Q3.3', -1.662, 0)]),          # into the C1 PGND pour
    ('PGND', 0.4, F, ['R11.2', ('R11.2', 0, 1.025)]),
    ('PGND', 0.4, F, ['C15.2', ('C15.2', 0, 1.075)]),
    ('PGND', 0.4, F, ['R13.2', ('R13.2', 0, 1.025)]),
    ('PGND', 0.4, F, ['C16.2', ('C16.2', 0, 1.075)]),
    ('PGND', 0.4, F, ['R15.2', ('R15.2', 0, 1.025)]),
    ('PGND', 0.3, F, [(48.6, 37.4), (51.7, 37.4)]),           # R18.2 - C36.2 - C11.2
    ('PGND', 0.3, F, [(49.45, 37.4), (49.45, 36.4)]),
    ('PGND', 0.3, F, ['Q4.2', ('Q4.2', 0, 0.9)]),
    ('PGND', 0.4, F, ['U5.3', ('U5.3', 0, 1.38)]),
    ('PGND', 0.4, F, ['U4.3', ('U4.3', 0, 1.78)]),
    ('PGND', 0.4, F, ['R1.2', ('R1.2', 0, -0.925)]),
    # --- DITH (strap to PGND through R11 0R; R12 = DNP option to VCC)
    ('DITH', 0.2, F, ['U1.7', ('U1.7', 0, 0.45), ('U1.7', -0.75, 1.2)]),
    ('DITH', 0.2, F, ['R12.2', 'R11.1']),
    # --- SS: pin 9 -> C15; C15 -> via between R11 / C15 -> B.Cu under the passive row -> Q3.1; Q3.1 -> TP4 on F.Cu
    ('SS', 0.2, F, ['U1.9', ('U1.9', 0, 1.1)]),
    ('SS', 0.2, F, [(67.3, 47.5), (66.7, 48.1), (66.7, 48.6)]),
    ('SS', 0.2, B, [(66.7, 48.6), (66.7, 50.2), (66.2, 50.7), (63.7, 50.7), (63.2, 50.2), (63.2, 46.9)]),
    ('SS', 0.2, F, [(63.2, 46.9), (63.2, 46.0)]),
    ('SS', 0.2, F, ['Q3.1', ('Q3.1', -0.737, 0), (59.9, 47.7), (45.0, 47.7), 'TP4.1']),
    # --- RT
    ('RT', 0.2, F, ['U1.10', ('U1.10', 0, 0.8), ('U1.10', 0.55, 1.35)]),
    # --- UVLO: U1.12 -> C16 / R15 / R14 row; long run: U5.4 / Q4.3 (F) -> B.Cu under C1 -> F.Cu along the bottom edge
    ('UVLO', 0.2, F, ['U1.12', ('U1.12', 0, 0.6), ('U1.12', 1.1, 0.6), ('U1.12', 1.65, 1.15)]),
    ('UVLO', 0.2, F, [(71.55, 47.25), (74.85, 47.25)]),
    ('UVLO', 0.2, F, [(72.375, 47.25), (72.375, 50.6), (53.5, 50.6)]),
    ('UVLO', 0.2, B, [(53.5, 50.6), (45.3, 42.4), (45.3, 40.9)]),
    ('UVLO', 0.2, F, [(40.2, 37.9), (41.05, 37.9), (41.05, 40.35), (41.6, 40.9), (45.3, 40.9)]),
    ('UVLO', 0.2, F, ['Q4.3', ('Q4.3', 0, 2.7)]),
    # --- input OVP cell
    ('Q4_B', 0.2, F, ['Q4.1', ('Q4.1', 4.537, 0)]),
    ('Q4_B', 0.2, F, [(47.1, 37.55), (48.4, 38.85)]),
    ('Q4_B', 0.2, F, [(48.6, 39.0), (50.3, 39.0)]),
    ('OVP_Z', 0.2, F, [(46.15, 41.9), (46.15, 39.775), (46.55, 39.375)]),
    ('SNB_P', 0.4, F, ['C11.1', 'R6.2']),
    # --- VIN taps (vias to the In2 VIN plane)
    ('VIN', 0.4, F, ['R10.1', ('R10.1', 0.875, 0), ('TP1.1', -0.65, 0), 'TP1.1']),
    ('VIN', 0.4, F, ['R14.1', ('R14.1', 0, 1.125)]),
    ('VIN', 0.4, F, ['D5.1', ('D5.1', -1.1, 0)]),
    # --- input: Q2 gate (pull-down R1, clamp D4) between the D1 / C2 pad rows; D4 cathode into the VIN_P pour
    ('Q2_G', 0.25, F, ['Q2.4', ('Q2.4', 1.575, 0), (76.3, 24.6), (76.9, 25.2), (86.2, 25.2), (86.55, 25.55)]),
    ('Q2_G', 0.25, F, [(85.1, 25.2), (85.1, 24.1)]),
    ('VIN_P', 0.4, F, ['D4.1', ('D4.1', 0, 0.55), ('D4.1', -0.8, 1.35), ('D4.1', -1.5, 1.35)]),

    # --------------------------------------------------------------------------------------------- secondary (S)
    # --- output OVP cell (U7 = CJ431, Q5 hysteresis, U5 LED)
    ('OVPA', 0.2, F, ['R32.2', ('R32.2', 1.75, 0), ('R32.2', 1.75, 1.675), ('R32.2', 2.4, 2.325)]),
    ('OVPA', 0.2, F, [(25.3, 36.1), (25.95, 36.75), (29.0, 36.75)]),
    ('OVP_K', 0.2, F, ['R34.2', 'R33.2']),
    ('OVP_K', 0.2, F, [('R34.2', 0.85, 0), (24.2, 37.3), (24.45, 37.55), (24.45, 37.8)]),
    ('OVP_K', 0.2, F, [(24.45, 39.0), (24.45, 41.0), (25.05, 41.6), (28.6, 41.6), (29.4, 40.8)]),
    ('Q5_B', 0.2, F, [(22.6, 37.7), (22.6, 37.0), (23.35, 36.25), (23.35, 36.0)]),
    ('Q5_C', 0.2, F, ['Q5.3', 'R35.1']),
    ('OVP_REF', 0.2, F, ['R30.2', 'R35.2']),
    ('OVP_REF', 0.2, F, [(19.6, 34.4), (18.55, 35.45)]),
    ('OVP_REF', 0.2, F, [(18.25, 35.8), (16.55, 35.8)]),
    ('OVP_REF', 0.2, F, [(26.35, 38.6), (27.3, 38.6)]),
    ('OVP_REF', 0.2, B, [(27.3, 38.6), (26.2, 37.5), (19.25, 37.5), (18.65, 36.9)]),   # 0.42 to the R30 VOUT via
    ('OVP_REF', 0.2, F, [(18.65, 36.9), (18.65, 36.1)]),
    # --- RAIL12 (12 V shunt rail): F.Cu where planar, B.Cu backbone R32.1 -> Q5 / D10 <- R24.1
    ('RAIL12', 0.25, F, ['R32.1', (27.7, 35.83)]),
    ('RAIL12', 0.25, B, [(27.7, 35.83), (28.05, 36.18), (28.05, 40.6), (27.25, 41.4), (20.0, 41.4)]),
    ('RAIL12', 0.25, F, [(20.0, 41.4), (20.7, 41.4)]),
    ('RAIL12', 0.25, F, ['Q5.2', 'D10.2']),
    ('RAIL12', 0.25, F, [(18.25, 42.8), (20.7, 42.8)]),
    ('RAIL12', 0.25, F, [(20.7, 37.75), (20.55, 37.6), (13.0, 37.6), (12.12, 38.48), 'C31.1']),
    ('RAIL12', 0.25, F, ['C31.1', (12.12, 41.3), (11.65, 41.77), (11.65, 44.54)]),
    ('RAIL12', 0.25, F, ['R24.1', (26.75, 51.2)]),
    ('RAIL12', 0.25, B, [(26.75, 51.2), (19.9, 51.2), (19.4, 50.7), (19.4, 42.0), (20.0, 41.4)]),
    ('RAILM', 0.25, F, [(13.5, 44.9), (12.3, 46.1), (12.3, 47.0)]),
    # --- SS2 (TL431 soft start)
    ('SS2', 0.2, F, [(17.9, 41.3), (17.0, 42.2)]),
    ('SS2', 0.2, F, ['C34.1', ('C34.1', 0, 2.17), ('C34.1', 0.55, 2.72), (21.65, 45.3)]),
    # --- feedback cell (U6 = CJ431 rot 90: REF bottom-left, K bottom-right, A top)
    ('FB_K', 0.2, F, ['D10.1', (22.6, 42.6), (23.0, 42.2), (26.5, 42.2), (26.9, 42.6), (26.9, 44.75), (26.55, 45.1)]),
    ('FB_K', 0.2, F, [(26.35, 45.5), (29.4, 45.5)]),
    ('FB_K', 0.2, F, [(26.35, 45.5), (26.35, 47.5), (25.45, 48.4)]),
    ('FB_K', 0.2, F, [(24.7, 48.9), (23.75, 49.85)]),
    ('FB_K', 0.2, F, [(23.35, 50.4), (23.35, 50.75), (22.9, 51.2), (20.4, 51.2), (19.95, 50.75), (19.95, 50.4)]),
    ('FB_REF', 0.2, F, [(24.45, 46.0), (24.45, 46.6), (23.25, 47.8), (22.1, 47.8), (21.7, 48.2)]),
    ('FB_REF', 0.2, F, [(21.65, 48.6), (18.25, 48.6)]),
    ('FB_REF', 0.2, F, [(17.85, 48.9), (16.9, 49.85)]),
    ('FB_CZ', 0.2, F, [(22.95, 48.9), (22.05, 49.8)]),
    ('LEDA', 0.2, F, ['U4.1', (28.3, 43.08)]),
    ('LEDA', 0.2, B, [(28.3, 43.08), (28.3, 46.8), (27.5, 47.6)]),
    ('LEDA', 0.2, F, [(27.5, 47.6), (26.9, 48.2)]),
    ('LEDA', 0.2, F, [(26.4, 48.9), (25.45, 49.85)]),
    ('LED_A', 0.25, F, ['R21.2', ('R21.2', -1.0, 0), ('R21.2', -1.3, 0.3), ('D8.2', -1.3, -0.3), ('D8.2', -1.0, 0), 'D8.2']),
    # --- VO1 tap for R26 (top of the feedback divider sits before L2): via in the VO1 pour -> B.Cu -> R26.1
    ('VO1', 0.25, B, [(18.4, 30.1), (15.6, 32.9), (15.6, 50.6), (16.25, 51.25), (18.25, 51.25)]),
    ('VO1', 0.25, F, ['R26.1', (18.25, 51.25)]),
    ('VOUT', 0.3, F, ['R30.1', (19.95, 36.75)]),
    ('SGND', 0.3, F, ['U7.3', ('U7.3', 0, 0.36), ('U7.3', 0.8, 0.36)]),
    ('SGND', 0.3, F, [('U6.3', 0, 0.19), ('U6.3', -0.9, 0.19)]),
]

VIAS = [
    # net, (dia, drill), [points]
    ('VCC', V45, [(72.55, 42.45), (63.95, 45.0), (64.3, 49.95)]),
    ('SS', V45, [(66.7, 48.6), (63.2, 46.9)]),
    ('UVLO', V45, [(45.3, 40.9), (53.5, 50.6)]),
    ('PGND', V45, [(63.575, 40.775), ('C14.2', 1.05, 0.325), ('R11.2', 0, 1.025), ('C15.2', 0, 1.075),
                   ('R13.2', 0, 1.025), ('C16.2', 0, 1.075), ('R15.2', 0, 1.025), ('Q4.2', 0, 0.9), (49.45, 36.4)]),
    ('PGND', V60, ['TP2.1', ('U5.3', 0, 1.38), ('U4.3', 0, 1.78), ('R1.2', 0, -0.925)]),
    ('VIN', V60, ['TP1.1', ('R14.1', 0, 1.125), ('D5.1', -1.1, 0)]),
    ('OVP_REF', V45, [(27.3, 38.6), (18.65, 36.9)]),
    ('RAIL12', V45, [(27.7, 35.83), (20.0, 41.4), (26.75, 51.2)]),
    ('LEDA', V45, [(28.3, 43.08), (27.5, 47.6)]),
    ('VO1', V45, [(18.4, 30.1), (18.25, 51.25)]),
    ('VOUT', V45, [(19.95, 36.75)]),
    ('SGND', V45, [('U7.3', 0.8, 0.36), ('U6.3', -0.9, 0.19)]),
]


def pad_xy(board, ref, num):
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        raise SystemExit(f'no footprint {ref}')
    for p in fp.Pads():
        if p.GetNumber() == num:
            q = p.GetPosition()
            return pcbnew.ToMM(q.x) - O, pcbnew.ToMM(q.y) - O
    raise SystemExit(f'no pad {ref}.{num}')


def pt(board, p):
    if isinstance(p, str):
        return pad_xy(board, *p.split('.'))
    if isinstance(p[0], str):
        x, y = pad_xy(board, *p[0].split('.'))
        return round(x + p[1], 4), round(y + p[2], 4)
    return p


def V(x, y):
    return pcbnew.VECTOR2I(MM(O + x), MM(O + y))


def add(board, routes=ROUTES, vias=VIAS, lock=True):
    nets = board.GetNetsByName()
    n_t = n_v = 0
    for net, w, layer, pts in routes:
        ni = nets[net]
        P = [pt(board, p) for p in pts]
        for a, b in zip(P, P[1:]):
            if abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6:
                continue
            t = pcbnew.PCB_TRACK(board)
            KEEP.append(t)
            t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(ni)
            t.SetLocked(lock)
            board.Add(t)
            n_t += 1
    for net, (d, dr), pts in vias:
        for p in pts:
            x, y = pt(board, p)
            v = pcbnew.PCB_VIA(board)
            KEEP.append(v)
            v.SetPosition(V(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(dr)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetNet(nets[net]); v.SetLocked(lock)
            board.Add(v)
            n_v += 1
    return n_t, n_v


if __name__ == '__main__':
    b = pcbnew.LoadBoard(sys.argv[1])
    KEEP.append(b)
    print('route.py: tracks %d, vias %d' % add(b))
    pcbnew.SaveBoard(sys.argv[2], b)
