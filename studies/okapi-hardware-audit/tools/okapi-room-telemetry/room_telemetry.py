# Okapi: room on today's board for the parts that the telemetry-socket and serial-bridge issues add
# (Project-Okapi #62, #79, #80 and the line-budget, session-end issues). Top side only: Okapi is single-sided.
# Board: Okapi.kicad_pcb from Project-Okapi (see SOURCE_COMMIT). Uses place07.py's occupancy and search unchanged.
# For each part it searches twice: "as routed" (new pads clear every existing track, via and pad by 0.15 mm),
# then "courtyard only" (a place exists if Andy reroutes the tracks under it). It prints both, and the
# distance from the chosen place to the nearest copper of each net the part needs.
# Run: PARTS=parts.json python3 room_telemetry.py <scenario>      scenario: tssop | qfn
import sys, json, pcbnew, numpy as np
import place07 as P

STOCK = '/usr/share/kicad/footprints/Package_SO.pretty'
_io = pcbnew.PCB_IO_KICAD_SEXPR()
_orig = P.fpgeom
def fpgeom(name, rot):
    if name.startswith('STOCK:'):
        f = _io.FootprintLoad(STOCK, name[6:]); f.SetOrientationDegrees(rot)
        cy = f.GetCourtyard(pcbnew.F_CrtYd)
        c = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
        body = [pcbnew.ToMM(v) for v in (c.GetX(), c.GetY(), c.GetRight(), c.GetBottom())]
        pads = [[pcbnew.ToMM(v) for v in (q.GetX(), q.GetY(), q.GetRight(), q.GetBottom())] for q in (p.GetBoundingBox() for p in f.Pads())]
        return body, pads, bool(cy.OutlineCount())
    return _orig(name, rot)
P.fpgeom = fpgeom

def nearest(net, x, y):
    pts = P.netpoints(net)
    return float(np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - y))) if len(pts) else float('nan')

scenario = sys.argv[1]
BRIDGE = {'tssop': ('STOCK:TSSOP-28_4.4x9.7mm_P0.65mm', 'SC16IS752IPW, TSSOP-28'),
          'qfn': ('MLF32-5X5', 'SC16IS752IBS, HVQFN-32 5 x 5 mm (nw-cold-silicon MLF32-5X5 as stand-in)')}[scenario]
IC1_UART1 = (146.2, 107.9)     # between IC1 pads 11 (RXD1) and 12 (TXD1)
U8 = (140.5, 84.0)             # TPL5111, the telemetry timer
SOCKET_ARM = (160.0, 97.0)     # below MS1's pad row, where the UART and module lines arrive
# (label, reference, footprint, target, radius, nets it needs)
PARTS = [
 ('#80', 'U_BRIDGE', BRIDGE[0], IC1_UART1, 30, ['SDA_OB', 'SCL', '3V3_AUX', 'TX_EXT', 'RX_EXT'], BRIDGE[1]),
 ('#80', 'Y_BRIDGE', 'CRYSTAL_3.2X2.5_4-SMD', 'BRIDGE', 10, [], 'crystal for the bridge, if it is not clocked externally (ESTIMATE of package)'),
 ('#80', 'C_BR1', 'C0402', 'BRIDGE', 8, [], 'bridge decoupling'),
 ('#80', 'C_BR2', 'C0402', 'BRIDGE', 10, [], 'crystal load capacitor'),
 ('#80', 'C_BR3', 'C0402', 'BRIDGE', 10, [], 'crystal load capacitor'),
 ('lines', 'U_EXP2', 'QFN24', U8, 30, ['SDA_OB', 'SCL', '3V3_CORE', 'WD_DONE', 'PARTICLE_3V3'], 'second MCP23018, as U41'),
 ('lines', 'C_EXP2', 'C0402', 'EXP2', 8, [], 'second expander decoupling'),
 ('#62', 'U_TR4', 'RGY_S-PVQFN-N14', SOCKET_ARM, 25, ['TX', 'RX', 'PARTICLE_RTS', 'PARTICLE_CTS', 'PARTICLE_GPIO', 'PARTICLE_3V3', '3V3_CORE'], 'TXS0104 for the module lines, as U29'),
 ('#62', 'U_TR2', 'DQM_R-PX2SON-N8', 'TR4', 12, [], 'TXS0102 for the fifth line (RX), as U34'),
 ('end', 'R_DONE', 'R0402', (141.46, 82.63), 10, ['WD_DONE'], 'series part of the OR onto WD_DONE at U8 pin 4'),
]
placed = {}
out = []
for label, ref, fp, tgt, r, nets, why in PARTS:
    if isinstance(tgt, str):
        key = {'BRIDGE': 'U_BRIDGE', 'EXP2': 'U_EXP2', 'TR4': 'U_TR4'}[tgt]
        if key not in placed:
            print(f'{label:6} {ref:9} skipped: {key} has no place'); continue
        tgt = placed[key]
    asr = P.search(fp, tgt, 'F', r, True)
    crt = P.search(fp, tgt, 'F', r, False)
    use = asr or crt
    if not use:
        print(f'{label:6} {ref:9} NO PLACE within {r} mm of ({tgt[0]:.1f}, {tgt[1]:.1f}) | {why}')
        out.append([label, ref, fp, None, None, None, None, why]); continue
    P.commit(use)
    placed[ref] = (use[3], use[4])
    a = f'as routed at ({asr[3]:.2f}, {asr[4]:.2f}), {asr[0]:.2f} mm from target' if asr else 'as routed: no place'
    c = f'courtyard only at ({crt[3]:.2f}, {crt[4]:.2f}), {crt[0]:.2f} mm from target' if crt else 'courtyard only: no place'
    print(f'{label:6} {ref:9} {a} | {c} | {why}')
    for n in nets:
        print(f'         nearest {n:14} copper to the place used: {nearest(n, use[3], use[4]):5.2f} mm')
    out.append([label, ref, fp, bool(asr), use[3], use[4], round(use[0], 2), why])
json.dump(out, open(f'placed_{scenario}.json', 'w'), indent=1)
