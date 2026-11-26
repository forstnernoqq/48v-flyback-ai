"""copper.py: stage-1 critical power copper (called by place.py after placement).

Coordinates: board-relative mm (origin = board top-left), same as gen/placement.py. The numbers follow the pad
positions of the placement in placement.py (W 88 x H 52, T1 at 45.85/20.4); re-check them if the placement moves.

Contents
  F.Cu   power pours (priority 4-6, solid pad connection): SW (pins 1/2 -> Q1 drain -> D2 anode, nothing else),
         VIN (T1 pins 5/6 + input cap VIN pads), PGND cap strip, CSP (Q1 sources -> R7 pad 1), R7 PGND, CLAMP,
         VIN_RAW / VIN_F / VIN_P input chain, L1 VIN, C1 pads; secondary SEC, VO1, SGND (caps -> pin 8), VOUT.
  In1    solid ground: PGND (primary) | SGND (secondary), split by the 3 mm keep-out strip.
  In2    VIN (primary); VO1 (under the rectifier / VO1 bank) and VOUT (left + bottom-left) on the secondary.
  B.Cu   PGND | SGND pours (priority 0) + VIN_RAW strip.
  Vias   0.6/0.3 arrays at the power pads (0.45/0.2 between adjacent same-net cap pads), U1 EP vias.
  Tracks Kelvin CS pickup R7 pad 1 -> R9; GATE_Q Q1 pin 4 -> R8 / D6, GATE R8 -> U1 pin 3, D6 K -> GATE.
"""
import pcbnew
import placement as PL

MM = pcbnew.FromMM
F, I1, I2, B = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
W, H, G0, G1 = PL.W, PL.H, PL.GAP_X0, PL.GAP_X1

ZONES = [
    # (net, layer, priority, full_connection, [rects x0, y0, x1, y1] or ('poly', [pts]))
    # ---------------- primary F.Cu
    ('SW', F, 6, True, [(58.3, 25.2, 63.4, 32.3), (63.4, 28.6, 69.2, 33.85), (69.2, 30.5, 72.5, 32.7)]),
    ('VIN', F, 5, True, [(58.3, 5.3, 63.4, 24.6), (63.4, 5.2, 65.45, 28.2), (63.3, 0.9, 66.5, 5.2)]),  # + R4/R5 VIN pads
    ('CSP', F, 6, True, [(63.9, 34.3, 67.75, 36.0), (63.9, 36.0, 65.4, 39.85)]),
    ('PGND', F, 4, True, [(66.85, 5.2, 68.45, 28.2), (68.45, 5.6, 70.1, 10.0), (68.45, 14.1, 69.15, 15.5)]),
    ('PGND', F, 4, True, [(69.85, 34.3, 71.9, 39.9)]),                         # R7 pad 2
    ('CLAMP', F, 5, True, [(73.6, 29.35, 79.8, 31.0), (73.6, 31.0, 76.5, 32.7), (72.8, 32.7, 75.15, 37.05)]),
    ('VIN', F, 5, True, [(76.8, 32.3, 79.9, 34.9)]),                           # C10 pad 1
    ('VIN', F, 5, True, [(72.45, 38.45, 75.15, 42.3)]),                        # D11 anode
    ('VIN_RAW', F, 5, True, [(68.7, 10.5, 76.7, 13.6)]),
    ('VIN_RAW', B, 5, True, [(68.7, 10.5, 76.7, 13.6)]),
    ('VIN_F', F, 5, True, [(68.8, 16.1, 72.1, 21.3), (68.8, 21.3, 70.95, 27.0)]),
    ('VIN_P', F, 5, True, [(73.55, 23.45, 76.0, 27.1), (76.0, 26.2, 84.0, 28.95), (80.3, 28.95, 82.0, 39.6)]),
    ('PGND', F, 4, True, [(76.2, 15.1, 83.6, 24.8)]),                          # J1 pin 1 -> D1 / C2 returns
    ('VIN', F, 5, True, [(47.7, 0.9, 50.95, 4.6)]),                            # R2 / R3 VIN pads (top strip)
    ('VIN', F, 5, True, [(84.8, 35.75, 87.6, 42.6)]),                          # L1 pad 2 + 8-via field (review P2-1)
    ('VIN', F, 5, True, [(47.3, 43.7, 51.3, 44.9)]),                           # C1 +
    ('PGND', F, 4, True, [(55.3, 43.7, 59.3, 44.9)]),                          # C1 -
    # ---------------- secondary F.Cu
    ('SNB_S', F, 6, True, [(19.9, 0.6, 21.75, 7.95), (17.5, 1.9, 19.9, 3.75)]),   # R19/R20 -> C20
    ('SEC', F, 6, True, [(26.15, 0.6, 28.0, 8.5), (26.15, 8.5, G0 - 0.05, 12.6)]),
    ('VO1', F, 5, True, [(17.6, 5.0, 19.5, 8.4), (17.6, 8.4, 25.8, 13.45), (17.6, 13.45, 24.9, 30.6)]),
    ('SGND', F, 4, True, [(26.35, 13.6, G0 - 0.05, 28.9)]),                 # caps -> T1 pin 8; pad 12 (NC) left bare
    ('VOUT', F, 5, True, [(0.8, 8.2, 17.0, 15.2), (8.2, 15.2, 11.8, 32.2), (3.9, 24.05, 8.2, 27.45),
                          (1.4, 32.15, 11.85, 33.8), (1.4, 33.8, 4.1, 35.1)]),
    # ---------------- planes
    ('PGND', I1, 0, False, [(G1, 0, W, H)]),
    ('SGND', I1, 0, False, [(0, 0, G0, H)]),
    ('VIN', I2, 0, False, [(G1, 0, W, H)]),
    ('VO1', I2, 1, False, [(17.4, 0, G0, 33.3)]),
    ('VOUT', I2, 0, False, ('poly', [(0, 0, ), (16.9, 0), (16.9, 33.8), (G0, 33.8), (G0, H), (0, H)])),
    ('PGND', B, 0, False, [(G1, 0, W, H)]),
    ('SGND', B, 0, False, [(0, 0, G0, H)]),
]

V6, V4 = (0.6, 0.3), (0.45, 0.2)
CAP_Y = [6.75 + i * 3.35 for i in range(7)]                 # C3..C8, C37 centres
SCAP_Y = [15.35 + i * 3.35 for i in range(4)]               # C21..C24 centres
VIAS = [
    # net, size, [(x, y)]
    ('VIN', V6, [(62.55, y) for y in (6.6, 9.5, 12.4, 15.3, 18.2, 21.1, 23.9)]),
    ('VIN', V4, [(64.625, (a + b) / 2) for a, b in zip(CAP_Y, CAP_Y[1:])]),
    ('PGND', V4, [(67.575, (a + b) / 2) for a, b in zip(CAP_Y, CAP_Y[1:])]),
    ('PGND', V6, [(68.75, 6.2), (69.4, 9.5), (68.75, 14.8)]),
    ('PGND', V6, [(71.55, 35.0), (71.55, 36.4), (71.55, 37.8), (71.55, 39.2), (70.55, 35.0)]),   # R7 pad 2
    ('PGND', V4, [(67.65, 44.85), (68.25, 44.85), (68.85, 44.85)]),                          # U1 EP (3rd via: review P3-4)
    ('VIN', V6, [(77.6, 34.4), (78.9, 34.4)]),                                               # C10
    ('VIN', V6, [(73.05, 41.75), (74.5, 41.75)]),                                            # D11 A
    ('VIN_RAW', V6, [(72.42, 11.0), (72.42, 12.05), (72.42, 13.1)]),
    ('VIN', V6, [(x, y) for y in (40.05, 41.05) for x in (85.0, 85.7, 86.4, 87.1)]),          # L1 pad 2: 8 vias to In2 VIN
    ('VIN', V6, [(48.5, 44.15), (50.1, 44.15)]),                                             # C1 +
    ('PGND', V6, [(56.5, 44.15), (58.1, 44.15)]),                                            # C1 -
    ('PGND', V6, [(79.0, 21.0), (80.4, 21.0), (81.8, 21.0)]),                               # D1 / C2 return
    # secondary
    ('VO1', V6, [(23.3, y) for y in (14.3, 17.2, 22.6, 26.0, 28.6)]),
    ('VO1', V4, [(24.175, (a + b) / 2) for a, b in zip(SCAP_Y, SCAP_Y[1:])]),
    ('VO1', V6, [(18.6, 9.0), (18.6, 15.0), (18.6, 23.0)]),
    ('SGND', V6, [(28.35, y) for y in (15.35, 18.7, 22.05, 25.4, 28.6, 31.3)]),
    ('SGND', V4, [(27.125, (a + b) / 2) for a, b in zip(SCAP_Y, SCAP_Y[1:])]),
    ('SGND', V6, [(13.6, 21.45), (15.8, 21.45), (13.6, 30.35), (15.8, 30.35)]),   # C25 / C26 (C29, C27, C28, D7: pours.py)
    ('VIN', V6, [(49.325, 1.6), (49.325, 3.0), (64.925, 1.6), (64.925, 3.0), (72.2, 8.4)]),  # R2-R5 VIN, C9 VIN
    ('CLAMP', V6, [(74.6, 29.9), (42.46, 4.45), (56.19, 4.45), (58.06, 4.45), (71.79, 4.45)]),
    ('VOUT', V6, [(15.6, 9.0), (10.0, 9.0), (10.0, 16.0), (10.0, 22.0), (10.0, 28.0), (10.0, 31.5)]),
]

TRACKS = [
    # net, width, layer, [points]
    ('CSP', 0.25, F, [(66.2, 40.725), (66.2, 40.3), (65.15, 39.25)]),          # Kelvin: R7 pad 1 inner edge -> R9
    ('GATE_Q', 0.4, F, [(68.505, 35.075), (68.505, 40.725)]),                 # Q1 G -> R8 pad 2 (under R7 body)
    ('GATE_Q', 0.3, F, [(68.505, 40.5), (70.6, 40.5)]),                       # -> D6 anode
    ('GATE', 0.3, F, [(68.5, 42.375), (68.5, 43.9)]),                          # R8 pad 1 -> U1 pin 3
    ('GATE', 0.3, F, [(70.6, 42.6), (68.5, 42.6)]),                           # D6 K -> GATE
    ('SW', 0.8, F, [(62.76, 32.0), (62.76, 36.3)]),                            # DNP drain snubber R6
    ('VIN', 0.5, F, [(71.2, 8.4), (72.2, 8.4)]),                               # C9 VIN pad -> via
    # CLAMP bus: CLAMP pour (D2 K / C10) -> B.Cu -> along the top edge -> R2..R5 CLAMP pads
    ('CLAMP', 0.8, B, [(74.6, 29.9), (76.6, 29.9), (77.6, 28.9), (77.6, 7.2), (74.85, 4.45), (42.46, 4.45)]),   # corner clear of the Ø13 H2 keep-out
    ('CLAMP', 0.8, F, [(42.46, 2.3), (42.46, 4.45)]),
    ('CLAMP', 0.8, F, [(56.19, 2.3), (56.19, 4.45)]),
    ('CLAMP', 0.8, F, [(58.06, 2.3), (58.06, 4.45)]),
    ('CLAMP', 0.8, F, [(71.79, 2.3), (71.79, 4.45)]),
    # SGND pad stubs to the In1 vias (secondary output caps / TVS)
    ('SGND', 0.6, F, [(13.6, 20.6), (13.6, 21.45)]), ('SGND', 0.6, F, [(15.8, 20.6), (15.8, 21.45)]),
    ('SGND', 0.6, F, [(13.6, 29.5), (13.6, 30.35)]), ('SGND', 0.6, F, [(15.8, 29.5), (15.8, 30.35)]),
]


HOLE_KEEPOUT_R = 6.5   # mm: Ø13 keep-out (review P1-1): a Ø7 washer / standoff stays >= 3 mm from all copper


def hole_keepouts(board, KEEP, V):
    import math
    for fp in board.GetFootprints():
        if not fp.GetReference().startswith('H'):
            continue
        p = fp.GetPosition()
        z = pcbnew.ZONE(board); KEEP.append(z)
        z.SetIsRuleArea(True); z.SetZoneName('HOLE_' + fp.GetReference())
        ls = pcbnew.LSET(); KEEP.append(ls)
        for l in (F, I1, I2, B):
            ls.AddLayer(l)
        z.SetLayerSet(ls)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        o = z.Outline(); o.NewOutline()
        for i in range(32):
            a = 2 * math.pi * i / 32
            rr = HOLE_KEEPOUT_R / math.cos(math.pi / 32)          # polygon circumscribes the circle
            o.Append(int(p.x + MM(rr) * math.cos(a)), int(p.y + MM(rr) * math.sin(a)))
        board.Add(z)


def add(board, KEEP, V):
    hole_keepouts(board, KEEP, V)
    nets = board.GetNetsByName()

    def net(n):
        ni = nets[n] if n in nets else None
        if ni is None:
            raise SystemExit(f'net {n} not on board')
        return ni

    for name, layer, prio, full, shapes in ZONES:
        polys = [shapes[1]] if isinstance(shapes, tuple) else [[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in shapes]
        ps = pcbnew.SHAPE_POLY_SET()
        KEEP.append(ps)
        for pts in polys:                     # union of the rectangles -> one outline per zone
            one = pcbnew.SHAPE_POLY_SET()
            KEEP.append(one)
            one.NewOutline()
            for p in pts:
                v = V(p[0], p[1]); one.Append(v.x, v.y)
            ps.BooleanAdd(one)
        ps.Simplify()
        for k in range(ps.OutlineCount()):
            z = pcbnew.ZONE(board)
            KEEP.append(z)
            z.SetLayer(layer)
            z.SetNet(net(name))
            z.SetAssignedPriority(prio)
            z.SetZoneName(f'{name}_{board.GetLayerName(layer)}')
            z.SetMinThickness(MM(0.25))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if full else pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetThermalReliefGap(MM(0.4))
            z.SetThermalReliefSpokeWidth(MM(0.6))
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            z.SetLocalClearance(MM(0.3) if layer != F or not full else MM(0.2))
            o = z.Outline(); o.NewOutline()
            ol = ps.Outline(k)
            for i in range(ol.PointCount()):
                pt = ol.CPoint(i); o.Append(pt.x, pt.y)
            board.Add(z)
    for name, (d, dr), pts in VIAS:
        for x, y in pts:
            v = pcbnew.PCB_VIA(board)
            KEEP.append(v)
            v.SetPosition(V(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(dr))
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetNet(net(name))
            v.SetLocked(True)
            board.Add(v)
    for name, w, layer, pts in TRACKS:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            KEEP.append(t)
            t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(MM(w)); t.SetLayer(layer)
            t.SetNet(net(name)); t.SetLocked(True)
            board.Add(t)
