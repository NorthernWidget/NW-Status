"""Okapi prototype: search routing orders for the bridge's nets with router.py on its fine grid.

usage: order_search.py <unrouted board.kicad_pcb> <out dir> [trials] [seed]

router.py routes one connection at a time and never moves what it has laid, so the order decides what
completes. This tries random orders of the jobs below from the same unrouted board, saves each trial's
board, and prints which jobs failed. SCL and SDA_OB are left out: they found no route on an empty window.
KiCad's DRC on the project's own copy is the judge of the trial that is kept.
"""
import os, random, sys
import pcbnew
from router import Router

src, out = sys.argv[1], sys.argv[2]
trials = int(sys.argv[3]) if len(sys.argv) > 3 else 20
random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
os.makedirs(out, exist_ok=True)
JOBS = {
    'RST': ('attach', 'RST', ['U46.2']),
    'X1': ('join', '/GPIO_Expander/BR_XTAL1', None),
    'X2': ('join', '/GPIO_Expander/BR_XTAL2', None),
    'TX': ('join', 'TX_PRIME', None),
    'RX': ('join', 'RX_PRIME', None),
    'V28': ('attach', '3V3_AUX', ['U46.28']),
    'V13': ('attach', '3V3_AUX', ['U46.13']),
    'V5': ('attach', '3V3_AUX', ['U46.5', 'U46.6']),
    'VC': ('attach', '3V3_AUX', ['C64.1']),
}
GND = ['U46.TH', 'U46.12', 'U46.21', 'U46.29', 'U46.7', 'U46.8', 'C64.2', 'XTAL2.2', 'XTAL2.4', 'C62.2', 'C63.2']
best = None
for k in range(trials):
    order = list(JOBS)
    random.shuffle(order)
    b = pcbnew.LoadBoard(src)
    r = Router(b, (118.0, 94.0, 152.0, 128.0), grid=0.025, b_cost=1.2, via_cost=1.5, turn_cost=0.05)
    r.margin = 0.006
    bad = []
    for j in order:
        kind, net, pads = JOBS[j]
        try:
            r.join(net) if kind == 'join' else r.attach(net, pads)
        except (RuntimeError, AssertionError):
            bad.append(j)
    for p in GND:               # ground last, pad by pad, since one blocked pad must not stop the others
        try:
            r.attach('GND', [p])
        except (RuntimeError, AssertionError):
            bad.append('G:' + p)
    b.Save(os.path.join(out, 'trial%02d.kicad_pcb' % k))
    print(k, ' '.join(order), '| failed:', ' '.join(bad) or 'none', flush=True)
    if best is None or len(bad) < best[0]:
        best = (len(bad), k)
    if not bad:
        break
print('best trial:', best[1], 'with', best[0], 'failed')
