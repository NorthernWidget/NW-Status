"""Case 2b: #70 at cold start. U6 (TPS797, core 3V3) feeds the clock's VBAT through D4 (BAT43WS) into
100 uF (#70); the coin cell feeds the same node through 1 kohm and a second BAT43WS.
U6 behavioral from SLVS332J: 3.3 V; output current limit ISC 190 mA typ, 300 mA max (at VO = 0 V; held
constant here, a PROPOSAL); dropout 105 mV typ, 200 mV max at 10 mA, as a resistance of 10.5 ohm (typ).
PG (SLVS332J 6.5): trips at 90 % of VOUT, 2.97 V."""
import numpy as np, spice, margay_v4 as m, itertools, csv
T0 = 0.1e-3
def one(c_rtc, coin, ilim, vrtc0):
    coinline = f"VCOIN coin 0 3.0\nRCOIN coin coinr 1k\nDCOIN coinr vrtc BAT43WS" if coin else ''
    body = f"""
{m.BAT43WS}
* VSYS steps to 4.5 V at T0 (case 2 shows it rises in about 0.2 ms; a step is the harder case for U6)
VSYS vsys 0 PWL(0 0 {T0} 0 {T0+50e-6} 4.5)
BU6 vsys v3v3 I = max(0, min({ilim}, min(V(vsys, v3v3) / 10.5, (3.3 - V(v3v3)) / 0.01)))
C14 v3v3 0 1u
C4 v3v3 0 0.1u
RCORE v3v3 0 384
VID4 v3v3 d4a 0
D4 d4a vrtc BAT43WS
CRTC vrtc 0 {c_rtc}
C19 vrtc 0 0.1u
* DS3231M on VBAT: 3 uA (IBATT, 19-5312) as a resistor at 3 V, PROPOSAL
RCLK vrtc 0 1Meg
{coinline}
.ic v(vrtc)={vrtc0} v(v3v3)=0
"""
    name = f'c5_rtc_c{c_rtc}_coin{int(coin)}_ilim{ilim}_v0{vrtc0}'
    d = spice.run(name, body, '1u 20m 0 5u', ['v(v3v3)', 'v(vrtc)', 'i(vid4)', 'v(vsys)'])
    t = d['time']
    tpg = spice.first_cross(t, d['vv3v3'], 2.97, 'rise', T0) - T0
    return dict(c_rtc=c_rtc, coin=coin, ilim_A=ilim, vrtc_start=vrtc0, t_3v3_to_PG_2p97_ms=tpg * 1e3,
                i_d4_peak_mA=d['ivid4'].max() * 1e3, vrtc_end=d['vvrtc'][-1], v3v3_end=d['vv3v3'][-1]), d
if __name__ == '__main__':
    rows = []
    for c_rtc, coin, ilim, v0 in [('0.1p', False, 0.19, 0), ('50u', False, 0.19, 0), ('100u', False, 0.19, 0),
                                  ('100u', False, 0.05, 0), ('100u', True, 0.19, 2.7), ('50u', True, 0.19, 2.7)]:
        r, d = one(c_rtc, coin, ilim, v0); rows.append(r)
        print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    with open('out/c5_rtc.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
