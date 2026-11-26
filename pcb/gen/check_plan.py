"""check_plan.py: export KiCad's netlist of ../pcb.kicad_sch and check it against PLAN.md section 6
(transcribed below, with the design-review changes 1-12 of 2026-11-25), independent of sch_gen.py.

Checks:
 1. every PLAN pin (ref.pin) is on the PLAN net; pins of one PLAN net are on one KiCad net; that KiCad net carries no
    pins the PLAN does not list (partition equality); every net carries exactly its PLAN name (no sheet path, no Net-(...));
 2. listed NC pins are not connected to anything;
 3. PGND and SGND are different nets;
 4. isolation: every net is classified primary or secondary (PLAN lists); no part except T1, U4, U5, C18, C19 has
    pins on both sides, and those five cross exactly as intended.
Run: python3 check_plan.py   (exit 0 = all good)
"""
import os, sys, subprocess, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
KCLI = os.path.join(os.environ.get('KICAD_SCRIPTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'kicad', 'scripts')), 'kcli')
SCRATCH = os.path.join(PCB, 'scratch')

# ---------------------------------------------------------------- PLAN section 6 (+ review changes)
# pin numbers: R/C/L/F two-terminal = unordered pair; diodes 1 = K, 2 = A (D3: 1,2 = A, 3 = K; D10: 1 A1, 2 K2, 3 COM)
# MOSFETs: 1-3 S, 4 G, 5(-8) D; BJTs 1 B, 2 E, 3 C; optos 1 A, 2 K, 3 E, 4 C; CJ431 1 REF, 2 K, 3 A; U1 per datasheet.
PAIRS = [  # (ref, netA, netB) for unpolarised two-terminal parts
    ('F1', 'VIN_RAW', 'VIN_F'), ('R1', 'Q2_G', 'PGND'), ('C2', 'VIN_P', 'PGND'), ('L1', 'VIN_P', 'VIN'),
    *[(c, 'VIN', 'PGND') for c in ('C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C37', 'C9')],
    ('R7', 'CSP', 'PGND'), ('R8', 'GATE', 'GATE_Q'), ('R9', 'CSP', 'CS'), ('C12', 'CS', 'PGND'),
    ('C10', 'CLAMP', 'VIN'), *[(r, 'CLAMP', 'VIN') for r in ('R2', 'R3', 'R4', 'R5')],
    ('R6', 'SW', 'SNB_P'), ('C11', 'SNB_P', 'PGND'),
    ('R10', 'VIN', 'BIAS'), ('C13', 'BIAS', 'PGND'), ('C14', 'VCC', 'PGND'), ('R11', 'DITH', 'PGND'),
    ('R12', 'DITH', 'VCC'), ('C15', 'SS', 'PGND'), ('R13', 'RT', 'PGND'), ('R14', 'VIN', 'UVLO'),
    ('R15', 'UVLO', 'PGND'), ('C16', 'UVLO', 'PGND'), ('R16', 'VCC', 'COMP'), ('C17', 'COMP', 'PGND'),
    ('R17', 'OVP_Z', 'Q4_B'), ('R18', 'Q4_B', 'PGND'), ('C36', 'Q4_B', 'PGND'),
    ('C18', 'VIN', 'SGND'), ('C19', 'PGND', 'SGND'),
    ('R19', 'SEC', 'SNB_S'), ('R20', 'SEC', 'SNB_S'), ('C20', 'SNB_S', 'VO1'),
    *[(c, 'VO1', 'SGND') for c in ('C21', 'C22', 'C23', 'C24')], ('L2', 'VO1', 'VOUT'),
    ('C27', 'VOUT', 'SGND'), ('C28', 'VOUT', 'SGND'), ('C30', 'VOUT', 'SGND'), ('R21', 'VOUT', 'LED_A'),
    ('R22', 'VOUT', 'RAILM'), ('R23', 'RAILM', 'RAIL12'), ('C31', 'RAIL12', 'SGND'), ('R24', 'RAIL12', 'LEDA'),
    ('R25', 'LEDA', 'FB_K'), ('R26', 'VO1', 'FB_REF'), ('R27', 'FB_REF', 'SGND'), ('R28', 'FB_K', 'FB_CZ'),
    ('C32', 'FB_CZ', 'FB_REF'), ('C33', 'FB_K', 'FB_REF'), ('R29', 'RAIL12', 'SS2'), ('C34', 'SS2', 'SGND'),
    ('R30', 'VOUT', 'OVP_REF'), ('R31', 'OVP_REF', 'SGND'), ('C35', 'OVP_REF', 'SGND'), ('R32', 'RAIL12', 'OVPA'),
    ('R33', 'OVPA', 'OVP_K'), ('R34', 'Q5_B', 'OVP_K'), ('R35', 'Q5_C', 'OVP_REF'),
]
PINS = {  # ref.pin -> net (polarised / multi-pin parts)
    'J1.2': 'VIN_RAW', 'J1.1': 'PGND',   # XT30PW-M footprint: pad 2 = '+', pad 1 = '-'
    'Q2.5': 'VIN_F', 'Q2.6': 'VIN_F', 'Q2.7': 'VIN_F', 'Q2.8': 'VIN_F', 'Q2.1': 'VIN_P', 'Q2.2': 'VIN_P',
    'Q2.3': 'VIN_P', 'Q2.4': 'Q2_G',
    'D4.1': 'VIN_P', 'D4.2': 'Q2_G', 'D1.1': 'VIN_P', 'D1.2': 'PGND', 'C1.1': 'VIN', 'C1.2': 'PGND',
    'T1.5': 'VIN', 'T1.6': 'VIN', 'T1.1': 'SW', 'T1.2': 'SW', 'T1.7': 'SEC', 'T1.8': 'SGND',
    'Q1.5': 'SW', 'Q1.1': 'CSP', 'Q1.2': 'CSP', 'Q1.3': 'CSP', 'Q1.4': 'GATE_Q',
    'D6.2': 'GATE_Q', 'D6.1': 'GATE', 'D2.2': 'SW', 'D2.1': 'CLAMP', 'D11.1': 'CLAMP', 'D11.2': 'VIN',
    'U1.1': 'BIAS', 'U1.2': 'VCC', 'U1.3': 'GATE', 'U1.4': 'PGND', 'U1.5': 'CS', 'U1.6': 'COMP', 'U1.7': 'DITH',
    'U1.8': 'PGND', 'U1.9': 'SS', 'U1.10': 'RT', 'U1.12': 'UVLO', 'U1.13': 'PGND',
    'Q3.2': 'COMP', 'Q3.1': 'SS', 'Q3.3': 'PGND',
    'U4.4': 'COMP', 'U4.3': 'PGND', 'U5.4': 'UVLO', 'U5.3': 'PGND',
    'D5.1': 'VIN', 'D5.2': 'OVP_Z', 'Q4.3': 'UVLO', 'Q4.1': 'Q4_B', 'Q4.2': 'PGND',
    'D3.1': 'SEC', 'D3.2': 'SEC', 'D3.3': 'VO1', 'C25.1': 'VO1', 'C25.2': 'SGND', 'C26.1': 'VO1', 'C26.2': 'SGND',
    'C29.1': 'VOUT', 'C29.2': 'SGND', 'D7.1': 'VOUT', 'D7.2': 'SGND', 'J2.1': 'VOUT', 'J2.2': 'SGND',
    'D8.2': 'LED_A', 'D8.1': 'SGND', 'D9.1': 'RAIL12', 'D9.2': 'SGND',
    'U4.1': 'LEDA', 'U4.2': 'FB_K', 'U6.2': 'FB_K', 'U6.3': 'SGND', 'U6.1': 'FB_REF',
    'D10.1': 'FB_K', 'D10.3': 'SS2', 'D10.2': 'RAIL12',
    'U7.2': 'OVP_K', 'U7.3': 'SGND', 'U7.1': 'OVP_REF', 'U5.1': 'OVPA', 'U5.2': 'OVP_K',
    'Q5.2': 'RAIL12', 'Q5.1': 'Q5_B', 'Q5.3': 'Q5_C',
    'TP1.1': 'VIN', 'TP2.1': 'PGND', 'TP3.1': 'COMP', 'TP4.1': 'SS', 'TP5.1': 'VOUT', 'TP6.1': 'SGND',
}
NC = ['U1.11', 'T1.3', 'T1.4', 'T1.9', 'T1.10', 'T1.11', 'T1.12']
PRIMARY = {'VIN_RAW', 'VIN_F', 'VIN_P', 'VIN', 'PGND', 'SW', 'CLAMP', 'CSP', 'CS', 'GATE', 'GATE_Q', 'VCC', 'COMP',
           'SS', 'RT', 'UVLO', 'Q2_G', 'OVP_Z', 'Q4_B', 'DITH', 'SNB_P', 'BIAS'}
SECONDARY = {'SEC', 'SNB_S', 'VO1', 'VOUT', 'SGND', 'RAILM', 'RAIL12', 'LEDA', 'FB_K', 'FB_REF', 'FB_CZ', 'SS2',
             'OVP_REF', 'OVP_K', 'OVPA', 'LED_A', 'Q5_B', 'Q5_C'}
CROSSERS = {'T1', 'U4', 'U5', 'C18', 'C19'}


def main():
    os.makedirs(SCRATCH, exist_ok=True)
    xml = os.path.join(SCRATCH, 'plan_check_netlist.xml')
    subprocess.run([KCLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xml,
                    os.path.join(PCB, 'pcb.kicad_sch')], check=True, capture_output=True)
    root = ET.parse(xml).getroot()
    knets = {}
    for n in root.iter('net'):
        knets[n.get('name')] = {f"{nd.get('ref')}.{nd.get('pin')}" for nd in n.iter('node')}
    pin2k = {p: k for k, ps in knets.items() for p in ps}
    want = dict(PINS)
    for ref, a, b in PAIRS:
        want[f'{ref}.1'], want[f'{ref}.2'] = (a, b)
    errs = []
    plan_nets = collections.defaultdict(set)
    for p, n in want.items():
        plan_nets[n].add(p)
    # resolve pair orientation properly: try both orientations and keep the one consistent with the majority
    for ref, a, b in PAIRS:
        k1, k2 = pin2k.get(f'{ref}.1'), pin2k.get(f'{ref}.2')
        if k1 is None or k2 is None:
            errs.append(f'{ref}: pin missing from netlist'); continue

        def score(n1, n2):
            s = len(knets[k1] & (plan_nets[n1] - {f'{ref}.1', f'{ref}.2'}))
            return s + len(knets[k2] & (plan_nets[n2] - {f'{ref}.1', f'{ref}.2'}))
        if score(b, a) > score(a, b):
            for n in (a, b):
                plan_nets[n] -= {f'{ref}.1', f'{ref}.2'}
            plan_nets[b].add(f'{ref}.1'); plan_nets[a].add(f'{ref}.2')
    used = set()
    for net, pins in sorted(plan_nets.items()):
        ks = {pin2k.get(p) for p in pins}
        if None in ks:
            errs.append(f'{net}: pins not in the KiCad netlist: {sorted(p for p in pins if p not in pin2k)}')
            ks.discard(None)
        if len(ks) != 1:
            errs.append(f'{net}: split over KiCad nets {sorted(ks)}'); continue
        k = ks.pop()
        used.add(k)
        extra = {p for p in knets[k] - pins if not p.startswith(('H', '#'))}
        if extra:
            errs.append(f'{net} (KiCad "{k}"): pins not in PLAN: {sorted(extra)}')
        if k != net:
            errs.append(f'{net}: KiCad net is named "{k}"')
    for p in NC:
        k = pin2k.get(p)
        if k and len(knets[k]) > 1:
            errs.append(f'NC pin {p} is connected: {k} {sorted(knets[k])}')
    for k, ps in knets.items():
        if k not in used and len(ps) > 1:
            errs.append(f'KiCad net "{k}" not in PLAN: {sorted(ps)}')
    kp, ks_ = pin2k.get('J1.1'), pin2k.get('J2.2')
    auto = [k for k, ps in knets.items() if k.startswith('Net-(') or (k.startswith('unconnected-') and len(ps) > 1)]
    if auto:
        errs.append(f'auto-named nets left: {auto}')
    if kp == ks_:
        errs.append('PGND and SGND are the same net!')
    # isolation
    side = {}
    for net, pins in plan_nets.items():
        k = pin2k.get(next(iter(pins)))
        if net in PRIMARY:
            side[k] = 'P'
        elif net in SECONDARY:
            side[k] = 'S'
        else:
            errs.append(f'net {net} not classified primary/secondary')
    parts = collections.defaultdict(set)
    for k, ps in knets.items():
        for p in ps:
            parts[p.split('.')[0]].add(side.get(k, '?'))
    crossing = sorted(r for r, s in parts.items() if {'P', 'S'} <= s)
    bad = [r for r in crossing if r not in CROSSERS]
    if bad:
        errs.append(f'parts with pins on both sides of the barrier: {bad}')
    for e in errs:
        print('ERROR', e)
    n_pins = sum(len(v) for v in plan_nets.values())
    print(f'PLAN check: {len(plan_nets)} PLAN nets, {n_pins} pins, {len(NC)} NC pins; KiCad {len(knets)} nets.')
    print(f'PGND = "{kp}", SGND = "{ks_}" ({"separate" if kp != ks_ else "MERGED"})')
    print(f'parts crossing the barrier: {crossing} (allowed: {sorted(CROSSERS)})')
    print('RESULT:', 'PASS' if not errs else f'{len(errs)} problems')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
