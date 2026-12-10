"""Case 1: USB unplugged with the battery present, at the logger's loads. Also writes c1_unplug.csv."""
import numpy as np, spice, margay_v4 as m, itertools, csv, sys
T0 = 1e-3            # unplug instant
FLOOR = 3.512        # TPS7A05 3.3 V + 212 mV max dropout at 200 mA, DBV, -40..85 C (SBVS254D 6.5)
LOADS = {  # name: (core, aux, vs) in A; margay-power-path-decision.md 3 and 6
    '30 mA': (8.6e-3, 21.4e-3, 0.0), '210 mA': (8.6e-3, 201.4e-3, 0.0), '710 mA': (8.6e-3, 201.4e-3, 0.5)}
def one(vbat, load, csys, rbat=0.75, save=None, u7='ti', lm='ti'):
    ic, ia, iv = LOADS[load]
    p = dict(vbat=vbat, c_sys=csys, r_bat=rbat, i_core=ic, i_aux=ia, i_vs=iv, u7=u7, lm=lm, usb_ctl=f'0 1 {T0} 1 {T0+1e-8} 0')
    itot = ic + ia + iv
    tend = T0 + min(0.2, max(3e-3, 1.0 * float(csys[:-1]) * 1e-6 * 2.0 / itot))
    name = save or f'c1_unplug_{vbat}_{load.split()[0]}mA_{csys}_r{rbat}_u7{u7}_lm{lm}'
    d = spice.run(name, m.build(p), f'0.2u {tend} 0 1u', ['v(vsys)', 'v(vusb)', 'v(vusb_ss)', 'v(vbatp)', 'v(v3aux)',
                  'i(vibat)', 'i(viusb)', 'v(sta)', 'v(ceb)'])
    t = d['time']; after = t >= T0
    v = d['vvsys']; ib = d['ivibat']; iu = d['iviusb']
    t_offA = spice.first_cross(t, d['vsta'], 1.0, 'fall', T0)
    t_onB = spice.first_cross(t, ib, 0.5 * itot, 'rise', T0)   # U_B's FET on: battery carries half the load
    v_at_off = np.interp(t_offA, t, v) if np.isfinite(t_offA) else np.nan
    vmin = v[after].min(); tmin = t[after][np.argmin(v[after])]
    below = np.trapz((v[after] < FLOOR).astype(float), t[after])
    vbat_ss = d['vvbatp'][-1]
    return dict(vbat=vbat, load=load, csys=csys, rbat=rbat, u7=u7, lm=lm,
                t_unplug_to_Aoff_us=(t_offA - T0) * 1e6, t_Aoff_to_Bon_us=(t_onB - t_offA) * 1e6, v_at_Bon=np.interp(t_onB, t, v),
                v_at_Aoff=v_at_off, vsys_min=vmin, droop_mV=(v_at_off - vmin) * 1e3, t_below_floor_us=below * 1e6,
                v3aux_min=d['vv3aux'][after].min(), vbatp_end=vbat_ss, vsys_end=v[-1],
                i_into_battery_max_mA=max(0, -ib.min()) * 1e3, i_back_to_usb_max_mA=max(0, -iu.min()) * 1e3,
                ib_peak_mA=ib[after].max() * 1e3), d
def safe(*a, **k):
    """TI U7 model first, behavioral U7 if it does not converge."""
    try:
        return one(*a, **k)
    except RuntimeError:
        return one(*a, u7='beh', **k)

if __name__ == '__main__':
    # Primary: behavioral LM66100 (converges everywhere). Cross-check: TI's LM66100 model where it converges.
    rows = []
    for vbat, load, csys in itertools.product((3.8, 4.0, 4.2, 4.5), LOADS, ('47u', '70u', '100u')):
        r, _ = safe(vbat, load, csys, lm='beh')
        try:
            rt, _ = safe(vbat, load, csys, lm='ti')
            for k in ('t_Aoff_to_Bon_us', 'vsys_min', 'droop_mV', 'v3aux_min', 'u7'):
                r['TI_' + k] = rt[k]
        except RuntimeError:
            for k in ('t_Aoff_to_Bon_us', 'vsys_min', 'droop_mV', 'v3aux_min', 'u7'):
                r['TI_' + k] = float('nan') if k != 'u7' else 'no convergence'
        rows.append(r)
        print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    with open('out/c1_unplug.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
