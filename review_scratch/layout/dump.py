"""Dump per-layer, per-net copper polygons + pads + drills + silk/courtyard to JSON for host plotting (reviewer)."""
import sys, json
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
KEEP = [b]
T = pcbnew.ToMM
ERR = pcbnew.FromMM(0.005)
LAY = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'B.Cu': pcbnew.B_Cu}


def ps2list(ps):
    out = []
    for k in range(ps.OutlineCount()):
        rings = []
        ol = ps.Outline(k)
        rings.append([(round(T(ol.CPoint(i).x) - 100, 3), round(T(ol.CPoint(i).y) - 100, 3)) for i in range(ol.PointCount())])
        for h in range(ps.HoleCount(k)):
            hl = ps.Hole(k, h)
            rings.append([(round(T(hl.CPoint(i).x) - 100, 3), round(T(hl.CPoint(i).y) - 100, 3)) for i in range(hl.PointCount())])
        out.append(rings)
    return out


res = {'layers': {}, 'pads': [], 'holes': [], 'fps': [], 'vias': [], 'tracks': []}
for ln, l in LAY.items():
    d = {}
    def get(n):
        if n not in d:
            d[n] = pcbnew.SHAPE_POLY_SET(); KEEP.append(d[n])
        return d[n]
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(l) and p.FlashLayer(l):
                p.TransformShapeToPolygon(get(p.GetNetname()), l, 0, ERR, pcbnew.ERROR_INSIDE)
    for t in b.GetTracks():
        if t.IsOnLayer(l):
            if t.Type() == pcbnew.PCB_VIA_T and not t.FlashLayer(l):
                continue
            t.TransformShapeToPolygon(get(t.GetNetname()), l, 0, ERR, pcbnew.ERROR_INSIDE)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l):
            f = z.GetFilledPolysList(l)
            if f and f.OutlineCount():
                get(z.GetNetname()).BooleanAdd(f)
    res['layers'][ln] = {}
    for n, s in d.items():
        s.Simplify()
        res['layers'][ln][n] = {'area': s.Area() / 1e12, 'polys': ps2list(s)}

for fp in b.GetFootprints():
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False)
    res['fps'].append({'ref': fp.GetReference(), 'val': fp.GetValue(), 'x': T(fp.GetPosition().x) - 100, 'y': T(fp.GetPosition().y) - 100,
                       'rot': fp.GetOrientationDegrees(), 'bb': [T(bb.GetX()) - 100, T(bb.GetY()) - 100, T(bb.GetWidth()), T(bb.GetHeight())],
                       'dnp': fp.IsDNP()})
    for p in fp.Pads():
        sz = p.GetSize(pcbnew.F_Cu)
        res['pads'].append({'ref': fp.GetReference(), 'num': p.GetNumber(), 'net': p.GetNetname(), 'x': T(p.GetPosition().x) - 100,
                            'y': T(p.GetPosition().y) - 100, 'w': T(sz.x), 'h': T(sz.y), 'rot': p.GetOrientationDegrees(),
                            'drill': T(p.GetDrillSize().x), 'attr': int(p.GetAttribute())})
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        res['vias'].append({'net': t.GetNetname(), 'x': T(t.GetPosition().x) - 100, 'y': T(t.GetPosition().y) - 100,
                            'd': T(t.GetWidth(pcbnew.F_Cu)), 'drill': T(t.GetDrillValue())})
    else:
        res['tracks'].append({'net': t.GetNetname(), 'layer': t.GetLayerName(), 'w': T(t.GetWidth()),
                              'a': (T(t.GetStart().x) - 100, T(t.GetStart().y) - 100), 'b': (T(t.GetEnd().x) - 100, T(t.GetEnd().y) - 100),
                              'locked': t.IsLocked()})
json.dump(res, open(sys.argv[2], 'w'))
print('ok', {ln: len(v) for ln, v in res['layers'].items()}, len(res['vias']), len(res['tracks']))
