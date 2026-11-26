"""lib_gen.py: writes ../pcb.kicad_sym (KiCad library format 20251024) for the 48V_Supply project.

Symbols:
  power:  PGND, SGND, VIN, VOUT, RAIL12 (global power symbols; net name = value)
  LM51561DSSR        WSON-12 + EP (pin 13 = EP, matches Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65)
  T1_RM10_Flyback    12-pin RM10 coil former, primary 5,6 (dot) - 1,2; secondary 8 (dot) - 7; 3,4,9-12 NC
  D_Schottky_TO277A  pins 1,2 = anode (2 stacked/hidden), 3 = cathode (tab); matches Package_TO_SOT_SMD:TO-277A
  CJ431              SOT-23: 1 = REF, 2 = K, 3 = A (JCET CJ431 datasheet; same as TI TL432 DBZ, NOT TL431 DBZ)
  LTV-817S_2U        LTV-817S split in two units: unit A = LED (1 A, 2 K), unit B = transistor (4 C, 3 E)
Run: python3 lib_gen.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'pcb.kicad_sym')
STOCK = '/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Symbols/x86_64/stable/active/files/symbols'


def font(size=1.27, extra=''):
    return f'(effects (font (size {size} {size})){extra})'


def prop(name, value, x=0, y=0, hide=False, just=''):
    h = ' (hide yes)' if hide else ''
    j = f' (justify {just})' if just else ''
    return (f'\t\t(property "{name}" "{value}" (at {x} {y} 0) (show_name no) (do_not_autoplace no){h} '
            f'{font(1.27, j)})\n')


def pin(etype, num, name, x, y, ang, length=2.54, hide=False, shape='line'):
    h = ' (hide yes)' if hide else ''
    return (f'\t\t\t(pin {etype} {shape} (at {x} {y} {ang}) (length {length}){h} '
            f'(name "{name}" {font()}) (number "{num}" {font()}))\n')


def poly(pts, width=0, fill='none'):
    p = ' '.join(f'(xy {x} {y})' for x, y in pts)
    return f'\t\t\t(polyline (pts {p}) (stroke (width {width}) (type default)) (fill (type {fill})))\n'


def rect(x1, y1, x2, y2, width=0.254, fill='background'):
    return (f'\t\t\t(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width {width}) (type default)) '
            f'(fill (type {fill})))\n')


def arc(s, m, e, width=0):
    return (f'\t\t\t(arc (start {s[0]} {s[1]}) (mid {m[0]} {m[1]}) (end {e[0]} {e[1]}) '
            f'(stroke (width {width}) (type default)) (fill (type none)))\n')


def circle(x, y, r, fill='outline', width=0):
    return (f'\t\t\t(circle (center {x} {y}) (radius {r}) (stroke (width {width}) (type default)) '
            f'(fill (type {fill})))\n')


def text(s, x, y, size=1.27):
    return f'\t\t\t(text "{s}" (at {x} {y} 0) {font(size)})\n'


def symbol(name, props, units, power=False, pin_names_hide=False, pin_numbers_hide=False, offset=0.508,
           in_bom=True, on_board=True):
    """units: list of (unit, body) with unit 0 = common graphics; body = string of graphic+pin items."""
    s = f'\t(symbol "{name}"\n'
    if power:
        s += '\t\t(power global)\n'
    if pin_numbers_hide:
        s += '\t\t(pin_numbers (hide yes))\n'
    s += f'\t\t(pin_names (offset {offset}){" (hide yes)" if pin_names_hide else ""})\n'
    s += (f'\t\t(exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board {"yes" if on_board else "no"}) '
          f'(in_pos_files yes) (duplicate_pin_numbers_are_jumpers no)\n')
    s += ''.join(props)
    for u, body in units:
        s += f'\t\t(symbol "{name}_{u}_1"\n{body}\t\t)\n'
    s += '\t\t(embedded_fonts no)\n\t)\n'
    return s


def std_props(ref, value, fp='', ds='', desc='', kw='', ref_at=(0, 0), val_at=(0, 0), ref_just='', val_just=''):
    return [prop('Reference', ref, *ref_at, just=ref_just), prop('Value', value, *val_at, just=val_just),
            prop('Footprint', fp, hide=True), prop('Datasheet', ds, hide=True), prop('Description', desc, hide=True),
            prop('ki_keywords', kw, hide=True)]


# ------------------------------------------------------------------ power symbols
def pwr_gnd(name, style):
    """Ground-type symbol pointing down. style 'pgnd' (filled bars) or 'sgnd' (open triangle)."""
    if style == 'pgnd':
        g = (poly([(0, 0), (0, -1.27)]) + poly([(-1.905, -1.27), (1.905, -1.27)], 0.254) +
             poly([(-1.143, -1.905), (1.143, -1.905)], 0.254) + poly([(-0.381, -2.54), (0.381, -2.54)], 0.254))
    else:
        g = poly([(0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27)])
    props = std_props('#PWR', name, desc=f'Power symbol: global net {name}', kw='global power',
                      ref_at=(0, -6.35), val_at=(0, -4.064))
    props[0] = prop('Reference', '#PWR', 0, -6.35, hide=True)
    return symbol(name, props, [(0, g), (1, pin('power_in', '1', '', 0, 0, 270, 0))], power=True,
                  pin_names_hide=True, pin_numbers_hide=True, offset=0)


def pwr_up(name):
    g = poly([(-0.762, 1.27), (0, 2.54)]) + poly([(0, 2.54), (0.762, 1.27)]) + poly([(0, 0), (0, 2.54)])
    props = std_props('#PWR', name, desc=f'Power symbol: global net {name}', kw='global power',
                      ref_at=(0, -3.81), val_at=(0, 3.556))
    props[0] = prop('Reference', '#PWR', 0, -3.81, hide=True)
    return symbol(name, props, [(0, g), (1, pin('power_in', '1', '', 0, 0, 90, 0))], power=True,
                  pin_names_hide=True, pin_numbers_hide=True, offset=0)


# ------------------------------------------------------------------ LM51561
def lm51561():
    """Pins placed for the drawing: BIAS left; GATE, CS, VCC, COMP, PGOOD right; UVLO, DITHOFF, RT, SS, FB, GND, EP
    on the bottom (parts hang straight down to PGND)."""
    u = 2.54
    b = rect(-11 * u, 6 * u, 11 * u, -7 * u)
    b += pin('power_in', '1', 'BIAS', -12 * u, 2 * u, 0)
    for n, nm, t, y in (('3', 'GATE', 'output', 4), ('5', 'CS', 'input', 2), ('11', 'PGOOD', 'open_collector', 0),
                        ('2', 'VCC', 'power_out', -2), ('6', 'COMP', 'passive', -5)):
        b += pin(t, n, nm, 12 * u, y * u, 180)
    for n, nm, t, x in (('12', 'UVLO/SYNC/EN', 'input', -10), ('7', 'DITHOFF', 'input', -5), ('10', 'RT', 'passive', 0),
                        ('9', 'SS', 'passive', 4), ('8', 'FB', 'input', 6), ('4', 'GND', 'power_in', 8),
                        ('13', 'EP', 'passive', 10)):
        b += pin(t, n, nm, x * u, -8 * u, 90)
    props = std_props('U', 'LM51561DSSR', 'Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65',
                      'https://www.ti.com/lit/ds/symlink/lm5156.pdf',
                      'LM51561 2.2 MHz wide-VIN non-synchronous boost/SEPIC/flyback controller, hiccup OCP, WSON-12 '
                      '(EP = pad 13)', 'flyback boost controller', ref_at=(-11 * u, 8 * u), val_at=(-11 * u, 7 * u),
                      ref_just='left', val_just='left')
    props.append(prop('ki_fp_filters', 'WSON*12*1EP*3x2mm*', hide=True))
    return symbol('LM51561DSSR', props, [(1, b)])


# ------------------------------------------------------------------ T1
def t1():
    b = rect(-10.16, 10.16, 10.16, -10.16, 0.254, 'background')
    # primary: pins 6,5 -> top of coil, 2,1 -> bottom of coil (coil at x=-5.08, bulging right)
    b += poly([(-10.16, 7.62), (-5.08, 7.62), (-5.08, 5.08)])
    b += poly([(-10.16, 5.08), (-5.08, 5.08)])
    b += poly([(-10.16, -5.08), (-5.08, -5.08)])
    b += poly([(-5.08, -5.08), (-5.08, -7.62), (-10.16, -7.62)])
    for i in range(4):
        y0 = 5.08 - 2.54 * i
        b += arc((-5.08, y0), (-3.81, y0 - 1.27), (-5.08, y0 - 2.54))
    # secondary: coil top (dot) -> pin 8, coil bottom -> pin 7 (coil at x=+5.08, bulging left); pin 12 is NC
    b += poly([(5.08, 5.08), (7.62, 5.08), (7.62, -5.08), (10.16, -5.08)])
    b += poly([(5.08, -5.08), (5.08, -7.62), (10.16, -7.62)])
    for i in range(4):
        y0 = 5.08 - 2.54 * i
        b += arc((5.08, y0), (3.81, y0 - 1.27), (5.08, y0 - 2.54))
    # core (gapped: dashed look by two short gaps)
    for x in (-0.762, 0.762):
        b += poly([(x, 6.35), (x, 0.635)], 0.254) + poly([(x, -0.635), (x, -6.35)], 0.254)
    # phase dots: VIN end of primary, SGND end (pin 8) of secondary
    b += circle(-6.35, 4.445, 0.381, 'outline')
    b += circle(6.35, 4.445, 0.381, 'outline')
    b += text('PRI', -6.35, -9.0, 1.0) + text('SEC', 6.35, -9.0, 1.0)
    # pins (physical row order): left 6,5,4,3,2,1 ; right 12,11,10,9,8,7
    for n, y in (('6', 7.62), ('5', 5.08), ('4', 2.54), ('3', -2.54), ('2', -5.08), ('1', -7.62)):
        nm = {'6': 'VIN', '5': 'VIN', '2': 'SW', '1': 'SW'}.get(n, 'NC')
        b += pin('passive', n, nm, -12.7, y, 0)
    for n, y in (('12', 7.62), ('11', 5.08), ('10', 2.54), ('9', -2.54), ('8', -5.08), ('7', -7.62)):
        nm = {'8': 'SGND', '7': 'SEC'}.get(n, 'NC')
        b += pin('passive', n, nm, 12.7, y, 180)
    props = std_props('T', 'RM10 Np6/Ns12', 'pcb:TDK_RM10_B65814C1512T001', '',
                      'Flyback transformer, TDK RM10 N87 AL250 on B65814C1512T001 12-pin former; '
                      'primary 5,6 (dot) to 1,2; secondary 8 (dot) to 7; pins 3,4,9-12 not connected; '
                      'clamp tabs = footprint pads MP (no net, no symbol pin)',
                      'transformer flyback RM10', ref_at=(-10.16, 11.43), val_at=(-10.16, -12.065),
                      ref_just='left', val_just='left')
    return symbol('T1_RM10_Flyback', props, [(1, b)], pin_names_hide=True, offset=0.254)


# ------------------------------------------------------------------ TO-277A Schottky
def d_to277a():
    b = (poly([(1.27, 1.27), (1.27, -1.27), (-1.27, 0), (1.27, 1.27)], 0.254, 'none') +
         poly([(-1.905, 0.635), (-1.905, 1.27), (-1.27, 1.27), (-1.27, -1.27), (-0.635, -1.27), (-0.635, -0.635)],
              0.254) + poly([(1.27, 0), (-1.27, 0)]))
    b += pin('passive', '3', 'K', -3.81, 0, 0)
    b += pin('passive', '1', 'A', 3.81, 0, 180)
    b += pin('passive', '2', 'A', 3.81, 0, 180, hide=True)
    props = std_props('D', 'V10P20', 'Package_TO_SOT_SMD:TO-277A', 'https://www.vishay.com/docs/89049/v10p20.pdf',
                      'Schottky rectifier, TO-277A (SMPC): pins 1 and 2 = anode, tab (pad 3) = cathode',
                      'diode schottky TO-277A', ref_at=(0, 2.54), val_at=(0, -2.54))
    props.append(prop('ki_fp_filters', 'TO?277*', hide=True))
    return symbol('D_Schottky_TO277A', props, [(1, b)], pin_names_hide=True, pin_numbers_hide=True, offset=1.016)


# ------------------------------------------------------------------ split opto
def opto2():
    u1 = rect(-5.08, 3.81, 0, -3.81)
    u1 += poly([(-5.08, 2.54), (-2.54, 2.54), (-2.54, -0.762)])
    u1 += poly([(-3.175, -0.635), (-1.905, -0.635)], 0.254)
    u1 += poly([(-2.54, -0.635), (-2.54, -2.54), (-5.08, -2.54)])
    u1 += poly([(-2.54, -0.635), (-3.175, 0.635), (-1.905, 0.635), (-2.54, -0.635)], 0.254)
    u1 += poly([(-1.524, 0.508), (-0.254, 0.508), (-0.635, 0.381), (-0.635, 0.635), (-0.254, 0.508)])
    u1 += poly([(-1.524, -0.508), (-0.254, -0.508), (-0.635, -0.635), (-0.635, -0.381), (-0.254, -0.508)])
    u1 += pin('passive', '1', 'A', -7.62, 2.54, 0)
    u1 += pin('passive', '2', 'K', -7.62, -2.54, 0)
    u2 = rect(0, 3.81, 5.08, -3.81)
    u2 += poly([(0.508, 0.508), (1.778, 0.508), (1.397, 0.381), (1.397, 0.635), (1.778, 0.508)])
    u2 += poly([(0.508, -0.508), (1.778, -0.508), (1.397, -0.635), (1.397, -0.381), (1.778, -0.508)])
    u2 += poly([(2.54, 1.905), (2.54, -1.905)], 0.508)
    u2 += poly([(2.54, 0.635), (4.445, 2.54)])
    u2 += poly([(3.048, -1.651), (3.556, -1.143), (4.064, -2.159), (3.048, -1.651)], 0, 'outline')
    u2 += poly([(4.445, 2.54), (5.08, 2.54)])
    u2 += poly([(4.445, -2.54), (2.54, -0.635)])
    u2 += poly([(4.445, -2.54), (5.08, -2.54)])
    u2 += pin('passive', '4', 'C', 7.62, 2.54, 180)
    u2 += pin('passive', '3', 'E', 7.62, -2.54, 180)
    props = std_props('U', 'LTV-817S', 'Package_DIP:SMDIP-4_W9.53mm',
                      'https://optoelectronics.liteon.com/upload/download/DS-70-96-0016/LTV-8X7%20series.pdf',
                      'Optocoupler 5 kV, SMDIP-4, drawn in two units: A = LED (secondary side), '
                      'B = transistor (primary side)', 'opto optocoupler isolation', ref_at=(-2.54, 5.08),
                      val_at=(-2.54, -5.08))
    props.append(prop('ki_fp_filters', 'SMDIP*W9.53mm*', hide=True))
    props.append('\t\t(property "ki_locked" "" (at 0 0 0) (show_name no) (do_not_autoplace no) (hide yes) '
                 '(effects (font (size 1.27 1.27))))\n')
    return symbol('LTV-817S_2U', props, [(1, u1), (2, u2)], pin_names_hide=True, pin_numbers_hide=False,
                  offset=1.016)


# ------------------------------------------------------------------ CJ431 (copy TL432DBZ graphics)
def cj431():
    t = open(f'{STOCK}/Reference_Voltage.kicad_sym', encoding='utf-8').read()
    m = re.search(r'\n\t\(symbol "TL432DBZ"\s', t)
    i = m.start() + 1; d = 0; j = i; ins = False
    while True:
        c = t[j]
        if c == '"' and t[j - 1] != '\\':
            ins = not ins
        elif not ins:
            if c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
        j += 1
    s = t[i:j + 1]
    assert '(extends' not in s, 'TL432DBZ extends another symbol; resolve first'
    s = s.replace('"TL432DBZ', '"CJ431')
    s = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "CJ431"', s)
    s = re.sub(r'\(property "Datasheet" "[^"]*"', '(property "Datasheet" "https://www.lcsc.com/datasheet/C3113.pdf"', s)
    s = re.sub(r'\(property "Description" "[^"]*"',
               '(property "Description" "JCET CJ431 shunt reference SOT-23: pin 1 REF, pin 2 K, pin 3 A '
               '(TL432 pin order)"', s)
    return s + '\n'


def main():
    body = ''.join([pwr_gnd('PGND', 'pgnd'), pwr_gnd('SGND', 'sgnd'), pwr_up('VIN'), pwr_up('VOUT'),
                    pwr_up('RAIL12'), lm51561(), t1(), d_to277a(), opto2(), cj431()])
    txt = ('(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "kicad_symbol_editor")\n'
           '\t(generator_version "10.0")\n' + body + ')\n')
    open(OUT, 'w', encoding='utf-8').write(txt)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
