"""Port check of the behavioral LM66100 against SLVSEZ8A 6.6 (same bench as c0_port_checks.py)."""
import numpy as np, spice
for vin in (1.8, 3.6, 5.0):
    body = f"""
.include {spice.HERE}/lm66100_beh.lib
VIN in 0 {vin}
VCE ce 0 PWL(0 {vin+1} 100u {vin+1} 100.01u 0 300u 0 300.01u {vin+1})
XU ce 0 in nc out st LM66100_BEH
RL out 0 1k
CL out 0 100n
RST st in 10k
"""
    d = spice.run(f'c0b_beh_ton_{vin}', body, '0.02u 500u', ['v(out)', 'v(st)'])
    t = d['time']
    ton = spice.first_cross(t, d['vout'], 0.9 * vin, 'rise', 100e-6) - 100e-6
    st_hi = spice.first_cross(t, d['vst'], 0.5 * vin, 'rise', 100e-6) - 100e-6
    st_lo = spice.first_cross(t, d['vst'], 0.5 * vin, 'fall', 300e-6) - 300e-6
    print(f'LM66100_BEH VIN={vin} V: tON {ton*1e6:.1f} us; ST Hi-Z after {st_hi*1e6:.2f} us; ST low after {st_lo*1e6:.2f} us')
for vin in (3.6, 5.0):
    body = f"""
.include {spice.HERE}/lm66100_beh.lib
VIN in 0 {vin}
XU 0 0 in nc out st LM66100_BEH
IL out 0 PWL(0 0 150u 0 151u 0.2)
CL out 0 100n
RST st 0 1G
"""
    d = spice.run(f'c0b_beh_ron_{vin}', body, '0.1u 300u', ['v(out)'])
    print(f'LM66100_BEH VIN={vin} V: RON at 200 mA = {(vin - d["vout"][-1]) / 0.2 * 1e3:.1f} mohm')
body = f"""
.include {spice.HERE}/lm66100_beh.lib
VIN in 0 3.6
VCE ce 0 5
XU ce 0 in nc out st LM66100_BEH
VO out 0 3.0
RST st 0 1G
"""
d = spice.run('c0b_beh_vfwd', body.replace('VO out 0 3.0', 'IL out 0 10m\nCL out 0 1n'), '0.1u 50u', ['v(out)'])
print(f'LM66100_BEH body diode at 10 mA: VFWD = {3.6 - d["vout"][-1]:.3f} V')
