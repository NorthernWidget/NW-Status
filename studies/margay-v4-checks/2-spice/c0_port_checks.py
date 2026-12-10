"""Port checks: TI's models under ngspice against the datasheet test conditions."""
import numpy as np, spice
rows = []
# LM66100, SLVSEZ8A 6.6: CL 100 nF, RL 1 k, 25 C. tON/tOFF from the CE edge to VOUT 90 % / 10 %
# (the datasheet does not state its measurement points; these are this study's choice).
for vin in (1.8, 3.6, 5.0):
    body = f"""
VIN in 0 {vin}
VCE ce 0 PWL(0 {vin+1} 100u {vin+1} 100.01u 0 300u 0 300.01u {vin+1})
XU ce 0 in nc out st LM66100_TRANS
RL out 0 1k
CL out 0 100n
RST st in 10k
"""
    d = spice.run(f'c0_lm66100_ton_{vin}', body, '0.02u 500u', ['v(out)', 'v(ce)', 'v(st)'])
    t = d['time']
    ton = spice.first_cross(t, d['vout'], 0.9*vin, 'rise', 100e-6) - 100e-6
    toff = spice.first_cross(t, d['vout'], 0.1*vin, 'fall', 300e-6) - 300e-6
    st_hi = spice.first_cross(t, d['vst'], 0.5*vin, 'rise', 100e-6) - 100e-6
    st_lo = spice.first_cross(t, d['vst'], 0.5*vin, 'fall', 300e-6) - 300e-6
    rows.append(('LM66100', vin, ton*1e6, st_hi*1e6, st_lo*1e6))
    print(f'LM66100 VIN={vin} V: tON(CE fall to VOUT 90%)={ton*1e6:.1f} us; ST Hi-Z after {st_hi*1e6:.2f} us; '
          f'CE rise to ST low {st_lo*1e6:.2f} us; VOUT fall to 10% after CE rise {toff*1e6:.1f} us (RC of 1k*100n=100us dominates)')
# LM66100 RON at 200 mA (6.5: 79 mohm typ at 5 V, 91 at 3.6 V)
for vin in (3.6, 5.0):
    body = f"""
VIN in 0 {vin}
XU 0 0 in nc out st LM66100_TRANS
IL out 0 PWL(0 0 50u 0 51u 0.2)
CL out 0 100n
"""
    d = spice.run(f'c0_lm66100_ron_{vin}', body, '0.1u 300u', ['v(out)', 'v(in)'])
    ron = (vin - d['vout'][-1]) / 0.2
    print(f'LM66100 VIN={vin} V: RON at 200 mA = {ron*1e3:.1f} mohm')
# TPS7A0533P: dropout at 200 mA and start-up time (SBVS254D 6.5, 6.6)
body = """
VIN in 0 PWL(0 4.0 1m 4.0 11m 3.2)
XU en 0 in out pad TPS7A0533P_TRANS
VEN en 0 PWL(0 0 0.1m 0 0.101m 3.3)
IL out 0 PWL(0 0 0.9m 0 0.91m 0.2)
CO out 0 4.7u
"""
d = spice.run('c0_tps7a05_dropout', body, '1u 12m', ['v(out)', 'v(in)'])
t = d['time']
tdo = spice.first_cross(t, d['vout'], 3.3*0.95, 'fall', 1e-3)
vin_at = np.interp(tdo, t, d['vin'])
print(f'TPS7A0533P model: VOUT = 95% of 3.3 V at VIN = {vin_at:.3f} V, dropout {1e3*(vin_at-3.135):.0f} mV at 200 mA '
      f'(datasheet DBV max 212 mV -40..85 C, 235 mV -40..125 C)')
body = """
VIN in 0 4.5
XU en 0 in out pad TPS7A0533P_TRANS
VEN en 0 PWL(0 0 0.1m 0 0.10001m 3.3)
RL out 0 330
CO out 0 1u
"""
d = spice.run('c0_tps7a05_tstr', body, '1u 4m', ['v(out)'])
tstr = spice.first_cross(d['time'], d['vout'], 0.95*3.3, 'rise', 0.1e-3) - 0.1e-3
print(f'TPS7A0533P model: start-up EN to 95% = {tstr*1e3:.2f} ms (datasheet tSTR 1.5 typ, 2.8 max ms, at VOUT 1.8 V)')
# TPS22917, SLVSDW8B 7.6: VIN 5 V, CL 1 uF, RL 10 ohm, 25 C. tON from ON high to VOUT 90 % (this study's choice
# of points); datasheet: CT open 100 us; CT >= 100 pF 4 us/pF; SRON 2300 (mV/us)*pF; tR 1.8 us/pF.
for ct, tend in (('', '1m'), ('1000p', '10m'), ('10n', '80m')):
    ctline = f'CCT ct in {ct}' if ct else ''
    body = f"""
VIN in 0 5
VON on 0 PWL(0 0 10u 0 10.01u 5)
XU ct 0 on qod in out TPS22917_TRANS
{ctline}
RL out 0 10
CL out 0 1u
"""
    d = spice.run(f'c0_tps22917_ton_{ct or "open"}', body, '0.1u ' + tend, ['v(out)'])
    t = d['time']; v = d['vout']
    ton = spice.first_cross(t, v, 4.5, 'rise', 10e-6) - 10e-6
    t10 = spice.first_cross(t, v, 0.5, 'rise', 10e-6); t90 = spice.first_cross(t, v, 4.5, 'rise', 10e-6)
    sr = np.max(np.gradient(v, t))
    pf = {'': None, '1000p': 1000, '10n': 10000}[ct]
    exp = '100 us' if pf is None else f'{4*pf/1e3:.0f} ms tON, {1.8*pf/1e3:.1f} ms tR, SR {2300/pf*1e3:.0f} mV/ms'
    print(f'TPS22917 CT={ct or "open"}: tON to 90% {ton*1e3:.3f} ms, 10-90% rise {(t90-t10)*1e3:.3f} ms, '
          f'max slew {sr/1e3:.2f} V/ms  (datasheet: {exp})')
