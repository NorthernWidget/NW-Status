"""Eagle .brd pad, via, and element positions. Usage: python3 -I brd.py BRD [refs...]"""
import sys, math, xml.etree.ElementTree as ET
B = ET.parse(sys.argv[1]).getroot()
libs = {}
for lib in B.iter('library'):
    for pk in lib.iter('package'):
        libs[(lib.get('name'), pk.get('name'))] = pk
def rot(r):
    r = r or 'R0'; m = 'M' in r; a = float(r.replace('M','').replace('S','').replace('R',''))
    return m, a
def place(e, x, y):
    m, a = rot(e.get('rot'))
    if m: x = -x
    t = math.radians(a)
    return float(e.get('x')) + x*math.cos(t) - y*math.sin(t), float(e.get('y')) + x*math.sin(t) + y*math.cos(t)
# pad -> signal
padnet = {}
for s in B.iter('signal'):
    for c in s.findall('contactref'):
        padnet[(c.get('element'), c.get('pad'))] = s.get('name')
elems = {e.get('name'): e for e in B.iter('element')}
def pads(ref):
    e = elems[ref]; pk = libs[(e.get('library'), e.get('package'))]
    m, a = rot(e.get('rot'))
    out = []
    for p in list(pk.iter('smd')) + list(pk.iter('pad')):
        X, Y = place(e, float(p.get('x')), float(p.get('y')))
        layer = ('Bottom' if m else 'Top') if p.tag == 'smd' else 'TH'
        out.append((p.get('name'), round(X,3), round(Y,3), layer, p.get('dx'), p.get('dy'), padnet.get((ref, p.get('name')))))
    return e, out
if __name__ == '__main__':
    for ref in sys.argv[2:]:
        e, out = pads(ref)
        print(f"{ref} value={e.get('value')} pkg={e.get('package')} at ({e.get('x')},{e.get('y')}) rot={e.get('rot')}")
        for o in sorted(out, key=lambda o: (len(o[0]), o[0])): print('   pad', o)
