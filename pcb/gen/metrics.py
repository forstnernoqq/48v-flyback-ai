"""metrics.py: stage-1 layout metrics (hot-loop path lengths / areas, pour areas). kpy gen/metrics.py board"""
import sys, math
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else 'pcb.kicad_pcb')
O = 100.0
fps = {f.GetReference(): f for f in b.GetFootprints()}


def pc(ref, num):
    ps = [p for p in fps[ref].Pads() if p.GetNumber() == num]
    xs = [pcbnew.ToMM(p.GetPosition().x) - O for p in ps]; ys = [pcbnew.ToMM(p.GetPosition().y) - O for p in ps]
    return (sum(xs) / len(xs), sum(ys) / len(ys))


def path(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def show(name, labelled):
    pts = [p for _, p in labelled]
    print(f'{name}: path {path(pts + pts[:1]):.1f} mm, enclosed area {area(pts):.0f} mm2')
    print('   ' + ' -> '.join(f'{l}' for l, _ in labelled))


# primary hot loop through the nearest cap (C37, bottom of the column) and the top cap (C3)
for cap in ('C37', 'C5', 'C3'):
    show(f'hot loop 1 via {cap}', [(f'{cap}.1 VIN', pc(cap, '1')), ('T1.5', pc('T1', '5')), ('T1.2', pc('T1', '2')),
                                   ('Q1.D', pc('Q1', '5')), ('Q1.S', pc('Q1', '2')), ('R7.1', pc('R7', '1')),
                                   ('R7.2', pc('R7', '2')), (f'{cap}.2 PGND', pc(cap, '2'))])
for cap in ('C21', 'C24'):
    show(f'hot loop 2 via {cap}', [('T1.7', pc('T1', '7')), ('D3.A', pc('D3', '1')), ('D3.K', pc('D3', '3')),
                                   (f'{cap}.1 VO1', pc(cap, '1')), (f'{cap}.2 SGND', pc(cap, '2')), ('T1.8', pc('T1', '8'))])
show('clamp loop', [('T1.2 SW', pc('T1', '2')), ('D2.A', pc('D2', '2')), ('D2.K', pc('D2', '1')), ('C10 CLAMP', pc('C10', '2')),
                    ('C10 VIN', pc('C10', '1')), ('T1.5 VIN', pc('T1', '5'))])
print('gate: Q1.G -> R8 -> U1.3 straight track %.1f mm' % path([pc('Q1', '4'), pc('R8', '2'), pc('R8', '1'), pc('U1', '3')]))
print('CS Kelvin: R7.1 -> R9.1 %.1f mm, R9.2 -> U1.5 %.1f mm' % (math.dist(pc('R7', '1'), pc('R9', '1')), math.dist(pc('R9', '2'), pc('U1', '5'))))
print('U1 EP -> R7.2 (PGND) %.1f mm' % math.dist(pc('U1', '13'), pc('R7', '2')))
print('U4.4 COMP -> U1.6 %.1f mm, U5.4 UVLO -> U1.12 %.1f mm' % (math.dist(pc('U4', '4'), pc('U1', '6')), math.dist(pc('U5', '4'), pc('U1', '12'))))
print('R26 (VO1 tap) -> D3.K %.1f mm' % math.dist(pc('R26', '1'), pc('D3', '3')))
# filled pour areas
acc = {}
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for l in z.GetLayerSet().Seq():
        fp = z.GetFilledPolysList(l)
        a = fp.Area() / 1e12 if fp else 0
        k = (z.GetNetname(), b.GetLayerName(l))
        acc[k] = acc.get(k, 0) + a
for k in sorted(acc):
    if k[1] == 'F.Cu' or k[0] in ('SW', 'SEC'):
        print(f'pour {k[0]:8s} {k[1]:6s} {acc[k]:7.1f} mm2')
