"""Okapi prototype: put the SC16IS752IBS bridge, the HVQFN32 (Project-Okapi #80), into the schematic.

usage: sch_bridge.py <Hardware/KiCAD-10import directory>

On GPIO_Expander.kicad_sch, in the free block right of the expander, it places U46 (SC16IS752IBS), a crystal
(XTAL2) with two load capacitors (C62, C63) and a decoupling capacitor (C64), and connects every used pin
with a label on the pin end. Unused pins take no-connect flags. On Level_Shifters_Ports.kicad_sch it renames
the UART labels at U29 and U42 so that each sensor bus has its own pair.

Reference numbers start after the parts that v0.8.0 restores (C58 to C61, R88 to R93; Project-Okapi #78).

This is a prototype's schematic: parts joined by labels, to be redrawn with wires and power symbols by hand.
Afterwards: kicad-cli sch upgrade --force on the two sheets, then the three checks.
"""
import os, subprocess, sys, uuid

K = sys.argv[1]
WS = os.path.abspath(os.path.join(K, '..', '..', '..'))
T = os.path.join(WS, 'NW-Tests', 'kicad')
LIB = os.path.join(WS, 'NW-Cold-Silicon', 'nw-cold-silicon.kicad_sym')
SHEET = os.path.join(K, 'GPIO_Expander.kicad_sch')
PORTS = os.path.join(K, 'Level_Shifters_Ports.kicad_sch')
ROOT = os.path.join(K, 'Okapi.kicad_sch')
NS = uuid.uuid5(uuid.NAMESPACE_URL, 'Project-Okapi/prototype/sc16is752-bridge')


def uid(*a):
    return str(uuid.uuid5(NS, '/'.join(str(x) for x in a)))


def n(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def place(name, ref, x, y, value=None):
    cmd = ['python3', os.path.join(T, 'place_symbol.py'), SHEET, ROOT, LIB, 'nw-cold-silicon', name, ref, n(x), n(y)]
    if value is not None:
        cmd += ['--value', value]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def glabel(name, x, y, angle):
    just = 'right' if angle == 180 else 'left'
    fx = x - 4.7345 if angle == 180 else x + 4.7345
    return ('\t(global_label "%s"\n\t\t(shape bidirectional)\n\t\t(at %s %s %d)\n\t\t(fields_autoplaced yes)\n'
            '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n'
            '\t\t(property "Intersheetrefs" "${INTERSHEET_REFS}"\n\t\t\t(at %s %s 0)\n\t\t\t(hide yes)\n\t\t\t(show_name no)\n'
            '\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(justify %s)\n\t\t\t)\n\t\t)\n\t)\n'
            % (name, n(x), n(y), angle, just, uid('gl', name, x, y), n(fx), n(y), just))


def label(name, x, y, angle):
    just = 'right bottom' if angle == 180 else 'left bottom'
    return ('\t(label "%s"\n\t\t(at %s %s %d)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n'
            '\t\t(uuid "%s")\n\t)\n' % (name, n(x), n(y), angle, just, uid('l', name, x, y)))


def nc(x, y):
    return '\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n' % (n(x), n(y), uid('nc', x, y))


# ---- the bridge and its support parts
UX, UY = 195.58, 78.74
SYMBOL = 'SC16IS752IBS'
place(SYMBOL, 'U46', UX, UY)
place('CRYSTAL_SHIELD3.2X2.5', 'XTAL2', 149.86, 121.92, 'open (#80)')
place('C-EUC0402', 'C62', 134.62, 124.46, 'open (#80)')
place('C-EUC0402', 'C63', 167.64, 124.46, 'open (#80)')
place('C-EUC0402', 'C64', 182.88, 124.46, '0.1uF')

G, LOC = 'global', 'local'
NETS = {   # pin name: (net, kind); a pin not named here takes a no-connect flag
    'VDD': ('3V3_AUX', G), 'VSS': ('GND', G),
    'I2C/~{SPI}': ('3V3_AUX', G),      # HIGH selects the I2C-bus interface (data sheet Table 2)
    '~{CS}/A0': ('GND', G), 'SI/A1': ('GND', G),   # A1 and A0 to VSS: 0x9A in Table 32, 0x4D as seven bits
    'SCL/SCLK': ('SCL', G), 'SDA': ('SDA_OB', G),
    '~{RESET}': ('RST', G),            # active LOW, with the board's reset as on the expander U41
    'XTAL1': ('BR_XTAL1', LOC), 'XTAL2': ('BR_XTAL2', LOC),
    'TXA': ('TX_PRIME', G), 'RXA': ('RX_PRIME', G), 'TXB': ('TX_SEC', G), 'RXB': ('RX_SEC', G),
}   # open: SO ("must be left as not connected" in I2C-bus mode), IRQ (no line free, #81), RTS, CTS, GPIO
import re
L = open(LIB, encoding='utf-8').read()
m = re.search(r'^\t\(symbol "' + SYMBOL + r'"\n.*?^\t\)\n', L, re.S | re.M)
pins = re.findall(r'\(pin \w+ \w+\n\t\t\t\t\(at ([-\d.]+) ([-\d.]+) (\d+)\)\n\t\t\t\t\(length [\d.]+\)\n\t\t\t\t\(name "([^"]*)"', m.group(0))
assert len(pins) == 33, len(pins)
add = ''
for px, py, ang, name in pins:
    x, y = UX + float(px), UY - float(py)
    la = 180 if ang == '0' else 0          # a pin drawn pointing right sits on the left side: its label reads leftwards
    if name in NETS:
        net, kind = NETS[name]
        add += glabel(net, x, y, la) if kind == G else label(net, x, y, la)
    else:
        add += nc(x, y)
# crystal: pin 1 at (-2.54, 0), pin 3 at (2.54, 0), the two shield pins stacked at (0, -7.62)
add += label('BR_XTAL1', 149.86 - 2.54, 121.92, 180) + label('BR_XTAL2', 149.86 + 2.54, 121.92, 0)
add += glabel('GND', 149.86, 121.92 + 7.62, 180)
# capacitors: pin 1 at (0, 2.54) above the anchor, pin 2 at (0, -5.08) below it
add += label('BR_XTAL1', 134.62, 124.46 - 2.54, 180) + glabel('GND', 134.62, 124.46 + 5.08, 180)
add += label('BR_XTAL2', 167.64, 124.46 - 2.54, 0) + glabel('GND', 167.64, 124.46 + 5.08, 0)
add += glabel('3V3_AUX', 182.88, 124.46 - 2.54, 0) + glabel('GND', 182.88, 124.46 + 5.08, 0)

s = open(SHEET, encoding='utf-8').read()
assert s.endswith(')\n')
i = len(s) - 2          # before the sheet's closing parenthesis; KiCad orders the items on its re-save
s = s[:i] + add + s[i:]
open(SHEET, 'w', encoding='utf-8').write(s)

# ---- each sensor bus gets its own UART pair at its level shifter
p = open(PORTS, encoding='utf-8').read()
for old, x, y, new in [('TX_EXT', 140.97, 63.5, 'TX_PRIME'), ('RX_EXT', 140.97, 66.04, 'RX_PRIME'),
                       ('TX_EXT', 39.37, 142.24, 'TX_SEC'), ('RX_EXT', 39.37, 139.7, 'RX_SEC')]:
    a = '\t(global_label "%s"\n\t\t(shape bidirectional)\n\t\t(at %s %s 180)\n' % (old, n(x), n(y))
    assert p.count(a) == 1, (old, x, y, p.count(a))
    p = p.replace(a, a.replace('"%s"' % old, '"%s"' % new))
open(PORTS, 'w', encoding='utf-8').write(p)
print('placed U46 (HVQFN32), XTAL2, C62, C63, C64 on GPIO_Expander; renamed four labels on Level_Shifters_Ports')
