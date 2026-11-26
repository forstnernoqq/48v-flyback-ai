"""48V_Supply schematic generator (KiCad 10), built on tools/kicad/scripts/schgen.py.

Run:  python3 sch_gen.py [OUTDIR]        (default OUTDIR = ..  i.e. the pcb/ project folder)
Writes pcb.kicad_sch (root) + power.kicad_sch, ctrl.kicad_sch, sec.kicad_sch, fb.kicad_sch, intent.json (intended
netlist by ref.pin for check_netlist.py) and parts.json (ref, value, footprint, LCSC, MPN, class, assembly).

Source of truth: ../../PLAN.md section 6 (netlist) and 5 (parts), plus the design-review changes 1-12 from the lead
(2026-11-25): R24 1.5k, R28 15k, C32 68n, C33 3.3n, R22/R23 3.3k, R26 to VO1, R15 15.4k, R17/R18 2.2k + C36 10n,
C12 220p C0G, D11 SMBJ45A across the clamp, input MLCC 10u 50V X7R 1210 (+C37), Y caps THT Y2 (hand),
R25 820R, Q5 + R34 + R35 OVP hysteresis, D1 from C116960.
Coordinates are in units of 2.54 mm (half units allowed), y down.
"""
import sys, os, json, collections
sys.path.insert(0, os.environ.get('KICAD_SCRIPTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'kicad', 'scripts')))
import schgen as G
from schgen import Pt, P

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
G.PROJLIBS.update({'pcb': f'{PCB}/pcb.kicad_sym', 'WRT_passives': f'{PCB}/WRT_passives.kicad_sym'})
G.PROJECT = 'pcb'
DATE, REV = '2026-11-25', 'A (draft 1)'
ROOT_UUID = 'c4057fb7-2bd5-4907-b213-b77111aeb48f'      # uuid of the project's original (empty) root sheet

# ------------------------------------------------------------------ parts database
# key -> (LCSC, MPN, JLC class B/P/E). Checked on jlcsearch.tscircuit.com and wmsc.lcsc.com 2026-11-25.
DB = {
    # resistors 0603 1 %
    'R0603 0R': ('C21189', '0603WAF0000T5E', 'B'), 'R0603 2.2R': ('C22939', '0603WAF220KT5E', 'B'),
    'R0603 10R': ('C22859', '0603WAF100JT5E', 'B'), 'R0603 715R': ('C144637', 'AC0603FR-07715RL', 'E'),
    'R0603 820R': ('C23253', '0603WAF8200T5E', 'B'), 'R0603 1k': ('C21190', '0603WAF1001T5E', 'B'),
    'R0603 1.5k': ('C22843', '0603WAF1501T5E', 'B'), 'R0603 2.2k': ('C4190', '0603WAF2201T5E', 'B'),
    'R0603 3.3k': ('C22978', '0603WAF3301T5E', 'B'), 'R0603 4.7k': ('C23162', '0603WAF4701T5E', 'B'), 'R0603 4.64k': ('C23044', '0603WAF4641T5E', 'E'),
    'R0603 5.49k': ('C23069', '0603WAF5491T5E', 'E'), 'R0603 10k': ('C25804', '0603WAF1002T5E', 'B'),
    'R0603 15k': ('C22809', '0603WAF1502T5E', 'B'), 'R0603 15.4k': ('C22804', '0603WAF1542T5E', 'E'),
    'R0603 86.6k': ('C23121', '0603WAF8662T5E', 'E'), 'R0603 100k': ('C25803', '0603WAF1003T5E', 'B'),
    'R0603 174k': ('C22890', '0603WAF1743T5E', 'E'), 'R0603 220k': ('C22961', '0603WAF2203T5E', 'B'),
    'R0805 47k': ('C17713', '0805W8F4702T5E', 'B'),
    'R1206 10R': ('C17903', '1206W4F100JT5E', 'B'), 'R1206 3.3k': ('C26032', '1206W4F3301T5E', 'E'),
    'R2512 7m': ('C875585', 'PA2512FKE7W0R007E', 'E'), 'R2512 4.7k': ('C33178', '25121WJ0472T4E', 'E'),
    'R2512 100R': ('C24920', '25121WJ0101T4E', 'E'), 'R2512 10R': ('C16861', '25121WJ0100T4E', 'E'),
    # capacitors
    'C0603 220p': ('C27675', 'CL10C221JB8NNNC', 'E'), 'C0603 470p': ('C1620', '0603B471K500NT', 'B'),
    'C0603 1n': ('C1588', 'CL10B102KB8NNNC', 'B'), 'C0603 3.3n': ('C1613', 'CL10B332KB8NNNC', 'B'),
    'C0603 10n': ('C57112', '0603B103K500NT', 'B'), 'C0603 68n': ('C31658', 'CL10B683KB8NNNC', 'P'),
    'C0603 100n 100V': ('C15725', 'CL10B104KC8NNNC', 'E'), 'C0603 220n': ('C21120', 'CL10B224KA8NNNC', 'B'),
    'C0603 1u': ('C15849', 'CL10A105KB8NNNC', 'B'), 'C0603 2.2u': ('C23630', 'CL10A225KO8NNNC', 'B'),
    'C1206 1n 2kV': ('C9196', '1206B102K202NT', 'B'), 'C1206 220p 1kV': ('C58965', '1206CG221J102NT', 'E'),
    'C1210 10u 50V': ('C337485', 'UMK325AB7106KM-P', 'E'), 'C1210 220n 250V': ('C97969', 'GRM32DR72E224KW01L', 'E'),
    'C1210 2.2u 100V': ('C2803392', 'CL32B225KCJVPNE', 'E'),
    'Y2 1n': ('C5160428', 'C43Q1102K40C000 (Faratronic MKP63 Y2 300VAC, P10)', 'E'),
    'CP 220u 50V': ('C178594', 'EEE-FT1H221AP', 'E'), 'CP 22u 80V': ('C454663', 'EEH-ZA1K220P', 'E'),
    'CP 220u 80V': ('C487415', 'VKME1651K221MV', 'E'),
    # magnetics, semis, misc
    'L 1u': ('C5189744', 'CYA0630-1.0UH', 'E'), 'L 2.2u': ('C5189746', 'CYA0630-2.2UH', 'E'),
    'LM51561': ('C3198066', 'LM51561DSSR', 'E'), 'BSC070': ('C534364', 'BSC070N10NS5', 'E'),
    'AO4485': ('C5183843', 'AO4485', 'E'), 'V10P20': ('C784374', 'V10P20-M3/86A', 'E'),
    'LTV817': ('C109227', 'LTV-817S-TA1-C', 'B'), 'CJ431': ('C3113', 'CJ431', 'B'),
    'MMBT3904': ('C20526', 'MMBT3904', 'B'), 'MMBT3906': ('C7420354', 'MMBT3906', 'P'),
    'BAT54WS': ('C7502694', 'BAT54WS', 'P'), 'BAT54S': ('C7420333', 'BAT54S', 'P'),
    'BZT52C15S': ('C19077448', 'BZT52C15S', 'P'), 'BZT52C30': ('C19077418', 'BZT52C30', 'P'),
    'BZT52C12': ('C19077410', 'BZT52C12', 'P'), 'ES2D': ('C18199161', 'ES2D', 'P'),
    'SMBJ30A': ('C116960', 'SMBJ30A', 'E'), 'SMBJ45A': ('C720171', 'SMBJ45A', 'E'),
    'SMBJ51A': ('C284023', 'SMBJ51A', 'E'), 'KT-0805G': ('C2297', 'KT-0805G', 'B'),
    'FUSE': ('C136390', 'JFC2410-1800TS', 'E'),
    'XT30': ('C431092', 'XT30PW-M30.G.Y', 'hand'), 'VH2': ('C722829', 'VH-2A', 'hand'),
}
PARTS = []          # filled by the helpers (for SCHEMATIC_NOTES.md)


def _fields(key, extra=None):
    lc, mpn, cls = DB[key]
    f = {'MPN': mpn, 'JLC_Class': cls}
    if extra:
        f.update(extra)
    return lc, f


def part(S, lib_id, ref, value, at, key=None, fp='', hand=False, dnp=False, fields=None, **kw):
    """Any symbol with LCSC/MPN/class fields. hand=True: excluded from BOM and position files."""
    if key:
        lc, f = _fields(key, fields)
    else:
        lc, f = '', dict(fields or {})
    asm = 'hand' if hand else 'JLC'
    s = S.add(lib_id, ref, value, at, fp=fp, lcsc=lc, asm=asm, dnp=dnp, bom=not hand, pos=not hand,
              fields=f, **kw)
    PARTS.append(dict(ref=ref, value=value, fp=fp or '(lib default)', lcsc=lc, mpn=f.get('MPN', ''),
                      cls=f.get('JLC_Class', ''), asm=asm, dnp=dnp, sheet=S.name))
    return s


def R(S, ref, val, at, size='0603', tol='1%', h=False, key=None, dnp=False, power=None, **kw):
    key = key or f'R{size} {val}'
    lc, f = _fields(key)
    if power:
        f['Power'] = power
    s = S.R(ref, val, at, size=size, tol=tol, h=h, lcsc=lc, asm='JLC', dnp=dnp, fields=f, **kw)
    PARTS.append(dict(ref=ref, value=val, fp=s.fp, lcsc=lc, mpn=f['MPN'], cls=f['JLC_Class'], asm='JLC',
                      dnp=dnp, sheet=S.name))
    return s


def C(S, ref, val, at, size='0603', diel='X7R', h=False, key=None, dnp=False, **kw):
    key = key or f'C{size} {val}'
    lc, f = _fields(key)
    s = S.C(ref, val, at, size=size, diel=diel, h=h, lcsc=lc, asm='JLC', dnp=dnp, fields=f, **kw)
    PARTS.append(dict(ref=ref, value=val, fp=s.fp, lcsc=lc, mpn=f['MPN'], cls=f['JLC_Class'], asm='JLC',
                      dnp=dnp, sheet=S.name))
    return s


PWRLIB = {'PGND': 'pcb:PGND', 'SGND': 'pcb:SGND', 'VIN': 'pcb:VIN', 'VOUT': 'pcb:VOUT', 'RAIL12': 'pcb:RAIL12',
          'VCC': 'power:VCC'}


def pw(S, name, at, rot=0):
    """Power symbol from the project library (net name = value)."""
    G._pwr_count[0] += 1
    ref = '#PWR%03d' % G._pwr_count[0]
    vp = {90: (-2.2, 0, 'R'), 270: (2.2, 0, 'L'), 180: (0, 3.6, 'C')}.get(rot)
    s = G.Sym(S, PWRLIB[name], ref, name, at, rot=rot, vp=vp)
    S.syms.append(s)
    s.pwrnet = name
    if isinstance(at, Pt) and at.ref:
        S.intent_pins[S.netkey(name)].add((at.ref, at.pin))
    return s


def flag(S, at):
    return S.pw('', at, flag=True)


def tp(S, ref, net, at, rot=0, left=False):
    s = part(S, 'Connector:TestPoint', ref, f'TP {net}', at, fp='TestPoint:TestPoint_Pad_D1.5mm', hand=True,
             fields={'MPN': 'test pad (no part)', 'JLC_Class': '-'}, rot=rot,
             rp=(-0.6, -2.2, 'R') if left else (0.6, -2.2, 'L'),
             vp=(-0.6, -1.2, 'R') if left else (0.6, -1.2, 'L'))
    S.w(net, s['1'])
    return s


BLUE = (0, 0, 194)


def gl(S, net, at, d, n=1):
    """Global label with the PLAN net name on a short stub (n units) from point 'at' in direction d (U/D/L/R)."""
    dx, dy = {'U': (0, -n), 'D': (0, n), 'L': (-n, 0), 'R': (n, 0)}[d]
    end = (at[0] + dx, at[1] + dy)
    S.w(net, at, end)
    S.lbl(net, end, d, kind='global_label', shape='passive')


def glabel(S, net, at, d, shape='passive'):
    S.lbl(net, at, d, kind='global_label', shape=shape)


# =====================================================================================================
def sheet_power():
    S = G.Sheet('power', 'power.kicad_sch', 'Power stage - input, clamp, T1, Q1', paper='A3')
    # ---- A: input ------------------------------------------------------------------------------------
    J1 = part(S, 'Connector_Generic:Conn_01x02', 'J1', 'XT30PW-M', (8, 21), key='XT30', hand=True,
              fp='Connector_AMASS:AMASS_XT30PW-M_1x02_P2.50mm_Horizontal', rot=180,
              rp=(-0.5, -3.2, 'C'), vp=(-0.5, 2.4, 'C'))
    F1 = part(S, 'Device:Fuse', 'F1', '8A T 2410', (15, 20), key='FUSE', fp='pcb:Fuse_JDT_JFC2410', rot=90,
              rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    # XT30PW-M footprint: pad 2 = '+', pad 1 = '-' (silk marks of the stock footprint)
    S.w('VIN_RAW', J1['2'], F1['1']); gl(S, 'VIN_RAW', (12, 20), 'U')
    S.w('PGND', J1['1'], (11, 21), (11, 25)); pw(S, 'PGND', (11, 25))
    S.w('PGND', (11, 23), (13, 23)); flag(S, (13, 23))
    Q2 = part(S, 'Transistor_FET:IRF7404', 'Q2', 'AO4485', (22, 21), key='AO4485',
              fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', rot=90, rp=(-1.2, -2.6, 'R'), vp=(1.2, -2.6, 'L'))
    S.w('VIN_F', F1['2'], Q2['D']); gl(S, 'VIN_F', (18, 20), 'U')
    R1 = R(S, 'R1', '100k', (22, 27), side='L')
    S.w('Q2_G', Q2['G'], R1['1']); pw(S, 'PGND', R1['2'])
    D4 = part(S, 'Device:D_Zener', 'D4', 'BZT52C15S', (27, 23.5), key='BZT52C15S', fp='Diode_SMD:D_SOD-323',
              rot=270, rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    S.w('VIN_P', (27, 20), D4['K'])
    S.w('Q2_G', (22, 25), D4['A']); gl(S, 'Q2_G', (24, 25), 'D')
    D1 = part(S, 'Device:D_Zener', 'D1', 'SMBJ30A', (34, 21.5), key='SMBJ30A', fp='Diode_SMD:D_SMB', rot=270,
              rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    pw(S, 'PGND', D1['A']); S.w('VIN_P', D1['K'])
    C2 = C(S, 'C2', '10u 50V', (39, 22), size='1210', diel='X7R')
    S.w('VIN_P', (39, 20), C2['1']); pw(S, 'PGND', C2['2'])
    L1 = part(S, 'Device:L', 'L1', '1uH', (44, 20), key='L 1u', fp='Inductor_SMD:L_TechFuse_SL0630',
              rot=90, rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    S.w('VIN_P', Q2['S'], L1['1']); gl(S, 'VIN_P', (30, 20), 'U')
    S.w('VIN', L1['2'], (134, 20), (134, 23))
    pw(S, 'VIN', (48, 20)); flag(S, (50, 20)); tp(S, 'TP1', 'VIN', (52, 20))
    C1 = part(S, 'Device:C_Polarized', 'C1', '220u 50V', (56, 21.5), key='CP 220u 50V',
              fp='Capacitor_SMD:CP_Elec_10x10', rp=(0.8, -0.6, 'L'), vp=(0.8, 0.6, 'L'))
    pw(S, 'PGND', C1['2']); S.w('VIN', C1['1'])
    for i, (ref, x) in enumerate((('C3', 62), ('C4', 66), ('C5', 70), ('C6', 74), ('C7', 78), ('C8', 82),
                                  ('C37', 86))):
        c = C(S, ref, '10u 50V', (x, 22), size='1210', diel='X7R')
        S.w('VIN', (x, 20), c['1']); pw(S, 'PGND', c['2'])
    C9 = C(S, 'C9', '100n 100V', (90, 22), size='0603', diel='X7R')
    S.w('VIN', (90, 20), C9['1']); pw(S, 'PGND', C9['2'])
    TP2 = tp(S, 'TP2', 'PGND', (93, 29), left=True); S.w('PGND', (93, 29), (93, 30)); pw(S, 'PGND', (93, 30))
    # ---- B: RCD clamp ----------------------------------------------------------------------------------
    C10 = C(S, 'C10', '220n 250V', (98, 23), size='1210', diel='X7R')
    S.w('VIN', (98, 20), C10['1'])
    for ref, x in (('R2', 103), ('R3', 107), ('R4', 111), ('R5', 115)):
        r = R(S, ref, '4.7k 1W', (x, 23), size='2512', tol='5%', key='R2512 4.7k', power='1W')
        S.w('VIN', (x, 20), r['1']); S.w('CLAMP', r['2'])
    D11 = part(S, 'Device:D_Zener', 'D11', 'SMBJ45A', (119, 22.5), key='SMBJ45A', fp='Diode_SMD:D_SMB', rot=90,
               rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    S.w('VIN', (119, 20), D11['A']); S.w('CLAMP', D11['K'])
    D2 = part(S, 'Device:D', 'D2', 'ES2D', (125, 26.5), key='ES2D', fp='Diode_SMD:D_SMA', rot=270,
              rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    S.w('CLAMP', C10['2'], (125, 24), D2['K']); gl(S, 'CLAMP', (121, 24), 'D')
    # ---- T1 ----------------------------------------------------------------------------------------------
    T1 = part(S, 'pcb:T1_RM10_Flyback', 'T1', 'RM10 Np6:Ns12', (142, 25),
              fp='pcb:TDK_RM10_B65814C1512T001', hand=True,
              fields={'MPN': 'custom: B65813J0250A087 + B65814C1512T001 + 2x B65814B2203X000',
                      'JLC_Class': 'hand', 'Mouser': '871-B65813J0250A087 + 871-B65814C1512T001 + '
                                                    '2x 871-B65814B2203X000'},
              rp=(-4, -5.2, 'L'), vp=(-0.5, 5.4, 'R'))
    S.w('VIN', (134, 22), T1['6']); S.w('VIN', (134, 23), T1['5'])
    for n in ('4', '3', '12', '11', '10', '9'):
        S.nc(T1[n])
    S.w('SW', T1['2'], (134, 27), (134, 31)); S.w('SW', T1['1'], (134, 28))
    S.w('SW', D2['A'], (125, 31), (134, 31)); gl(S, 'SW', (131, 31), 'U')
    # secondary start (dot, SGND) on pin 8 next to pin 7 (layout review P3-1: smaller hot loop 2)
    S.w('SGND', T1['8'], (152, 27), (152, 29)); pw(S, 'SGND', (152, 29))
    S.w('SEC', T1['7'], (149, 28), (149, 32), (154, 32)); glabel(S, 'SEC', (154, 32), 'R', 'output')
    # ---- Q1, sense, gate ------------------------------------------------------------------------------
    Q1 = part(S, 'Transistor_FET:BSC070N10NS5', 'Q1', 'BSC070N10NS5', (133, 35), key='BSC070',
              fp='Package_SON:Infineon_PG-TDSON-8_6.15x5.15mm', rp=(1.6, -0.6, 'L'), vp=(1.6, 0.4, 'L'))
    S.w('SW', (134, 31), Q1['D'])
    R6 = R(S, 'R6', '10R 1W', (120, 33), size='2512', tol='5%', key='R2512 10R', power='1W', dnp=True)
    C11 = C(S, 'C11', '1n 2kV', (120, 37), size='1206', key='C1206 1n 2kV', dnp=True)
    S.w('SW', (125, 31), (120, 31), R6['1'])
    S.w('SNB_P', R6['2'], C11['1']); pw(S, 'PGND', C11['2']); gl(S, 'SNB_P', (120, 35), 'L', 2)
    R8 = R(S, 'R8', '2.2R', (127, 35), h=True)
    S.w('GATE_Q', R8['2'], Q1['G'])
    D6 = part(S, 'Device:D_Schottky', 'D6', 'BAT54WS', (127, 38), key='BAT54WS', fp='Diode_SMD:D_SOD-323',
              rp=(-0.5, 1.3, 'C'), vp=(-0.5, 2.3, 'C'))
    S.w('GATE_Q', (129, 35), (129, 38), D6['A']); gl(S, 'GATE_Q', (129, 38), 'D')
    S.w('GATE', R8['1'], (124, 35), (124, 42), (104, 42)); glabel(S, 'GATE', (104, 42), 'L', 'input')
    S.w('GATE', (124, 38), D6['K'])
    R7 = R(S, 'R7', '7m 2W', (134, 40), size='2512', tol='1%', key='R2512 7m', side='L', power='2W')
    S.w('CSP', Q1['S'], R7['1']); pw(S, 'PGND', R7['2'])
    R9 = R(S, 'R9', '715R', (137, 40))
    S.w('CSP', (134, 38), (137, 38), R9['1']); gl(S, 'CSP', (135.5, 38), 'D')
    S.w('CS', R9['2'], (137, 44), (104, 44)); glabel(S, 'CS', (104, 44), 'L', 'output')
    C12 = C(S, 'C12', '220p 50V', (130, 46), diel='C0G', key='C0603 220p')
    S.w('CS', (130, 44), C12['1']); pw(S, 'PGND', C12['2'])
    # ---- Y capacitors across the barrier ---------------------------------------------------------------
    C18 = part(S, 'Device:C', 'C18', '1n Y2 300VAC', (142, 55), key='Y2 1n', hand=True,
               fp='Capacitor_THT:C_Rect_L13.0mm_W4.0mm_P10.00mm_FKS3_FKP3_MKS4', rot=90,
               rp=(0, -1.6, 'C'), vp=(0, 1.6, 'C'))
    C19 = part(S, 'Device:C', 'C19', '1n Y2 300VAC', (142, 61), key='Y2 1n', hand=True,
               fp='Capacitor_THT:C_Rect_L13.0mm_W4.0mm_P10.00mm_FKS3_FKP3_MKS4', rot=90,
               rp=(0, -1.6, 'C'), vp=(0, 1.6, 'C'))
    S.w('VIN', C18['1'], (137, 55)); pw(S, 'VIN', (137, 55), rot=90)
    S.w('PGND', C19['1'], (137, 61), (137, 63)); pw(S, 'PGND', (137, 63))
    S.w('SGND', C18['2'], (147, 55), (147, 63)); S.w('SGND', C19['2'], (147, 61)); pw(S, 'SGND', (147, 63))
    # ---- frames, barrier, notes ----------------------------------------------------------------------
    S.rect(4.5, 10, 95.5, 32, 'A  INPUT: FUSE, REVERSE-POLARITY P-FET, TVS, LC FILTER, BULK + MLCC')
    S.rect(96.5, 10, 160, 49.5, 'B  RCD CLAMP, T1, PRIMARY SWITCH Q1, GATE + CS')
    S.rect(131, 51.5, 156, 66.5, 'C  Y CAPS')
    S.rect(142, 6, 142, 68)                      # isolation barrier (dashed line through T1 and the Y caps)
    S.text('ISOLATION BARRIER  >= 1500 VAC\nleft: primary (PGND)   right: secondary (SGND)\n'
           'crossed only by T1, C18, C19 (this page) and U4, U5 (pages 3/5)', (97, 57), size=1.27, color=BLUE)
    S.text('Input path: J1 -> F1 (8 A T) -> Q2 reverse-polarity P-FET (body diode input -> load, Vgs clamp D4)\n'
           '-> D1 TVS -> C2 -> L1 + C1 damping -> VIN. C3-C8, C37 at T1 pins 5/6 and the Q1/R7 return (hot loop 1).\n'
           'VIN is the 24 V primary rail after L1. PGND and SGND are separate nets (never merge them).',
           (6, 34), color=BLUE)
    S.text('RCD clamp: D2 + C10 + R2-R5 (1.175 k). D11 SMBJ45A limits V(CLAMP - VIN) (fitted).\n'
           'R6/C11 drain RC snubber: DNP (fit if ringing is high).\n'
           'R7 Kelvin sense: CS (R9) and U1 GND tap the R7 pads. R9/C12 sit at U1 in the layout.',
           (6, 41), color=BLUE)
    S.text('T1: hand-wound, TDK RM10 N87 AL 250 nH, former B65814C1512T001,\n2 clamps B65814B2203X000 (MP pads, no net).'
           '\nDots: pins 5/6 (VIN) and 8 (SGND).', (97, 51.5), color=BLUE)
    S.text('C18/C19: Y2 300 VAC film caps, hand-fitted.', (131, 67.3), size=1.0, color=BLUE)
    return S


# =====================================================================================================
def sheet_ctrl():
    S = G.Sheet('ctrl', 'ctrl.kicad_sch', 'Controller LM51561, UVLO, OVP', paper='A4')
    U1 = part(S, 'pcb:LM51561DSSR', 'U1', 'LM51561DSSR', (58, 30), key='LM51561',
              fp='Package_SON:WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65')
    # right side
    S.w('GATE', U1['GATE'], (78, 26)); glabel(S, 'GATE', (78, 26), 'R', 'output')
    S.w('CS', U1['CS'], (78, 28)); glabel(S, 'CS', (78, 28), 'R', 'input')
    S.nc(U1['PGOOD'])
    C14 = C(S, 'C14', '2.2u 16V', (74, 34), diel='X5R', key='C0603 2.2u')
    S.w('VCC', U1['VCC'], (74, 32), C14['1']); pw(S, 'PGND', C14['2'])
    pw(S, 'VCC', (72, 32))
    R16 = R(S, 'R16', '4.7k', (80, 37))
    S.w('VCC', (74, 32), (80, 32), R16['1'])
    S.w('COMP', U1['COMP'], (72, 35), (72, 40), (98, 40))
    S.w('COMP', R16['2'], (80, 40)); gl(S, 'COMP', (76, 40), 'D')
    C17 = C(S, 'C17', '470p 50V', (84, 42), key='C0603 470p')
    S.w('COMP', (84, 40), C17['1']); pw(S, 'PGND', C17['2'])
    tp(S, 'TP3', 'COMP', (88, 40))
    Q3 = part(S, 'Transistor_BJT:MMBT3906', 'Q3', 'MMBT3906', (92, 46), key='MMBT3906',
              fp='Package_TO_SOT_SMD:SOT-23', mirror='x', rp=(1.6, -0.5, 'L'), vp=(1.6, 0.5, 'L'))
    S.w('COMP', (93, 40), Q3['E']); pw(S, 'PGND', Q3['C'])
    U4B = part(S, 'pcb:LTV-817S_2U', 'U4', 'LTV-817S', (101, 42), key='LTV817', unit=2, mirror='y',
               fp='Package_DIP:SMDIP-4_W9.53mm', rp=(0, -2.6, 'C'), vp=(1.2, 0.5, 'L'))
    S.w('COMP', (98, 40), U4B['4']); S.w('PGND', U4B['3'], (97, 43), (97, 44)); pw(S, 'PGND', (97, 44))
    # bottom pins
    S.w('PGND', U1['FB'], U1['EP']); S.w('PGND', U1['GND']); S.w('PGND', (66, 38), (66, 40)); pw(S, 'PGND', (66, 40))
    C15 = C(S, 'C15', '220n 25V', (62, 48), key='C0603 220n')
    S.w('SS', U1['SS'], (62, 46), Q3['B']); S.w('SS', (62, 46), C15['1']); pw(S, 'PGND', C15['2'])
    gl(S, 'SS', (75, 46), 'D')
    tp(S, 'TP4', 'SS', (70, 46))
    R13 = R(S, 'R13', '86.6k', (58, 41))
    S.w('RT', U1['RT'], R13['1']); pw(S, 'PGND', R13['2']); gl(S, 'RT', (58, 39), 'R')
    R11 = R(S, 'R11', '0R', (53, 49))
    S.w('DITH', U1['DITHOFF'], R11['1']); pw(S, 'PGND', R11['2'])
    R12 = R(S, 'R12', '0R', (50, 43), dnp=True)
    pw(S, 'VCC', R12['1'])
    S.w('DITH', R12['2'], (50, 45), (53, 45)); gl(S, 'DITH', (53, 47), 'R')
    # BIAS
    C13 = C(S, 'C13', '1u 50V', (44, 31), key='C0603 1u', diel='X5R')
    S.w('BIAS', U1['BIAS'], (44, 28), C13['1']); pw(S, 'PGND', C13['2'])
    R10 = R(S, 'R10', '10R', (40, 28), h=True)
    S.w('BIAS', (44, 28), R10['2']); flag(S, (45, 28)); gl(S, 'BIAS', (42.5, 28), 'U')
    S.w('VIN', R10['1'], (37, 28)); pw(S, 'VIN', (37, 28))
    # UVLO
    S.w('UVLO', U1['UVLO/SYNC/EN'], (48, 40), (26, 40)); gl(S, 'UVLO', (35, 40), 'U')
    R14 = R(S, 'R14', '174k', (40, 37))
    pw(S, 'VIN', R14['1']); S.w('UVLO', R14['2'], (40, 40))
    R15 = R(S, 'R15', '15.4k', (44, 42))
    S.w('UVLO', (44, 40), R15['1']); pw(S, 'PGND', R15['2'])
    C16 = C(S, 'C16', '470p 50V', (38, 42), side='L', key='C0603 470p')
    S.w('UVLO', (38, 40), C16['1']); pw(S, 'PGND', C16['2'])
    U5B = part(S, 'pcb:LTV-817S_2U', 'U5', 'LTV-817S', (30, 44), key='LTV817', unit=2,
               fp='Package_DIP:SMDIP-4_W9.53mm', rp=(1, -2.6, 'C'), vp=(1, 2.6, 'C'))
    S.w('UVLO', (33, 40), U5B['4']); S.w('PGND', U5B['3'], (35, 45), (35, 46)); pw(S, 'PGND', (35, 46))
    # input OVP: D5 30 V zener -> Q4 pulls UVLO low above about 31 V
    Q4 = part(S, 'Transistor_BJT:MMBT3904', 'Q4', 'MMBT3904', (25, 45), key='MMBT3904',
              fp='Package_TO_SOT_SMD:SOT-23', rp=(-1, -2.2, 'R'), vp=(-1, -1.2, 'R'))
    S.w('UVLO', (26, 40), Q4['C']); pw(S, 'PGND', Q4['E'])
    D5 = part(S, 'Device:D_Zener', 'D5', 'BZT52C30', (17, 39.5), key='BZT52C30', fp='Diode_SMD:D_SOD-123',
              rot=270, rp=(-0.8, -0.5, 'R'), vp=(-0.8, 0.5, 'R'))
    pw(S, 'VIN', D5['K'])
    R17 = R(S, 'R17', '2.2k', (17, 43), side='L')
    R18 = R(S, 'R18', '2.2k', (17, 47), side='L')
    S.w('OVP_Z', D5['A'], R17['1']); gl(S, 'OVP_Z', (17, 41.5), 'R', 1.5)
    S.w('Q4_B', R17['2'], (17, 45), Q4['B'])
    S.w('Q4_B', (17, 45), R18['1']); pw(S, 'PGND', R18['2']); gl(S, 'Q4_B', (19, 45), 'D')
    C36 = C(S, 'C36', '10n 50V', (21, 47), key='C0603 10n')
    S.w('Q4_B', (21, 45), C36['1']); pw(S, 'PGND', C36['2'])
    # frames and notes
    S.rect(12, 18, 108, 53, 'CONTROLLER LM51561 (isolated flyback: FB = PGND, opto pulls COMP down)')
    S.text('UVLO on 1.5 V x (1 + 174k/15.4k) ~ 18.5 V, off ~ 17.0 V (PLAN rev 2); input OVP: D5 30 V + Q4 Vbe '
           '(R17/R18 2.2k, C36 10n) ~ 31 V.\n'
           'Output OVP: U5 (LED side on page 5) pulls UVLO low. Feedback: U4 pulls COMP down (R16 4.7k pull-up '
           'from VCC).\n'
           'Primary soft start: Q3 clamps COMP to SS + Vbe (C15 220n). Spread spectrum: R11 fitted (DITHOFF = PGND), '
           'R12 DNP.\n'
           'U4B / U5B are the transistor halves of the optos (LED halves on page 5, secondary side).\n'
           'Layout: R9/C12 (page 2) and C13/C14 at the U1 pins; U1 GND and EP to the R7 Kelvin return.',
           (12.5, 55), size=1.27, color=BLUE)
    return S


# =====================================================================================================
def sheet_sec():
    S = G.Sheet('sec', 'sec.kicad_sch', 'Secondary rectifier and output', paper='A4')
    glabel(S, 'SEC', (8, 20), 'L', 'input')
    D3 = part(S, 'pcb:D_Schottky_TO277A', 'D3', 'V10P20', (16, 20), key='V10P20',
              fp='Package_TO_SOT_SMD:TO-277A', rot=180, rp=(0, 1.6, 'C'), vp=(0, 2.6, 'C'))
    S.w('SEC', (8, 20), D3['1'])
    R19 = R(S, 'R19', '100R 1W', (14, 15), size='2512', tol='5%', key='R2512 100R', power='1W', h=True)
    R20 = R(S, 'R20', '100R 1W', (14, 12), size='2512', tol='5%', key='R2512 100R', power='1W', h=True)
    S.w('SEC', (10, 20), (10, 12), R20['1']); S.w('SEC', (10, 15), R19['1'])
    C20 = C(S, 'C20', '220p', (19, 15), size='1206', diel='1kV C0G', key='C1206 220p 1kV', h=True)
    S.w('SNB_S', R20['2'], (17, 12), (17, 15)); S.w('SNB_S', R19['2'], C20['1']); gl(S, 'SNB_S', (17, 12), 'R')
    S.w('VO1', C20['2'], (21, 15), (21, 20))
    L2 = part(S, 'Device:L', 'L2', '2.2uH', (60, 20), key='L 2.2u', fp='Inductor_SMD:L_TechFuse_SL0630',
              rot=90, rp=(0, -1.3, 'C'), vp=(0, 1.3, 'C'))
    S.w('VO1', D3['3'], L2['1'])
    for ref, x in (('C21', 26), ('C22', 31), ('C23', 36), ('C24', 41)):
        c = C(S, ref, '2.2u 100V', (x, 22), size='1210', diel='X7R')
        S.w('VO1', (x, 20), c['1']); pw(S, 'SGND', c['2'])
    for ref, x in (('C25', 46), ('C26', 51)):
        c = part(S, 'Device:C_Polarized', ref, '22u 80V', (x, 21.5), key='CP 22u 80V',
                 fp='Capacitor_SMD:CP_Elec_8x10', rp=(0.8, -0.6, 'L'), vp=(0.8, 0.6, 'L'))
        pw(S, 'SGND', c['2']); S.w('VO1', c['1'])
    S.w('VO1', (56, 20), (56, 25)); glabel(S, 'VO1', (56, 25), 'D', 'output')
    J2 = part(S, 'Connector_Generic:Conn_01x02', 'J2', 'JST VH-2A', (106, 20), key='VH2', hand=True,
              fp='Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical', rp=(1, -2.2, 'C'), vp=(1, 3.4, 'C'))
    S.w('VOUT', L2['2'], J2['1'])
    pw(S, 'VOUT', (63.5, 20)); flag(S, (65, 20)); tp(S, 'TP5', 'VOUT', (66.5, 20))
    for ref, x in (('C27', 71), ('C28', 76)):
        c = C(S, ref, '2.2u 100V', (x, 22), size='1210', diel='X7R')
        S.w('VOUT', (x, 20), c['1']); pw(S, 'SGND', c['2'])
    C29 = part(S, 'Device:C_Polarized', 'C29', '220u 80V', (81, 21.5), key='CP 220u 80V',
               fp='Capacitor_SMD:CP_Elec_10x10.5', fields={'Note': 'Lelon 10x16.5 mm can on the CP_Elec_10x10.5 '
                                                                     'land: 16.5 mm tall'},
               rp=(0.8, -0.6, 'L'), vp=(0.8, 0.6, 'L'))
    pw(S, 'SGND', C29['2']); S.w('VOUT', C29['1'])
    C30 = C(S, 'C30', '100n 100V', (86, 22), size='0603')
    S.w('VOUT', (86, 20), C30['1']); pw(S, 'SGND', C30['2'])
    D7 = part(S, 'Device:D_Zener', 'D7', 'SMBJ51A', (91, 21.5), key='SMBJ51A', fp='Diode_SMD:D_SMB', rot=270,
              rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    pw(S, 'SGND', D7['A']); S.w('VOUT', D7['K'])
    R21 = R(S, 'R21', '47k', (96, 22), size='0805')
    S.w('VOUT', (96, 20), R21['1'])
    D8 = part(S, 'Device:LED', 'D8', 'green', (96, 26.5), key='KT-0805G', fp='LED_SMD:LED_0805_2012Metric',
              rot=90, rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    S.w('LED_A', R21['2'], D8['A']); pw(S, 'SGND', D8['K']); gl(S, 'LED_A', (96, 24), 'R')
    S.w('SGND', J2['2'], (103, 21), (103, 24)); pw(S, 'SGND', (103, 24))
    S.w('SGND', (8, 27), (8, 29)); flag(S, (8, 27)); pw(S, 'SGND', (8, 29))
    tp(S, 'TP6', 'SGND', (11, 28)); S.w('SGND', (8, 28), (11, 28))
    for i in range(4):
        part(S, 'Mechanical:MountingHole', f'H{i + 1}', 'M3', (16 + 7 * i, 42),
             fp='MountingHole:MountingHole_3.2mm_M3', hand=True, fields={'MPN': 'M3 hole (no part)', 'JLC_Class': '-'},
             rp=(0, -2.2, 'C'), vp=(0, 2.2, 'C'))
    S.rect(5, 6, 57.5, 34, 'RECTIFIER, SNUBBER, VO1 BANK')
    S.rect(58, 6, 111, 34, 'POST FILTER L2, OUTPUT, OVP TVS, LED')
    S.rect(12, 36, 44, 47, 'MOUNTING HOLES (no net)')
    S.text('Hot loop 2: T1 pin 7 -> D3 -> C21-C24 -> T1 pin 8 (SGND plane under it). D3 tab = cathode (pad 3),\n'
           'pins 1 + 2 = anode. R19/R20 + C20: RC snubber across D3 (tune at bring-up).\n'
           'VO1 feeds the TL431 divider (R26, page 5): L2/C27-C30 post filter is outside the loop.\n'
           'C29: 10 x 16.5 mm can on the 10 x 10.5 land (16.5 mm tall). Secondary side only (SGND).',
           (5, 50), color=BLUE)
    return S


# =====================================================================================================
def sheet_fb():
    S = G.Sheet('fb', 'fb.kicad_sch', 'Feedback, output OVP, 12 V rail', paper='A4')
    # ---- 12 V rail ----------------------------------------------------------------------------------
    y = 50
    pw(S, 'VOUT', (8, y))
    R22 = R(S, 'R22', '3.3k', (11, y), size='1206', h=True)
    R23 = R(S, 'R23', '3.3k', (15, y), size='1206', h=True)
    S.w('VOUT', (8, y), R22['1']); S.w('RAILM', R22['2'], R23['1']); gl(S, 'RAILM', (13, y), 'D')
    S.w('RAIL12', R23['2'], (30, y))
    D9 = part(S, 'Device:D_Zener', 'D9', 'BZT52C12', (20, y + 1.5), key='BZT52C12', fp='Diode_SMD:D_SOD-123',
              rot=270, rp=(0.8, -0.5, 'L'), vp=(0.8, 0.5, 'L'))
    pw(S, 'SGND', D9['A']); S.w('RAIL12', D9['K'])
    C31 = C(S, 'C31', '1u 50V', (26, y + 2), diel='X5R', key='C0603 1u')
    S.w('RAIL12', (26, y), C31['1']); pw(S, 'SGND', C31['2'])
    pw(S, 'RAIL12', (29, y)); flag(S, (30, y))
    # ---- feedback -----------------------------------------------------------------------------------
    R24 = R(S, 'R24', '2.2k', (36, 17))
    pw(S, 'RAIL12', R24['1'])
    U4A = part(S, 'pcb:LTV-817S_2U', 'U4', 'LTV-817S', (42, 21), key='LTV817', unit=1,
               fp='Package_DIP:SMDIP-4_W9.53mm', rp=(-1, -2.6, 'C'), vp=(0.4, 1.2, 'L'))
    S.w('LEDA', R24['2'], (36, 20), U4A['1']); gl(S, 'LEDA', (36, 19), 'L')
    R25 = R(S, 'R25', '820R', (36, 22), side='L')
    S.w('LEDA', (36, 20), R25['1'])
    D10 = part(S, 'Diode:BAT54S', 'D10', 'BAT54S', (27, 25), key='BAT54S', fp='Package_TO_SOT_SMD:SOT-23',
               mirror='y', rp=(0, -1.6, 'C'), vp=(3.5, 1.6, 'L'))
    S.w('FB_K', D10['1'], (58, 25)); gl(S, 'FB_K', (50, 25), 'U')
    S.w('FB_K', R25['2'], (36, 25)); S.w('FB_K', U4A['2'], (39, 25))
    U6 = part(S, 'pcb:CJ431', 'U6', 'CJ431', (45, 28), key='CJ431', fp='Package_TO_SOT_SMD:SOT-23', rot=90,
              mirror='y', rp=(-1.2, -0.5, 'R'), vp=(-1.2, 0.5, 'R'))
    S.w('FB_K', (45, 25), U6['2']); pw(S, 'SGND', U6['3'])
    R29 = R(S, 'R29', '10k', (21, 27), side='L')
    S.w('RAIL12', D10['2'], (21, 25), R29['1']); pw(S, 'RAIL12', (21, 25))
    C34 = C(S, 'C34', '1u 50V', (27, 30), diel='X5R', key='C0603 1u')
    S.w('SS2', D10['3'], C34['1']); pw(S, 'SGND', C34['2'])
    S.w('SS2', R29['2'], (27, 28)); gl(S, 'SS2', (24, 28), 'D')
    R28 = R(S, 'R28', '15k', (54, 27))
    C32 = C(S, 'C32', '68n', (54, 31))
    C33 = C(S, 'C33', '3.3n', (58, 29))
    S.w('FB_K', (54, 25), R28['1']); S.w('FB_CZ', R28['2'], C32['1']); gl(S, 'FB_CZ', (54, 29), 'L')
    S.w('FB_K', (58, 25), C33['1'])
    S.w('FB_REF', U6['1'], (47, 28), (47, 33), (62, 33)); gl(S, 'FB_REF', (50, 33), 'D')
    S.w('FB_REF', C32['2'], (54, 33)); S.w('FB_REF', C33['2'], (58, 33))
    R26 = R(S, 'R26', '100k', (62, 31))
    R27 = R(S, 'R27', '5.49k', (62, 35))
    S.w('VO1', R26['1'], (62, 28)); glabel(S, 'VO1', (62, 28), 'U', 'input')
    S.w('FB_REF', R26['2'], R27['1']); pw(S, 'SGND', R27['2'])
    # ---- output OVP (x offset 2) ---------------------------------------------------------------------
    o = 2
    R32 = R(S, 'R32', '4.7k', (72 + o, 17))
    pw(S, 'RAIL12', R32['1'])
    U5A = part(S, 'pcb:LTV-817S_2U', 'U5', 'LTV-817S', (78 + o, 21), key='LTV817', unit=1,
               fp='Package_DIP:SMDIP-4_W9.53mm', rp=(-1, -2.6, 'C'), vp=(0.4, 1.2, 'L'))
    S.w('OVPA', R32['2'], (72 + o, 20), U5A['1']); gl(S, 'OVPA', (72 + o, 19), 'L')
    R33 = R(S, 'R33', '10k', (72 + o, 22), side='L')
    S.w('OVPA', (72 + o, 20), R33['1'])
    S.w('OVP_K', R33['2'], (72 + o, 25), (86 + o, 25)); gl(S, 'OVP_K', (85 + o, 25), 'D')
    S.w('OVP_K', U5A['2'], (75 + o, 25))
    U7 = part(S, 'pcb:CJ431', 'U7', 'CJ431', (81 + o, 28), key='CJ431', fp='Package_TO_SOT_SMD:SOT-23', rot=90,
              mirror='y', rp=(-1.2, -0.5, 'R'), vp=(-1.2, 0.5, 'R'))
    S.w('OVP_K', (81 + o, 25), U7['2']); pw(S, 'SGND', U7['3'])
    Q5 = part(S, 'Transistor_BJT:MMBT3906', 'Q5', 'MMBT3906', (89 + o, 21), key='MMBT3906',
              fp='Package_TO_SOT_SMD:SOT-23', mirror='x', rp=(1.6, -0.5, 'L'), vp=(1.6, 0.5, 'L'))
    pw(S, 'RAIL12', Q5['E'])
    R34 = R(S, 'R34', '10k', (86 + o, 23), side='L')
    S.w('Q5_B', Q5['B'], (86 + o, 21), R34['1']); S.w('OVP_K', R34['2'], (86 + o, 25))
    gl(S, 'Q5_B', (86.5 + o, 21), 'U')
    R35 = R(S, 'R35', '220k', (90 + o, 26))
    S.w('Q5_C', Q5['C'], R35['1']); S.w('OVP_REF', R35['2'], (90 + o, 33)); gl(S, 'Q5_C', (90 + o, 24), 'R')
    S.w('OVP_REF', U7['1'], (84 + o, 28), (84 + o, 33), (96 + o, 33)); gl(S, 'OVP_REF', (87 + o, 33), 'D')
    R30 = R(S, 'R30', '100k', (96 + o, 31))
    R31 = R(S, 'R31', '4.64k', (96 + o, 35))
    C35 = C(S, 'C35', '1n 50V', (93 + o, 35), side='L', key='C0603 1n')
    pw(S, 'VOUT', R30['1']); S.w('OVP_REF', R30['2'], R31['1']); pw(S, 'SGND', R31['2'])
    S.w('OVP_REF', (93 + o, 33), C35['1']); pw(S, 'SGND', C35['2'])
    # frames and notes
    S.rect(5, 44, 32, 56, '12 V SHUNT RAIL (RAIL12)')
    S.rect(5, 8, 66.5, 40, 'FEEDBACK: CJ431 + U4 LED (type 2)')
    S.rect(67.5, 8, 108, 40, 'OUTPUT OVP: CJ431 + U5 LED')
    S.text('Vout = 2.495 V x (1 + 100k/5.49k) = 47.9 V, sensed at VO1 (before L2). Comp: R28 15k + C32 68n zero, '
           'C33 3.3n pole.\n'
           'R24 2.2k sets the opto LED current from RAIL12; R25 820R keeps >= 1 mA in U6. D10 + R29/C34: secondary '
           'soft start (FB_K follows SS2).\n'
           'OVP trip 2.495 x (1 + 100k/4.64k) = 56.3 V on VOUT; Q5 + R34/R35 add hysteresis (release ~52 V). '
           'U5 pulls UVLO low (page 3).\n'
           'CJ431 SOT-23 pinout: 1 = REF, 2 = K, 3 = A (JCET datasheet; TL432 order). U4A/U5A = LED halves of the '
           'optos (secondary side).\n'
           '54 V variant: R27 = 4.87k, R31 = 4.22k, D7 = SMBJ58A.', (33, 44), size=1.0, color=BLUE)
    return S


# =====================================================================================================
def build(outdir):
    sheets = [sheet_power(), sheet_ctrl(), sheet_sec(), sheet_fb()]
    ok = True
    for S in sheets:
        for e in S.finalize():
            print(f'[{S.name}] {e}'); ok = False
    os.makedirs(outdir, exist_ok=True)
    sh = {S.name: S for S in sheets}
    pages = {'power': 2, 'ctrl': 3, 'sec': 4, 'fb': 5}
    bx = {'power': G.SheetBox(sh['power'], (12, 20), (32, 18), pages['power']),
          'ctrl': G.SheetBox(sh['ctrl'], (62, 20), (40, 12), pages['ctrl']),
          'sec': G.SheetBox(sh['sec'], (12, 50), (32, 10), pages['sec']),
          'fb': G.SheetBox(sh['fb'], (62, 50), (40, 10), pages['fb'])}
    RT = G.Sheet('root', 'pcb.kicad_sch', 'root')

    def link(net, a, ea, oa, b, eb, ob, via=()):
        pa = bx[a].pin(net, ea, oa); pb = bx[b].pin(net, eb, ob)
        RT.w(net, pa, *via, pb)
        for p_ in (pa, pb):
            RT.labels.append(dict(net=net, at=p_, side='R', kind='sheetpin', shape=None, size=1.27))
    # Inter-sheet nets are global labels (plain net names, no sheet path): GATE, CS (p.2 <-> p.3), SEC (p.2 -> p.4),
    # VO1 (p.4 -> p.5); every PLAN net carries a global label or power symbol with its PLAN name.
    RT.text('GATE, CS', (47, 25), color=BLUE); RT.text('SEC', (23, 41), color=BLUE)
    RT.text('VO1', (47, 55), color=BLUE)
    for e in RT.finalize():
        print(f'[root] {e}'); ok = False
    for S in sheets:
        G.write_sub(S, ROOT_UUID, os.path.join(outdir, S.fname), DATE, REV)
    RT.text('48V_Supply: isolated 24 V -> 48 V / 1.5 A (72 W) flyback, LM51561, 252 kHz, TDK RM10 transformer.\n'
            'Plan: ../PLAN.md section 6 (netlist) + design-review changes 2026-11-25 (see SCHEMATIC_NOTES.md).',
            (12, 8), size=1.5, color=BLUE)
    RT.text('Sheets: 2 input + primary power stage (+ T1, Y caps) | 3 controller, UVLO, input OVP, opto transistors |\n'
            '4 secondary rectifier + output | 5 TL431 feedback, output OVP, 12 V rail (opto LEDs).\n'
            'Power nets by symbol (global): VIN, PGND (primary); VOUT, SGND, RAIL12 (secondary); VCC (U1).\n'
            'PGND and SGND are separate nets. Only T1, U4, U5, C18, C19 cross the isolation barrier.\n'
            'Fields: LCSC, MPN, JLC_Class (B/P/E), Assembly (JLC | hand). Hand parts are excluded from BOM/CPL.',
            (12, 64), size=1.27, color=BLUE)
    root = G.HEAD(ROOT_UUID, 'A4') + [G.title_block('48V_Supply - isolated 24 V to 48 V / 1.5 A flyback', DATE, REV,
                                                   ('LM51561 flyback, TL431 + opto feedback',)),
                                      ['lib_symbols']]
    root += RT.body('/' + ROOT_UUID)
    root += [bx[k].sexpr(ROOT_UUID) for k in ('power', 'ctrl', 'sec', 'fb')]
    root.append(['sheet_instances', ['path', G.q('/'), ['page', G.q('1')]]])
    root.append(['embedded_fonts', 'no'])
    open(os.path.join(outdir, 'pcb.kicad_sch'), 'w').write(G.dump(root) + '\n')
    intent = collections.defaultdict(set)
    for S in sheets:
        for net, pins in S.intent_pins.items():
            for ref, pin in pins:
                if ref.startswith('#'):
                    continue
                sym = next(s for s in S.syms if s.ref == ref and pin in s.pins)
                k = G.key(sym.pins[pin])
                for n2, p2 in sym.pins.items():
                    if G.key(p2) == k:
                        intent[net].add(f'{ref}.{n2}')
    jdir = HERE if os.path.abspath(outdir) == PCB else outdir     # keep the project folder clean
    json.dump({k: sorted(v) for k, v in intent.items()}, open(os.path.join(jdir, 'intent.json'), 'w'), indent=1)
    seen = set(); plist = []
    for p in PARTS:
        if p['ref'] not in seen:
            seen.add(p['ref']); plist.append(p)
    json.dump(plist, open(os.path.join(jdir, 'parts.json'), 'w'), indent=1)
    return ok


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else PCB
    print('OK' if build(out) else 'ERRORS')
