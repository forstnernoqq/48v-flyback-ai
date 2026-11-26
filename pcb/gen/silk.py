"""silk.py: stage-2 silkscreen of the 48V_Supply board (re-runnable, after gen/pours.py).

Usage (from pcb/, KiCad closed):  kpy gen/silk.py in.kicad_pcb out.kicad_pcb
User preference: no reference designators on silk (they move to F.Fab, visible there), only connector names,
+/- at the connectors, pin-1 marks (from the footprints), test-point names, the isolation barrier (dashed lines
inside both edges of the 3 mm strip, PRI / SEC, 1500 VAC) and the board name. Every label is placed at the first
candidate position whose box keeps 0.2 mm from other silk, pads (mask openings), holes and the board edge; the
bottom side (no parts) carries the large barrier marking, the board name and the connector labels again.
Also trims the D6 silk where it touched the U1 pin-1 mark (stage-1 DRC warning).
"""
import sys, os, math
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL

MM = pcbnew.FromMM
T = pcbnew.ToMM
O = 100.0
KEEP = []
W, H, G0, G1 = PL.W, PL.H, PL.GAP_X0, PL.GAP_X1
FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS
GC = (G0 + G1) / 2
DASH, SPACE, INSET = 1.2, 0.8, 0.45          # barrier dashes: inside the strip, clear of the T1 pin pads

# (text, layer, size, angle, target centre, search radius): placed at the free spot nearest to the target
LABELS = [
    ('24V IN', FS, 1.2, 0, (80.6, 6.6), 3.0),
    ('+', FS, 1.0, 0, (10.45, 24.4), 1.2),                           # J2.1 VOUT
    ('-', FS, 1.0, 0, (10.45, 28.36), 1.2),                          # J2.2 SGND
    ('48V OUT', FS, 1.0, 90, (11.9, 26.4), 1.5),
    ('VIN', FS, 1.0, 0, (80.2, 44.3), 2.5),                          # TP1
    ('GND', FS, 1.0, 0, (79.4, 50.3), 2.0),                          # TP2 (PGND)
    ('COMP', FS, 1.0, 90, (45.2, 49.4), 1.5),                         # TP3
    ('SS', FS, 1.0, 0, (45.3, 46.0), 2.0),                           # TP4
    ('VOUT', FS, 1.0, 0, (2.75, 42.6), 2.5),                         # TP5
    ('SGND', FS, 1.0, 0, (6.6, 43.6), 2.5),                          # TP6
    ('1500 VAC', FS, 1.0, 90, (GC, 20.4), 1.0),                      # in the strip (under the T1 body)
    ('SEC', FS, 1.0, 0, (30.5, 35.4), 6.0),
    ('PRI', FS, 1.0, 0, (39.0, 35.4), 6.0),
    # bottom side (mirrored): barrier, board name, connectors
    ('ISOLATION 1500 VAC', BS, 1.2, 90, (GC, 20.4), 1.0),
    ('SEC', BS, 1.5, 0, (30.0, 35.6), 3.0),
    ('PRI', BS, 1.5, 0, (39.4, 35.6), 3.0),
    ('48V_Supply rev A', BS, 1.5, 0, (55.0, 41.0), 6.0),
    ('M3 HOLES\nWASHER MAX 7 mm', BS, 1.0, 0, (81.4, 42.6), 5.0),  # Ø13 copper keep-outs (review P1-1)
    ('24V IN', BS, 1.2, 0, (74.55, 6.9), 2.5),
    ('+', BS, 1.2, 0, (77.4, 12.05), 1.2),                           # J1.2 VIN_RAW
    ('-', BS, 1.2, 0, (77.4, 17.05), 1.2),                           # J1.1 PGND
    ('+', BS, 1.2, 0, (8.4, 24.4), 1.2),                             # J2.1 VOUT
    ('-', BS, 1.2, 0, (8.4, 28.36), 1.2),                            # J2.2 SGND
    ('48V OUT', BS, 1.2, 90, (10.6, 26.4), 2.0),
]
MARGIN = 0.15


def P(x, y):
    return pcbnew.VECTOR2I(MM(O + x), MM(O + y))


def bbox(item):
    bb = item.GetBoundingBox()
    return (T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O)


def tbox(t):
    """tight box of a text (stroke geometry, what DRC checks), not the padded GetBoundingBox()."""
    bb = t.GetEffectiveShape().BBox()
    return (T(bb.GetLeft()) - O, T(bb.GetTop()) - O, T(bb.GetRight()) - O, T(bb.GetBottom()) - O)


def hit(a, b, m):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])


class Space:
    """occupied boxes per silk layer: footprint silk, board silk, pads with mask openings, holes, edge."""

    def __init__(self, b):
        self.occ = {FS: [], BS: []}
        for fp in b.GetFootprints():
            for g in list(fp.GraphicalItems()) + [fp.Reference(), fp.Value()]:
                if g.GetLayer() in self.occ and (not hasattr(g, 'IsVisible') or g.IsVisible()):
                    self.occ[g.GetLayer()].append(bbox(g))
            for p in fp.Pads():
                bb = bbox(p)
                if p.HasHole() or p.IsOnLayer(pcbnew.F_Mask):
                    self.occ[FS].append(bb)
                if p.HasHole() or p.IsOnLayer(pcbnew.B_Mask):
                    self.occ[BS].append(bb)
        for d in b.GetDrawings():
            if d.GetLayer() in self.occ:
                self.occ[d.GetLayer()].append(bbox(d))
        # vias are tented and tracks are under the mask: silk may cross them (JLC prints over tented vias)
        for hx, hy in ((3.8, 3.8), (W - 3.8, 3.8), (3.8, H - 3.8), (W - 3.8, H - 3.8)):
            for l in self.occ:
                self.occ[l].append((hx - 1.9, hy - 1.9, hx + 1.9, hy + 1.9))

    def free(self, layer, box, m=MARGIN):
        if box[0] < 0.4 or box[1] < 0.4 or box[2] > W - 0.4 or box[3] > H - 0.4:
            return False
        return not any(hit(box, o, m) for o in self.occ[layer])

    def take(self, layer, box):
        self.occ[layer].append(box)


def make_text(b, s, layer, size, angle, x, y):
    t = pcbnew.PCB_TEXT(b)
    KEEP.append(t)
    t.SetText(s); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(max(0.15, size * 0.15)))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(angle)
    t.SetPosition(P(x, y))
    if layer == BS:
        t.SetMirrored(True)
    return t


def labels(b, sp):
    for s, layer, size, angle, (tx, ty), rad in LABELS:
        cands = sorted((math.hypot(i * 0.2, j * 0.2), tx + i * 0.2, ty + j * 0.2)
                       for i in range(-int(rad / 0.2), int(rad / 0.2) + 1) for j in range(-int(rad / 0.2), int(rad / 0.2) + 1)
                       if math.hypot(i * 0.2, j * 0.2) <= rad)
        t = make_text(b, s, layer, size, angle, tx, ty)
        x0, y0, x1, y1 = tbox(t)
        done = False
        for d, x, y in cands:
            box = (x0 + x - tx, y0 + y - ty, x1 + x - tx, y1 + y - ty)
            if sp.free(layer, box, MARGIN):
                t.SetPosition(P(x, y)); b.Add(t); sp.take(layer, box); done = True
                break
        if not done:
            print('  label does not fit:', s, b.GetLayerName(layer))


def barrier(b, sp):
    n = 0
    for layer in (FS, BS):
        for x in (G0 + INSET, G1 - INSET):
            y = 0.6
            while y + DASH < H - 0.6:
                box = (x - 0.1, y - 0.1, x + 0.1, y + DASH + 0.1)
                if sp.free(layer, box, 0.15):
                    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
                    KEEP.append(s)
                    s.SetStart(P(x, y)); s.SetEnd(P(x, y + DASH)); s.SetLayer(layer); s.SetWidth(MM(0.2))
                    b.Add(s); sp.take(layer, box); n += 1
                y += DASH + SPACE
    print('barrier dashes:', n)


def refs_to_fab(b):
    for fp in b.GetFootprints():
        r = fp.Reference()
        r.SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
        r.SetVisible(True)
        r.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); r.SetTextThickness(MM(0.12))
        r.SetPosition(fp.GetPosition())


def trim_d6(b):
    """D6 cathode-side silk ran into the U1 pin-1 mark: keep the bar, start it 0.3 mm right of the mark."""
    d6 = b.FindFootprintByReference('D6')
    u1 = b.FindFootprintByReference('U1')
    mark = [bbox(g) for g in u1.GraphicalItems() if g.GetLayer() == FS and g.GetShapeStr() == 'Polygon']
    if not mark:
        return
    mx0, my0, mx1, my1 = mark[0]
    for g in d6.GraphicalItems():
        if g.GetLayer() != FS or g.GetShapeStr() != 'Line':
            continue
        s, e = g.GetStart(), g.GetEnd()
        (sx, sy), (ex, ey) = (T(s.x) - O, T(s.y) - O), (T(e.x) - O, T(e.y) - O)
        if abs(sy - ey) < 1e-3 and min(sx, ex) < mx1 + 0.3 and abs(sy - (my0 + my1) / 2) < 0.6:    # horizontal bar
            if sx < ex:
                g.SetStart(P(mx1 + 0.3, sy))
            else:
                g.SetEnd(P(mx1 + 0.3, ey))
        elif abs(sx - ex) < 1e-3 and mx0 - 0.3 < sx < mx1 + 0.3:                                    # left side
            lo = min(sy, ey)
            g.SetStart(P(sx, lo)); g.SetEnd(P(sx, my0 - 0.3))


def clip_silk(b, refs=('J2',), m=0.2):
    """drop footprint silk segments that would print on another part's pad (J2 pin-1 triangle vs C29.2 after the
    review P1-1 moves; J2 pin 1 is also marked '+')."""
    pads = [bbox(p) for fp in b.GetFootprints() if fp.GetReference() not in refs for p in fp.Pads()
            if p.IsOnLayer(pcbnew.F_Mask)]
    for r in refs:
        fp = b.FindFootprintByReference(r)
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == FS and g.GetClass() == 'PCB_SHAPE' and any(hit(bbox(g), q, m) for q in pads):
                g.SetLayer(pcbnew.F_Fab)                  # keep it on the fab drawing (removing crashes SWIG)


def fix_j1_minus(b):
    """the XT30 footprint's '-' rotates with the part (270 deg) and prints as '|': keep it horizontal."""
    j1 = b.FindFootprintByReference('J1')
    for g in j1.GraphicalItems():
        if g.GetLayer() == FS and g.GetClass() == 'PCB_TEXT' and g.GetText().strip() in ('-', '+'):
            g.SetTextAngleDegrees(0)


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    KEEP.append(b)
    for d in list(b.GetDrawings()):                      # re-runnable: drop earlier board silk
        if d.GetLayer() in (FS, BS):
            b.RemoveNative(d)
    refs_to_fab(b)
    trim_d6(b)
    fix_j1_minus(b)
    clip_silk(b)
    sp = Space(b)
    labels(b, sp)
    barrier(b, sp)
    pcbnew.SaveBoard(dst, b)
    print('wrote', dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
