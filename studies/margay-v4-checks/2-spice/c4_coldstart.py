"""Case 2: battery only, pack connected to a dead board: inrush into C12 and the VSYS bulk through U_B
(body diode, then FET). Limits: LM66100 SLVSEZ8A 6.1, ID,PLS 2.5 A (<=0.1 ms, 2 % duty... body diode, 0.2 % duty),
ISW,PLS 2.5 A (<=120 ms, 2 % duty). The pack's resistance and lead inductance are swept (both PROPOSALS)."""
import numpy as np, spice, margay_v4 as m, itertools, csv
T0 = 0.1e-3
def one(vbat, rbat, lbat, csys, u7='ti', lm='beh'):
    p = dict(lm=lm, vbat=vbat, r_bat=rbat, l_bat=lbat, c_sys=csys, usb_ctl='0 0 1 0', u7=u7,
             bat_ctl=f'0 0 {T0} 0 {T0+1e-9} 1', i_core=8.6e-3, i_aux=21.4e-3, pc6='0 0 1 0',
             ics='v(vsys)=0 v(vbatp)=0 v(v3aux)=0')  # dead board: start from 0 V (model leaks pull it negative otherwise)
    name = f'c4_coldstart_{vbat}_r{rbat}_l{lbat}_{csys}_u7{u7}_lm{lm}'
    d = spice.run(name, m.build(p), '0.05u 1.5m 0 0.2u', ['v(vsys)', 'v(vbatp)', 'i(vibat)', 'i(viub)', 'v(ceb)', 'v(v3aux)'])
    # TI's LM66100 model throws sub-nanosecond spikes (hundreds of amperes, VSYS jumping volts for ~50 ps) as VIN
    # crosses its POR region; they carry no charge. Peaks are therefore taken from 1-us moving averages on a
    # uniform 10-ns grid (the averaging window is this study's choice).
    tg = np.arange(T0, d['time'][-1], 10e-9)
    k = np.ones(100) / 100
    ib = np.convolve(np.interp(tg, d['time'], d['iviub']), k, 'same')
    ip = np.convolve(np.interp(tg, d['time'], d['ivibat']), k, 'same')
    vs = np.convolve(np.interp(tg, d['time'], d['vvsys']), k, 'same')
    vb = np.interp(tg, d['time'], d['vvbatp'])
    t = tg
    ipk = ib.max(); tpk = t[np.argmax(ib)]
    over = np.sum(ib > 2.5) * 10e-9
    t90 = spice.first_cross(t, vs, 0.9 * vbat, 'rise', T0) - T0
    vbmax = np.convolve(vb, k, 'same').max()
    return dict(vbat=vbat, rbat=rbat, lbat=lbat, csys=csys, u7=u7, lm=lm, i_peak_A=ipk, t_peak_us=(tpk - T0) * 1e6,
                t_above_2p5A_us=over * 1e6, q_uC=np.trapz(ib, t) * 1e6, i_pack_peak_A=ip.max(),
                vbatp_max_1us=vbmax, vsys_90pct_us=t90 * 1e6), d

def safe(*a, **k):
    try:
        return one(*a, **k)
    except RuntimeError:
        return one(*a, u7='beh', **k)
if __name__ == '__main__':
    rows = []
    for vbat, rbat, lbat, csys in itertools.product((4.8, 5.4), (0.1, 0.25, 0.75), ('1p', '1u'), ('70u', '200u')):
        r, d = safe(vbat, rbat, lbat, csys)
        try:
            rt, _ = safe(vbat, rbat, lbat, csys, lm='ti')
            r['TI_i_peak_A'] = rt['i_peak_A']; r['TI_t_above_2p5A_us'] = rt['t_above_2p5A_us']
        except RuntimeError:
            r['TI_i_peak_A'] = float('nan'); r['TI_t_above_2p5A_us'] = float('nan')
        rows.append(r)
        print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    with open('out/c4_coldstart.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
