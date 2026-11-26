"""Independent isolation / geometry checks (reviewer). Usage: kpy ana1.py board.kicad_pcb"""
import sys, math
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
KEEP = [b]
T = pcbnew.ToMM
ERR = pcbnew.FromMM(0.002)
LAY = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'B.Cu': pcbnew.B_Cu}


def side_of(item):
    if item.GetNetname() == '':
        return 'N'
    c = item.GetNetClassName().split(',')[0]
    return c[0] if c[:2] in ('P_', 'S_') else '?'


def polys(layer):
    """dict net -> SHAPE_POLY_SET for copper on layer (pads, tracks, vias, zone fills)."""
    d = {}
    def get(n):
        if n not in d:
            d[n] = pcbnew.SHAPE_POLY_SET(); KEEP.append(d[n])
        return d[n]
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(layer) and p.IsOnCopperLayer():
                if p.FlashLayer(layer):
                    p.TransformShapeToPolygon(get((p.GetNetname(), side_of(p))), layer, 0, ERR, pcbnew.ERROR_INSIDE)
    for t in b.GetTracks():
        if t.IsOnLayer(layer):
            if t.Type() == pcbnew.PCB_VIA_T and not t.FlashLayer(layer):
                continue
            t.TransformShapeToPolygon(get((t.GetNetname(), side_of(t))), layer, 0, ERR, pcbnew.ERROR_INSIDE)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(layer):
            f = z.GetFilledPolysList(layer)
            if f and f.OutlineCount():
                get((z.GetNetname(), side_of(z))).BooleanAdd(f)
    for s in d.values():
        s.Simplify()
    return d


def mind(A, B):
    best = (1e18, None)
    for X, Y in ((A, B), (B, A)):
        if X.OutlineCount() == 0 or Y.OutlineCount() == 0:
            return (None, None)
        for k in range(X.OutlineCount()):
            ol = X.Outline(k)
            for i in range(ol.PointCount()):
                q = ol.CPoint(i)
                dd = Y.SquaredDistance(q)
                if dd < best[0]:
                    best = (dd, q)
    return (T(int(math.sqrt(best[0]))), (round(T(best[1].x) - 100, 2), round(T(best[1].y) - 100, 2)))


def union(d, s):
    u = pcbnew.SHAPE_POLY_SET(); KEEP.append(u)
    for (n, sd), p in d.items():
        if sd == s:
            u.BooleanAdd(p)
    u.Simplify()
    return u


def pt_dist(polyset, x, y):
    v = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    return T(int(math.sqrt(polyset.SquaredDistance(v))))


print('== P<->S min copper distance per layer (board coords, origin top-left)')
LD = {}
for ln, l in LAY.items():
    d = polys(l)
    LD[ln] = d
    P, S = union(d, 'P'), union(d, 'S')
    print(f'  {ln:7s} P<->S {mind(P, S)}')

print('== mounting holes: nearest copper per layer (distance from hole centre, edge = centre-r)')
for ref in ('H1', 'H2', 'H3', 'H4'):
    fp = b.FindFootprintByReference(ref)
    x, y = T(fp.GetPosition().x), T(fp.GetPosition().y)
    for ln, d in LD.items():
        best = []
        for (n, sd), p in d.items():
            if n == '':
                continue
            best.append((pt_dist(p, x, y), n, sd))
        best.sort()
        print(f'  {ref} ({x-100:.2f},{y-100:.2f}) {ln:7s} ' + ', '.join(f'{n}[{sd}] {dd:.2f}' for dd, n, sd in best[:3]))

print('== T1 MP pads / core: nearest P and S copper per layer')
t1 = b.FindFootprintByReference('T1')
for p in t1.Pads():
    if p.GetNetname() == '':
        x, y = T(p.GetPosition().x), T(p.GetPosition().y)
        r = T(p.GetSize(pcbnew.F_Cu).x) / 2
        for ln, d in LD.items():
            best = sorted((pt_dist(pp, x, y) - r, n, sd) for (n, sd), pp in d.items() if n)
            print(f'  T1.{p.GetNumber()} ({x-100:.2f},{y-100:.2f}) r={r} {ln:7s} ' + ', '.join(f'{n}[{sd}] {dd:.2f}' for dd, n, sd in best[:3]))

# core outline (TDK hole arrangement): |dx|<=10.1 for |dy| in [3.3,10.6], tapering; use max |dx| 10.1 (24.7 diag max)
cx, cy = T(t1.GetPosition().x), T(t1.GetPosition().y)
print(f'== T1 centre ({cx-100:.2f},{cy-100:.2f}); core x-extent {cx-10.1-100:.2f}..{cx+10.1-100:.2f}, y {cy-14.25-100:.2f}..{cy+14.25-100:.2f}')
# secondary copper inside the core outline region (approximate octagon) on F.Cu
oct_pts = []
for (dx, dy) in [(-3.25, -14.25), (3.25, -14.25), (10.1, -6.9), (6.8, -3.3), (6.8, 3.3), (10.1, 6.9), (3.25, 14.25), (-3.25, 14.25),
                 (-10.1, 6.9), (-6.8, 3.3), (-6.8, -3.3), (-10.1, -6.9)]:
    oct_pts.append((cx + dx, cy + dy))
core = pcbnew.SHAPE_POLY_SET(); KEEP.append(core)
core.NewOutline()
for x, y in oct_pts:
    core.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
for ln in ('F.Cu',):
    d = LD[ln]
    S = union(d, 'S')
    print(f'  core outline <-> S copper on {ln}: {mind(core, S)}')
    for (n, sd), p in sorted(d.items()):
        i = pcbnew.SHAPE_POLY_SET(p); KEEP.append(i)
        i.BooleanIntersection(core)
        a = i.Area() / 1e12
        if a > 0.01:
            print(f'    under core on {ln}: {n}[{sd}] {a:.1f} mm2')

print('== THT/SMD pads of the parts that cross the barrier: pad-to-pad gaps P<->S')
for ref in ('U4', 'U5', 'C18', 'C19', 'T1'):
    fp = b.FindFootprintByReference(ref)
    ps = [p for p in fp.Pads() if p.GetNetname()]
    best = (1e9, None)
    for a in ps:
        for c in ps:
            if side_of(a) == 'P' and side_of(c) == 'S':
                sa = a.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE)
                sc = pcbnew.SHAPE_POLY_SET(); KEEP.append(sc)
                c.TransformShapeToPolygon(sc, pcbnew.F_Cu, 0, ERR, pcbnew.ERROR_INSIDE)
                dd = mind(sa, sc)[0]
                if dd < best[0]:
                    best = (dd, (a.GetNumber(), a.GetNetname(), c.GetNumber(), c.GetNetname()))
    print(f'  {ref}: min pad gap P<->S {best}')
    for p in fp.Pads():
        sz = p.GetSize(pcbnew.F_Cu)
        print(f'     pad {p.GetNumber():>3} {p.GetNetname():8s} ({T(p.GetPosition().x)-100:.2f},{T(p.GetPosition().y)-100:.2f}) size {T(sz.x):.2f}x{T(sz.y):.2f} drill {T(p.GetDrillSize().x):.2f} rot {p.GetOrientationDegrees()}')
