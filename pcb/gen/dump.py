"""dump.py board.kicad_pcb out.json: geometry dump (board mm, origin = board top-left) for gen/view.py and
the routing scripts: pads (polygon + net + layers), tracks, vias, filled zones, footprints, rule areas."""
import sys, json
import pcbnew
O = 100.0
T = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
CU = {pcbnew.F_Cu: 'F', pcbnew.In1_Cu: 'I1', pcbnew.In2_Cu: 'I2', pcbnew.B_Cu: 'B'}


def poly(ps):
    out = []
    for k in range(ps.OutlineCount()):
        ol = ps.Outline(k)
        out.append([(round(T(ol.CPoint(i).x) - O, 3), round(T(ol.CPoint(i).y) - O, 3)) for i in range(ol.PointCount())])
    return out


D = {'pads': [], 'tracks': [], 'vias': [], 'zones': [], 'fps': [], 'rules': []}
for fp in b.GetFootprints():
    p = fp.GetPosition()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    D['fps'].append(dict(ref=fp.GetReference(), x=T(p.x) - O, y=T(p.y) - O, rot=fp.GetOrientationDegrees(),
                         court=poly(cy) if cy.OutlineCount() else [], locked=fp.IsLocked()))
    for pad in fp.Pads():
        lays = [CU[l] for l in pad.GetLayerSet().CuStack() if l in CU]
        pp = pad.GetPosition()
        e = dict(ref=fp.GetReference(), num=pad.GetNumber(), net=pad.GetNetname(), x=round(T(pp.x) - O, 3),
                 y=round(T(pp.y) - O, 3), layers=lays, tht=pad.HasHole(),
                 poly=poly(pad.GetEffectivePolygon(pcbnew.F_Cu if 'F' in lays else pcbnew.B_Cu)))
        D['pads'].append(e)
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        p = t.GetPosition()
        D['vias'].append(dict(x=round(T(p.x) - O, 3), y=round(T(p.y) - O, 3), d=T(t.GetWidth(pcbnew.F_Cu)),
                              net=t.GetNetname(), locked=t.IsLocked()))
    elif t.GetClass() == 'PCB_TRACK':
        s, e = t.GetStart(), t.GetEnd()
        D['tracks'].append(dict(a=(round(T(s.x) - O, 3), round(T(s.y) - O, 3)), b=(round(T(e.x) - O, 3), round(T(e.y) - O, 3)),
                                w=T(t.GetWidth()), layer=CU.get(t.GetLayer(), '?'), net=t.GetNetname(), locked=t.IsLocked()))
for z in b.Zones():
    if z.GetIsRuleArea():
        D['rules'].append(dict(name=z.GetZoneName(), outline=poly(z.Outline())))
        continue
    for l in z.GetLayerSet().Seq():
        if l not in CU:
            continue
        fpl = z.GetFilledPolysList(l)
        D['zones'].append(dict(net=z.GetNetname(), layer=CU[l], prio=z.GetAssignedPriority(), name=z.GetZoneName(),
                               outline=poly(z.Outline()), fill=poly(fpl) if fpl else []))
json.dump(D, open(sys.argv[2], 'w'))
print('pads', len(D['pads']), 'tracks', len(D['tracks']), 'vias', len(D['vias']), 'zones', len(D['zones']))
