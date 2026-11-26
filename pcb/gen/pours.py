"""pours.py: stage-2 ground / plane copper of the 48V_Supply board (re-runnable, after gen/route.py).

Usage (from pcb/, KiCad closed):  kpy gen/pours.py in.kicad_pcb out.kicad_pcb
 1. zone settings: In1 / In2 / B.Cu planes connect THT pads with thermal reliefs (0.4 gap, 4 x 0.8 spokes: J1, J2,
    T1, C18, C19 stay hand-solderable) and SMD pads / vias solid (THT_THERMAL); F.Cu power pours stay solid.
 2. local thermal copper (own net only): B.Cu VO1 under D3, a B.Cu SW patch no larger than Q1 (SW stays small),
    B.Cu CSP under R7.1 / Q1 sources, B.Cu + F.Cu CLAMP strip along the R2-R5 clamp resistors.
 3. plane vias: every SMD pad of PGND / SGND / VIN / VOUT that has no copper connection yet gets the shortest 45-deg
    stub + via that passes the clearance check below (no via in pad).
 4. thermal via arrays (D3, Q1, R2-R5, R7, D11) and stitching vias (PGND / SGND, denser at the Y caps and the hot-loop
    returns) on candidate grids; each via is kept only if it fits.
Fit check (pcbnew shapes): class clearance (P_PWR/S_PWR 0.3, signals / grounds 0.2, SW/CLAMP/SEC/SNB_S 0.4,
P<->S 3.0), hole-to-hole 0.3, copper-to-edge, isolation gap and M3 keep-outs, F.Cu / B.Cu pours of other nets
(priority >= 4) are hard obstacles; In1 / In2 / B.Cu ground planes of other nets just re-fill around the via.
"""
import sys, os, json, math
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL

MM = pcbnew.FromMM
T = pcbnew.ToMM
O = 100.0
F, I1, I2, B = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
KEEP = []
W, H, G0, G1 = PL.W, PL.H, PL.GAP_X0, PL.GAP_X1
HOLES = [(3.8, 3.8), (W - 3.8, 3.8), (3.8, H - 3.8), (W - 3.8, H - 3.8)]
HOLE_R = 6.5                                  # = copper.HOLE_KEEPOUT_R (Ø13 keep-out)
NOISY = {'SW', 'CLAMP', 'SEC', 'SNB_S'}
PLANE_NETS = {'PGND': I1, 'SGND': I1, 'VIN': I2, 'VOUT': I2}

# local thermal / spreading zones: (net, layer, priority, rects)
LOCAL_ZONES = [
    ('VO1', B, 5, [(17.4, 5.6, 26.0, 15.2)]),                      # under D3 tab + L2.1 (VO1), heat sink for D3
    ('SW', B, 6, [(63.4, 28.6, 70.0, 33.85)]),                     # under Q1 drain only (~35 mm2)
    ('CSP', B, 6, [(63.9, 34.3, 67.75, 36.4), (63.9, 36.4, 65.4, 39.85)]),   # under Q1 sources / R7.1
    ('CLAMP', B, 5, [(41.6, 3.65, 77.2, 5.25)]),                   # widens the stage-1 CLAMP bus under R2-R5
]
# F.Cu CLAMP pads below each clamp resistor pad (room for thermal vias next to the pad)
for _x in (42.46, 71.79):
    LOCAL_ZONES.append(('CLAMP', F, 5, [(_x - 0.62, 3.6, _x + 0.62, 5.6)]))
LOCAL_ZONES.append(('CLAMP', F, 5, [(55.57, 3.6, 58.68, 5.6)]))     # R3.2 / R4.2 share one strip

V45 = (0.45, 0.2)
V60 = (0.6, 0.3)


def grid(x0, y0, x1, y1, p):
    out = []
    nx, ny = int(round((x1 - x0) / p)), int(round((y1 - y0) / p))
    for i in range(nx + 1):
        for j in range(ny + 1):
            out.append((round(x0 + i * (x1 - x0) / max(nx, 1), 3), round(y0 + j * (y1 - y0) / max(ny, 1), 3)))
    return out


def ring(cx, cy, r, n, a0=0):
    return [(round(cx + r * math.cos(math.radians(a0 + 360 * k / n)), 3),
             round(cy + r * math.sin(math.radians(a0 + 360 * k / n)), 3)) for k in range(n)]


# thermal arrays: (net, via, candidate points); kept where they fit (in same-net F.Cu copper, no pad overlap)
THERMAL = [
    ('VO1', V45, [(20.55, y) for y in (10.5, 11.3, 12.1, 12.9)] + [(x, 13.68) for x in (21.2, 22.0, 22.8)]
     + grid(17.9, 5.3, 19.3, 8.2, 0.7)),                                        # D3 tab / L2.1
    ('SW', V45, [(63.75, y) for y in (29.0, 29.8, 30.6, 31.4, 32.2, 33.0)]),   # Q1 (none at x 69.45: In1 slot, review P3-2)
    ('CSP', V45, [(65.33, 35.1), (66.6, 35.1), (64.6, 36.0), (65.95, 36.0), (67.2, 36.0)]),   # Q1 sources / R7.1
    ('VIN', V60, [(49.325, 2.3), (64.925, 2.3)]),                              # R2-R5 VIN pads (3 vias each pair)
    ('CLAMP', V45, [(x, 5.15) for x in (42.46, 56.19, 58.06, 71.79)] + [(57.12, 5.0), (57.12, 4.2)]),
]

STITCH = [
    # Y-cap ends and hot-loop returns first (denser), then a 3 mm grid on each side
    ('PGND', V45, ring(39.7, 49.6, 1.9, 8, 22.5) + ring(57.3, 46.0, 2.6, 8)),           # C19.1, C1-
    ('SGND', V45, ring(29.7, 49.6, 1.9, 8, 22.5) + ring(29.7, 2.6, 1.9, 8, 22.5)),     # C19.2, C18.2
    ('SGND', V45, grid(26.6, 14.0, 30.9, 31.8, 1.4)),                                   # C21-C24 SGND -> T1.12 pour
    ('PGND', V45, grid(66.9, 5.4, 69.9, 28.2, 1.4)),                                    # C3-C37 PGND strip
    ('PGND', V45, grid(76.5, 15.4, 83.3, 24.5, 1.5)),                                   # J1- / D1 / C2 returns
    ('PGND', V45, grid(G1 + 1.5, 1.5, W - 1.5, H - 1.5, 4.0)),       # 1.5 mm from the edge: no plane bites
    ('SGND', V45, grid(1.5, 1.5, G0 - 1.5, H - 1.5, 4.0)),
]


# ----------------------------------------------------------------------------------------------- geometry helpers
def P(x, y):
    return pcbnew.VECTOR2I(MM(O + x), MM(O + y))


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


class Board:
    def __init__(self, b):
        self.b = b
        pro = json.load(open(os.path.splitext(b.GetFileName())[0] + '.kicad_pro'))
        ns = pro['net_settings']
        clr = {c['name']: c['clearance'] for c in ns['classes']}
        self.cls = {p['pattern']: p['netclass'] for p in ns['netclass_patterns']}
        self.clr = clr
        self.refresh()

    def refresh(self):
        b = self.b
        self.pads, self.tracks, self.vias, self.zones, self.holes = [], [], [], [], []
        for fp in b.GetFootprints():
            for p in fp.Pads():
                lays = [l for l in (F, I1, I2, B) if p.IsOnLayer(l)]
                if not lays:
                    continue                                  # paste-only sub-pads (TO-277A, TDSON)
                ps = p.GetEffectivePolygon(F if p.IsOnLayer(F) else B)
                KEEP.append(ps)
                bb = p.GetBoundingBox()
                self.pads.append(dict(net=p.GetNetname(), poly=ps, lays=lays, pad=p,
                                      bb=(T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O)))
                if p.HasHole():
                    c = p.GetPosition()
                    self.holes.append((T(c.x) - O, T(c.y) - O, T(p.GetDrillSize().x) / 2))
        for t in b.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                c = t.GetPosition()
                x, y = T(c.x) - O, T(c.y) - O
                self.vias.append((x, y, T(t.GetWidth(F)) / 2, t.GetNetname()))
                self.holes.append((x, y, T(t.GetDrillValue()) / 2))
            elif t.GetClass() == 'PCB_TRACK':
                s, e = t.GetStart(), t.GetEnd()
                self.tracks.append((T(s.x) - O, T(s.y) - O, T(e.x) - O, T(e.y) - O, T(t.GetWidth()) / 2, t.GetLayer(), t.GetNetname()))
        for z in b.Zones():
            if z.GetIsRuleArea() or z.GetAssignedPriority() < 4:
                continue
            for l in z.GetLayerSet().Seq():
                fp = z.GetFilledPolysList(l)
                if fp and fp.OutlineCount():
                    KEEP.append(fp)
                    self.zones.append((z.GetNetname(), l, fp))

    def side(self, net):
        c = self.cls.get(net, 'Default')
        return c[0] if c[0] in 'PS' else ''

    def clearance(self, a, b):
        if self.side(a) and self.side(b) and self.side(a) != self.side(b):
            return 3.0
        c = max(self.clr.get(self.cls.get(a, 'Default'), 0.2), self.clr.get(self.cls.get(b, 'Default'), 0.2))
        if a in NOISY or b in NOISY:
            c = max(c, 0.4)
        return c

    def via_fits(self, net, x, y, r, dr):
        m = 0.02
        if not (G0 >= x + r or x - r >= G1):
            return False
        if any(math.hypot(x - hx, y - hy) < HOLE_R + r for hx, hy in HOLES):
            return False
        edge = 0.5 if self.cls.get(net, '').endswith('PWR') else 0.35
        if min(x, y, W - x, H - y) < r + edge:
            return False
        for hx, hy, hr in self.holes:
            if math.hypot(x - hx, y - hy) < dr + hr + 0.3:
                return False
        for vx, vy, vr, vn in self.vias:
            if vn != net and math.hypot(x - vx, y - vy) < r + vr + self.clearance(net, vn) + m:
                return False
        for ax, ay, bx, by, hw, l, tn in self.tracks:
            if tn != net and seg_dist(x, y, ax, ay, bx, by) < r + hw + self.clearance(net, tn) + m:
                return False
        pt = P(x, y)
        for d in self.pads:
            x0, y0, x1, y1 = d['bb']
            c = r + 3.2
            if x < x0 - c or x > x1 + c or y < y0 - c or y > y1 + c:
                continue
            if d['net'] == net:
                if d['poly'].Contains(pt) or math.sqrt(d['poly'].SquaredDistance(pt)) / 1e6 < r - 0.001:
                    return False          # no via in (or overlapping) a pad, even of the same net
                continue
            if d['poly'].Contains(pt) or math.sqrt(d['poly'].SquaredDistance(pt)) / 1e6 < r + self.clearance(net, d['net']) + m:
                return False
        for zn, l, fp in self.zones:
            if zn == net:
                continue
            if fp.Contains(pt) or math.sqrt(fp.SquaredDistance(pt)) / 1e6 < r + self.clearance(net, zn) + m:
                return False
        return True

    def stub_fits(self, net, a, b, hw, own):
        """track a->b of width 2*hw: clearance to everything of other nets (sampled every 0.05 mm)."""
        L = math.dist(a, b)
        n = max(2, int(L / 0.05) + 1)
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n
            y = a[1] + (b[1] - a[1]) * i / n
            pt = P(x, y)
            for vx, vy, vr, vn in self.vias:
                if vn != net and math.hypot(x - vx, y - vy) < hw + vr + self.clearance(net, vn) + 0.02:
                    return False
            for ax, ay, bx, by, thw, l, tn in self.tracks:
                if tn != net and l == F and seg_dist(x, y, ax, ay, bx, by) < hw + thw + self.clearance(net, tn) + 0.02:
                    return False
            for d in self.pads:
                if d['net'] == net or F not in d['lays']:
                    continue
                x0, y0, x1, y1 = d['bb']
                if x < x0 - 3.5 or x > x1 + 3.5 or y < y0 - 3.5 or y > y1 + 3.5:
                    continue
                if d['poly'].Contains(pt) or math.sqrt(d['poly'].SquaredDistance(pt)) / 1e6 < hw + self.clearance(net, d['net']) + 0.02:
                    return False
            for zn, l, fp in self.zones:
                if zn != net and l == F and (fp.Contains(pt) or math.sqrt(fp.SquaredDistance(pt)) / 1e6 < hw + self.clearance(net, zn) + 0.02):
                    return False
        return True

    def in_same_net_copper(self, net, x, y, layer=F):
        pt = P(x, y)
        for zn, l, fp in self.zones:
            if zn == net and l == layer and fp.Contains(pt):
                return True
        return False


def add_via(b, net, x, y, size, locked=False):
    v = pcbnew.PCB_VIA(b)
    KEEP.append(v)
    v.SetPosition(P(x, y)); v.SetWidth(MM(size[0])); v.SetDrill(MM(size[1]))
    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(b.GetNetsByName()[net]); v.SetLocked(locked)
    b.Add(v)
    return v


def add_track(b, net, a, c, w):
    t = pcbnew.PCB_TRACK(b)
    KEEP.append(t)
    t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(F); t.SetNet(b.GetNetsByName()[net])
    b.Add(t)


def fill(b):
    b.BuildConnectivity()
    pcbnew.ZONE_FILLER(b).Fill([z for z in b.Zones() if not z.GetIsRuleArea()])


# ----------------------------------------------------------------------------------------------- steps
def zone_settings(b):
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        if z.GetAssignedPriority() < 4:                     # planes and ground pours
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
            z.SetThermalReliefGap(MM(0.4))
            z.SetThermalReliefSpokeWidth(MM(0.8))
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)


def local_zones(b):
    nets = b.GetNetsByName()
    for net, layer, prio, rects in LOCAL_ZONES:
        ps = pcbnew.SHAPE_POLY_SET()
        KEEP.append(ps)
        for x0, y0, x1, y1 in rects:                       # union of the rectangles -> one zone per outline
            one = pcbnew.SHAPE_POLY_SET(); KEEP.append(one); one.NewOutline()
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                v = P(x, y); one.Append(v.x, v.y)
            ps.BooleanAdd(one)
        ps.Simplify()
        for k in range(ps.OutlineCount()):
            z = pcbnew.ZONE(b)
            KEEP.append(z)
            z.SetLayer(layer); z.SetNet(nets[net]); z.SetAssignedPriority(prio)
            z.SetZoneName(f'{net}_{b.GetLayerName(layer)}_local')
            z.SetMinThickness(MM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            z.SetLocalClearance(MM(0.3))
            o = z.Outline(); o.NewOutline()
            ol = ps.Outline(k)
            for i in range(ol.PointCount()):
                q = ol.CPoint(i); o.Append(q.x, q.y)
            b.Add(z)


def pad_connected(bd, d):
    """SMD pad counts as connected if a same-net track ends in it or a same-net F.Cu pour covers its centre."""
    p = d['pad']
    c = p.GetPosition()
    x, y = T(c.x) - O, T(c.y) - O
    x0, y0, x1, y1 = d['bb']
    for i in range(5):                                  # same-net pour over any part of the pad
        for j in range(5):
            qx, qy = x0 + (x1 - x0) * (0.1 + 0.2 * i), y0 + (y1 - y0) * (0.1 + 0.2 * j)
            if d['poly'].Contains(P(qx, qy)) and bd.in_same_net_copper(d['net'], qx, qy, F if F in d['lays'] else B):
                return True
    for vx, vy, vr, vn in bd.vias:
        if vn == d['net'] and d['poly'].Contains(P(vx, vy)):
            return True
    for ax, ay, bx, by, hw, l, tn in bd.tracks:
        if tn == d['net'] and l in d['lays']:
            for k in range(11):
                if d['poly'].Contains(P(ax + (bx - ax) * k / 10, ay + (by - ay) * k / 10)):
                    return True
    return False


def plane_vias(b, bd):
    added = []
    for d in bd.pads:
        net = d['net']
        if net not in PLANE_NETS or d['pad'].HasHole() or F not in d['lays']:
            continue
        if pad_connected(bd, d):
            continue
        c = d['pad'].GetPosition()
        cx, cy = T(c.x) - O, T(c.y) - O
        size = V45
        r = size[0] / 2
        best = None
        for k in range(8):
            a = math.radians(45 * k)
            ux, uy = round(math.cos(a), 6), round(math.sin(a), 6)
            s = 0.3
            while s < 3.0:
                x, y = round(cx + ux * s, 3), round(cy + uy * s, 3)
                if not d['poly'].Contains(P(x, y)) and math.sqrt(d['poly'].SquaredDistance(P(x, y))) / 1e6 >= r - 0.001:
                    if bd.via_fits(net, x, y, r, size[1] / 2):
                        w = min(0.4, 0.8 * min(d['bb'][2] - d['bb'][0], d['bb'][3] - d['bb'][1]))
                        if bd.stub_fits(net, (cx, cy), (x, y), w / 2, d):
                            if best is None or s < best[0]:
                                best = (s, x, y, w)
                            break
                s += 0.05
        ref = d['pad'].GetParentFootprint().GetReference() + '.' + d['pad'].GetNumber()
        if best is None:
            print('  plane via: no fit for', ref, net)
            continue
        s, x, y, w = best
        add_track(b, net, (cx, cy), (x, y), w)
        add_via(b, net, x, y, size)
        bd.vias.append((x, y, r, net)); bd.holes.append((x, y, size[1] / 2))
        bd.tracks.append((cx, cy, x, y, w / 2, F, net))
        added.append(ref)
    print('plane vias:', len(added), ' '.join(added))


def via_sets(b, bd, sets, need_copper):
    n = 0
    cnt = {}
    for net, size, pts in sets:
        r = size[0] / 2
        for x, y in pts:
            if need_copper and not bd.in_same_net_copper(net, x, y, F):
                continue
            if not need_copper:
                # stitching: the spot must be inside the same-net B.Cu pour (or F.Cu pour) after the fill
                if not (bd_fill_has(b, net, x, y)):
                    continue
            if bd.via_fits(net, x, y, r, size[1] / 2):
                add_via(b, net, x, y, size)
                bd.vias.append((x, y, r, net)); bd.holes.append((x, y, size[1] / 2))
                n += 1
                cnt[net] = cnt.get(net, 0) + 1
    print('   ', cnt)
    return n


def bd_fill_has(b, net, x, y):
    """stitching spot: same-net fill on In1 and on B.Cu, with 0.6 mm of B.Cu fill around it (no via in a sliver)."""
    pt = P(x, y)
    ok = {B: False, I1: False}
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != net:
            continue
        for l in (B, I1):
            if z.IsOnLayer(l):
                fp = z.GetFilledPolysList(l)
                if fp and fp.Contains(pt):
                    ok[l] = ok[l] or (l == I1 or margin_ok(fp, pt))
    return ok[B] and ok[I1]


def margin_ok(fp, pt, m=0.6):
    for dx, dy in ((m, 0), (-m, 0), (0, m), (0, -m)):
        if not fp.Contains(pcbnew.VECTOR2I(pt.x + MM(dx), pt.y + MM(dy))):
            return False
    return True


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    KEEP.append(b)
    zone_settings(b)
    local_zones(b)
    fill(b)
    bd = Board(b)
    plane_vias(b, bd)
    fill(b)
    bd.refresh()
    print('thermal vias:', via_sets(b, bd, THERMAL, True))
    fill(b)
    bd.refresh()
    print('stitching vias:', via_sets(b, bd, STITCH, False))
    fill(b)
    pcbnew.SaveBoard(dst, b)
    print('wrote', dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
