import sys, xml.etree.ElementTree as ET
B = ET.parse(sys.argv[1]).getroot()
for s in B.iter('signal'):
    if s.get('name') in sys.argv[2:]:
        print('==', s.get('name'), [(c.get('element'), c.get('pad')) for c in s.findall('contactref')])
        for v in s.findall('via'): print('   via', v.get('x'), v.get('y'), 'drill', v.get('drill'), v.get('extent'))
        L = {}
        for w in s.findall('wire'): L[w.get('layer')] = L.get(w.get('layer'), 0) + 1
        print('   wires per layer', L)
