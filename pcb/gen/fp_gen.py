"""fp_gen.py: writes the project footprints into ../pcb.pretty/

TDK_RM10_B65814C1512T001  T1 coil former (TDK B65814C1512T001, "hole arrangement, view in mounting direction",
                          research/ds_lp/img/rm10_pow_holes-06.png, taken as TOP view). Origin = core centre.
                          Pins 1-6 at x=+13.97, pin 1 at y=+10.16 ... pin 6 at y=-10.16 (pitch 3.81/3.81/5.08/3.81/3.81);
                          pins 7-12 at x=-13.97, pin 7 at y=-10.16 ... pin 12 at y=+10.16.
                          Drill 1.6 (TDK: 1.6 +0.15 for the 0.8 mm square pins), pad 2.6 (pin 1 square).
                          Clamp tabs: pads "MP" at (0, +-13.97), drill 1.4 (TDK: 1.3 +0.1), pad 2.2, no net.
Fuse_JDT_JFC2410          JDT JFC2410 (2410 / 6125) fuse: recommended land 2.5 x 3.0 mm pads, 3.0 mm gap (8.0 overall).
Run: python3 fp_gen.py
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'pcb.pretty')
NS = uuid.UUID('0b4c2a0e-48a5-4c1e-9a77-7d2f5b9e4a10')


def uid(*k):
    return str(uuid.uuid5(NS, '/'.join(map(str, k))))


def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


class FP:
    def __init__(self, name, descr, tags, attr):
        self.name, self.items = name, []
        self.head = (f'(footprint "{name}"\n\t(version 20260206)\n\t(generator "pcb_fp_gen")\n\t(layer "F.Cu")\n'
                     f'\t(descr "{descr}")\n\t(tags "{tags}")\n')
        self.attr = attr
        self.n = 0

    def _u(self):
        self.n += 1
        return uid(self.name, self.n)

    def prop(self, name, value, x, y, layer, hide=False, size=1.0):
        h = '\n\t\t(hide yes)' if hide else ''
        self.items.append(f'\t(property "{name}" "{value}"\n\t\t(at {fmt(x)} {fmt(y)} 0)\n\t\t(layer "{layer}"){h}\n'
                          f'\t\t(uuid "{self._u()}")\n\t\t(effects (font (size {size} {size}) (thickness 0.15)))\n\t)\n')

    def text(self, s, x, y, layer, size=1.0):
        self.items.append(f'\t(fp_text user "{s}"\n\t\t(at {fmt(x)} {fmt(y)} 0)\n\t\t(layer "{layer}")\n'
                          f'\t\t(uuid "{self._u()}")\n\t\t(effects (font (size {size} {size}) (thickness 0.15)))\n\t)\n')

    def line(self, x1, y1, x2, y2, layer, w=0.12):
        self.items.append(f'\t(fp_line\n\t\t(start {fmt(x1)} {fmt(y1)})\n\t\t(end {fmt(x2)} {fmt(y2)})\n'
                          f'\t\t(stroke (width {w}) (type solid))\n\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)\n')

    def rect(self, x1, y1, x2, y2, layer, w=0.1):
        self.items.append(f'\t(fp_rect\n\t\t(start {fmt(x1)} {fmt(y1)})\n\t\t(end {fmt(x2)} {fmt(y2)})\n'
                          f'\t\t(stroke (width {w}) (type solid))\n\t\t(fill no)\n\t\t(layer "{layer}")\n'
                          f'\t\t(uuid "{self._u()}")\n\t)\n')

    def circle(self, x, y, r, layer, w=0.12, fill=False):
        self.items.append(f'\t(fp_circle\n\t\t(center {fmt(x)} {fmt(y)})\n\t\t(end {fmt(x + r)} {fmt(y)})\n'
                          f'\t\t(stroke (width {w}) (type solid))\n\t\t(fill {"yes" if fill else "no"})\n'
                          f'\t\t(layer "{layer}")\n\t\t(uuid "{self._u()}")\n\t)\n')

    def tht(self, num, x, y, size, drill, shape='circle'):
        self.items.append(f'\t(pad "{num}" thru_hole {shape}\n\t\t(at {fmt(x)} {fmt(y)})\n\t\t(size {size} {size})\n'
                          f'\t\t(drill {drill})\n\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers no)\n'
                          f'\t\t(uuid "{self._u()}")\n\t)\n')

    def smd(self, num, x, y, w, h):
        self.items.append(f'\t(pad "{num}" smd rect\n\t\t(at {fmt(x)} {fmt(y)})\n\t\t(size {fmt(w)} {fmt(h)})\n'
                          f'\t\t(layers "F.Cu" "F.Paste" "F.Mask")\n\t\t(uuid "{self._u()}")\n\t)\n')

    def write(self):
        s = self.head + ''.join(i for i in self.items if i.startswith('\t(property'))
        s += f'\t(attr {self.attr})\n\t(duplicate_pad_numbers_are_jumpers no)\n'
        s += ''.join(i for i in self.items if not i.startswith('\t(property'))
        s += '\t(embedded_fonts no)\n)\n'
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, self.name + '.kicad_mod'), 'w', encoding='utf-8').write(s)
        print('wrote', self.name)


def rm10():
    f = FP('TDK_RM10_B65814C1512T001',
           'TDK EPCOS RM10 coil former B65814C1512T001 (12 pins, power version) with RM10 core and 2 clamps '
           'B65814B2203X000, top view, pin rows 27.94 mm apart, seated height about 19 mm. '
           'Hole pattern from TDK RM10 data sheet (hole arrangement, view in mounting direction). '
           'Verify with a 1:1 printout against a real former.',
           'transformer RM10 TDK B65814 flyback', 'through_hole')
    f.prop('Reference', 'REF**', 0, -16.6, 'F.SilkS')
    f.prop('Value', 'TDK_RM10_B65814C1512T001', 0, 16.6, 'F.Fab')
    f.prop('Height', '19 mm', 0, 0, 'F.Fab', hide=True)
    ys = [10.16, 6.35, 2.54, -2.54, -6.35, -10.16]
    for i, y in enumerate(ys):                      # pins 1..6, right row
        f.tht(str(i + 1), 13.97, y, 2.6, 1.6, 'rect' if i == 0 else 'circle')
    for i, y in enumerate(reversed(ys)):            # pins 7..12, left row (7 at -10.16)
        f.tht(str(7 + i), -13.97, y, 2.6, 1.6)
    f.tht('MP', 0, -13.97, 2.2, 1.4)
    f.tht('MP', 0, 13.97, 2.2, 1.4)
    # fab: 33 (X) x 28.5 (Y) body, pin-1 chamfer
    bx, by = 16.5, 14.25
    c = 1.5
    pts = [(-bx, -by), (bx, -by), (bx, by - c), (bx - c, by), (-bx, by), (-bx, -by)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        f.line(x1, y1, x2, y2, 'F.Fab', 0.1)
    # RM10 core outline (review P2-2): the dashed outline of TDK's hole-pattern drawing (FRM0225-T-E), measured on
    # the 2.54 grid: +-14.26 along the clamp axis, widest +-10.07 at y +-7.0, waist +-6.82 for |y| <= 3.15. The core is primary by design; its edge is 2.6 mm from
    # the secondary pin pads (accepted with TDK insulating washer B65814B2005X000 + Kapton, see LAYOUT_NOTES).
    core = [(-3.0, -14.26), (3.0, -14.26), (10.07, -7.0), (6.82, -3.15), (6.82, 3.15), (10.07, 7.0), (3.0, 14.26),
            (-3.0, 14.26), (-10.07, 7.0), (-6.82, 3.15), (-6.82, -3.15), (-10.07, -7.0), (-3.0, -14.26)]
    for (x1, y1), (x2, y2) in zip(core, core[1:]):
        f.line(x1, y1, x2, y2, 'F.Fab', 0.1)
    f.text('RM10 core', 0, -11.0, 'F.Fab', 0.8)
    f.text('${REFERENCE}', 0, -4, 'F.Fab')
    f.text('H 19 mm (former + core + clamps)', 0, 4, 'F.Fab', 0.8)
    f.text('PRI 1-6', 9, 0, 'F.Fab', 0.8)
    f.text('SEC 7-12', -9, 0, 'F.Fab', 0.8)
    # silk: outline 0.11 outside fab, gaps at the clamp pads
    sx, sy = bx + 0.11, by + 0.11
    gap = 1.1 + 0.2 + 0.06
    for yy in (-sy, sy):
        f.line(-sx, yy, -gap, yy, 'F.SilkS')
        f.line(gap, yy, sx, yy, 'F.SilkS')
    f.line(-sx, -sy, -sx, sy, 'F.SilkS')
    f.line(sx, -sy, sx, sy, 'F.SilkS')
    # pin-1 mark: dot outside the body next to pin 1
    f.circle(sx + 0.75, 10.16, 0.25, 'F.SilkS', 0.2, True)
    # courtyard: body plus clamp pads, +0.25
    cx, cy = round(bx + 0.25 + 0.75 + 0.3, 2), round(13.97 + 1.1 + 0.25, 2)
    f.rect(-cx, -cy, cx, cy, 'F.CrtYd', 0.05)
    f.write()


def fuse2410():
    f = FP('Fuse_JDT_JFC2410', 'JDT JFC2410 time-lag fuse, 2410 (6.1 x 2.5 mm), recommended land 2.5 x 3.0 mm, '
                               '3.0 mm gap (JDT datasheet rev 01/17/22)', 'fuse 2410 6125 JFC2410', 'smd')
    f.prop('Reference', 'REF**', 0, -2.6, 'F.SilkS')
    f.prop('Value', 'Fuse_JDT_JFC2410', 0, 2.6, 'F.Fab')
    f.smd('1', -2.75, 0, 2.5, 3.0)
    f.smd('2', 2.75, 0, 2.5, 3.0)
    f.rect(-3.05, -1.25, 3.05, 1.25, 'F.Fab', 0.1)
    f.line(-1.3, -1.36, 1.3, -1.36, 'F.SilkS')
    f.line(-1.3, 1.36, 1.3, 1.36, 'F.SilkS')
    f.rect(-4.25, -1.75, 4.25, 1.75, 'F.CrtYd', 0.05)
    f.text('${REFERENCE}', 0, 0, 'F.Fab', 0.8)
    f.write()


if __name__ == '__main__':
    rm10()
    fuse2410()
