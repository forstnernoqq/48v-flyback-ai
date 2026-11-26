"""netclasses.py: write pcb.kicad_pro (design rules + net classes) from the schematic netlist. Re-runnable.

Usage (host python3, from pcb/):  python3 gen/netclasses.py scratch/l1/pcb.xml
Classification:
  * side of every pin: by the symbol's sheet (power/ctrl = primary, sec/fb = secondary), with the barrier parts
    split per pin (T1 7-12, U4/U5 1-2, C18/C19 2 = secondary);
  * a net whose pins are on both sides is an ERROR (isolation broken in the schematic);
  * power class by PLAN net name (P_PWR / S_PWR lists), everything else = P_SIG / S_SIG by side.
Patterns are the exact net names (as KiCad names them on the board); every net must land in a class, otherwise
the script prints ERROR and exits 1. Prints the net -> class table.
"""
import json, os, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
PRO = os.path.join(PCB, 'pcb.kicad_pro')

P_PWR = {'VIN_RAW', 'VIN_F', 'VIN_P', 'VIN', 'SW', 'CLAMP', 'CSP'}
S_PWR = {'SEC', 'SNB_S', 'VO1', 'VOUT'}
# grounds: own classes (stage 2): wide tracks/vias like *_PWR, but 0.2 mm clearance (0.3 to every signal pad made the
# U1 / feedback cells unroutable and buys nothing on a ground net). Isolation rules match 'P_*' / 'S_*', so they apply.
P_GND = {'PGND'}
S_GND = {'SGND'}
SEC_SHEETS = {'sec.kicad_sch', 'fb.kicad_sch'}
PRI_SHEETS = {'power.kicad_sch', 'ctrl.kicad_sch'}
SPLIT = {'T1': {'7', '8', '9', '10', '11', '12'}, 'U4': {'1', '2'}, 'U5': {'1', '2'}, 'C18': {'2'}, 'C19': {'2'}}

CLASSES = {  # name: (track, clearance, via_dia, via_drill, colour)
    'Default': (0.15, 0.2, 0.45, 0.2, 'rgba(0, 0, 0, 0.000)'),     # only no-net items (T1 clamp tabs, holes)
    'P_PWR': (1.0, 0.3, 0.6, 0.3, 'rgba(208, 64, 0, 0.700)'),
    'P_SIG': (0.2, 0.2, 0.45, 0.2, 'rgba(240, 160, 80, 0.700)'),
    'S_PWR': (1.0, 0.3, 0.6, 0.3, 'rgba(0, 128, 0, 0.700)'),
    'S_SIG': (0.2, 0.2, 0.45, 0.2, 'rgba(100, 190, 100, 0.700)'),
    'P_GND': (1.0, 0.2, 0.6, 0.3, 'rgba(120, 60, 0, 0.700)'),
    'S_GND': (1.0, 0.2, 0.6, 0.3, 'rgba(0, 90, 60, 0.700)'),
}


def base(name):
    return name.rsplit('/', 1)[-1]


def classify(xml_path):
    root = ET.parse(xml_path).getroot()
    sheet = {}
    for c in root.find('components'):
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        sheet[c.get('ref')] = props.get('Sheetfile', '')
    table, errors = {}, []
    for n in root.find('nets'):
        name = n.get('name')
        sides = set()
        for node in n.findall('node'):
            ref, pin = node.get('ref'), node.get('pin')
            if ref in SPLIT:
                sides.add('S' if pin in SPLIT[ref] else 'P')
            elif sheet.get(ref) in SEC_SHEETS:
                sides.add('S')
            elif sheet.get(ref) in PRI_SHEETS:
                sides.add('P')
            else:
                errors.append(f'{name}: pin {ref}.{pin} on unknown sheet {sheet.get(ref)}')
        if len(sides) != 1:
            errors.append(f'{name}: pins on sides {sides} -> isolation error / unclassified')
            continue
        side = sides.pop()
        b = base(name)
        if b in P_GND:
            cls = 'P_GND'
        elif b in S_GND:
            cls = 'S_GND'
        elif b in P_PWR:
            cls = 'P_PWR'
        elif b in S_PWR:
            cls = 'S_PWR'
        else:
            cls = side + '_SIG'
        if (b in P_PWR | P_GND and side != 'P') or (b in S_PWR | S_GND and side != 'S'):
            errors.append(f'{name}: power-name side mismatch ({side})')
        table[name] = cls
    return table, errors


def write_pro(table):
    tmpl = os.path.join(HERE, 'kicad_pro_template.json')
    d = json.load(open(PRO if os.path.getsize(PRO) > 200 else tmpl))
    ds = d['board']['design_settings']
    ds['rules'].update({
        'min_clearance': 0.09, 'min_connection': 0.0, 'min_copper_edge_clearance': 0.3,
        'min_hole_clearance': 0.2, 'min_hole_to_hole': 0.25, 'min_through_hole_diameter': 0.2,
        'min_track_width': 0.1, 'min_via_annular_width': 0.125, 'min_via_diameter': 0.45,
        'min_silk_clearance': 0.15, 'min_text_height': 1.0, 'min_text_thickness': 0.15,
        'solder_mask_to_copper_clearance': 0.0, 'min_microvia_diameter': 0.2, 'min_microvia_drill': 0.1,
    })
    ds['track_widths'] = [0.0, 0.15, 0.2, 0.3, 0.5, 1.0, 1.5, 2.0]
    ds['via_dimensions'] = [{'diameter': 0.0, 'drill': 0.0}, {'diameter': 0.45, 'drill': 0.2},
                            {'diameter': 0.6, 'drill': 0.3}]
    dfl = ds['defaults']
    dfl.update({'silk_text_size_h': 1.0, 'silk_text_size_v': 1.0, 'silk_text_thickness': 0.15,
                'silk_line_width': 0.15})
    cls_list = []
    for name, (tw, cl, vd, vdr, col) in CLASSES.items():
        cls_list.append({
            'bus_width': 12, 'clearance': cl, 'diff_pair_gap': 0.25, 'diff_pair_via_gap': 0.25,
            'diff_pair_width': 0.2, 'line_style': 0, 'microvia_diameter': 0.3, 'microvia_drill': 0.1,
            'name': name, 'pcb_color': col, 'priority': 2147483647 if name == 'Default' else len(cls_list),
            'schematic_color': 'rgba(0, 0, 0, 0.000)', 'track_width': tw, 'tuning_profile': '',
            'via_diameter': vd, 'via_drill': vdr, 'wire_width': 6})
    ns = d['net_settings']
    ns['classes'] = cls_list
    ns['netclass_assignments'] = {}
    ns['netclass_patterns'] = [{'netclass': c, 'pattern': n} for n, c in sorted(table.items(), key=lambda t: (t[1], t[0]))]
    d.setdefault('meta', {})['filename'] = 'pcb.kicad_pro'
    json.dump(d, open(PRO, 'w'), indent=2)


if __name__ == '__main__':
    table, errors = classify(sys.argv[1])
    for cls in ('P_PWR', 'P_GND', 'P_SIG', 'S_PWR', 'S_GND', 'S_SIG'):
        print(f'{cls:6s}', ' '.join(sorted(n for n, c in table.items() if c == cls)))
    for e in errors:
        print('ERROR', e)
    if errors:
        sys.exit(1)
    write_pro(table)
    print(f'wrote {PRO}: {len(table)} nets classified, 0 in Default')
