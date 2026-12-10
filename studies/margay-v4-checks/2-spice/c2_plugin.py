"""Case 1b and 4: USB plugged in with the battery present (soft-started through the TPS22917)."""
import numpy as np, spice, margay_v4 as m, itertools, csv
from c1_unplug import LOADS, FLOOR
T0 = 1e-3
def one(vbat, load, csys, c_ct='100n', st_delay=None, rbat=0.75, vusb=5.0, u7='ti', lm='beh'):
    ic, ia, iv = LOADS[load]
    ctf = float(c_ct[:-1]) * {'n': 1e-9, 'u': 1e-6}[c_ct[-1]]
    tdel = 2.2e-6 * ctf / 1e-12; sr = 2.3e-6 / ctf
    # The soft-start ramp is started 0.3 V below the pack (r_ic), so the run covers the handover and not the
    # 220-ms delay and the ramp below it, which carry no load (VUSB_SS has 10 pF and the R_PU path only).
    v_start = vbat - 0.3
    t_en = T0 - tdel - v_start / sr
    tend = T0 + 0.7 / sr + 3e-3   # to 0.4 V above the pack, plus 3 ms: past the handover
    p = dict(vbat=vbat, c_sys=csys, r_bat=rbat, i_core=ic, i_aux=ia, i_vs=iv, c_ct=c_ct, t_en=t_en, vusb=vusb, u7=u7, lm=lm,
             usb_ctl='0 1 1 1')
    lib = spice.lm66100_st_delay(st_delay) if (st_delay and lm == 'ti') else None
    name = f'c2_plugin_{vbat}_{load.split()[0]}mA_{csys}_ct{c_ct}' + (f'_st{st_delay}us' if st_delay else '') + f'_u7{u7}_lm{lm}'
    d = spice.run(name, m.build(p), f'1u {tend} 0 2u', ['v(vsys)', 'v(vusb)', 'v(vusb_ss)', 'v(vbatp)', 'v(v3aux)',
                  'i(vibat)', 'i(viusb)', 'v(sta)', 'v(ceb)', 'i(vusbsrc)'], lm_lib=lib)
    t = d['time']; itot = ic + ia + iv
    v = d['vvsys']; ib = d['ivibat']; iu = d['iviusb']
    t_stA = spice.first_cross(t, d['vsta'], 0.5 * vbat, 'rise', T0)       # U_A enabled (ST Hi-Z)
    t_Aon = spice.first_cross(t, iu, 0.9 * itot, 'rise', T0)              # U_A carrying 90 % of the load
    t_Boff = spice.first_cross(t, ib, 0.1 * itot, 'fall', T0)             # battery below 10 % of the load
    w = (t > t_stA - 200e-6) & (t < t_stA + 500e-6) if np.isfinite(t_stA) else t > T0
    v_before = np.interp(t_stA - 50e-6, t, v) if np.isfinite(t_stA) else np.nan
    i_usb_peak = -d['ivusbsrc'][t > T0].min()   # after T0: the VUSB caps' own charge is not in the run
    return dict(vbat=vbat, load=load, csys=csys, c_ct=c_ct, u7=u7, lm=lm, st_delay_us=st_delay or 1.0,
                t_ramp_from_vbat_minus_0p3_to_handover_ms=(t_stA - T0) * 1e3, vusb_ss_at_handover=np.interp(t_stA, t, d['vvusb_ss']),
                vsys_before=v_before, vsys_min=v[w].min(), dip_mV=(v_before - v[w].min()) * 1e3,
                t_Boff_after_ST_us=(t_Boff - t_stA) * 1e6, t_Aon_after_ST_us=(t_Aon - t_stA) * 1e6,
                t_below_floor_us=np.trapz((v[t > T0] < FLOOR).astype(float), t[t > T0]) * 1e6,
                i_into_battery_max_mA=max(0.0, -ib[t > T0].min()) * 1e3,
                q_into_battery_uC=np.trapz(np.clip(-ib[t > T0], 0, None), t[t > T0]) * 1e6,
                i_usb_peak_mA=i_usb_peak * 1e3, vsys_end=v[-1]), d
def safe(*a, **k):
    try:
        return one(*a, **k)
    except RuntimeError:
        return one(*a, u7='beh', **k)
if __name__ == '__main__':
    # Behavioral LM66100 (tST 1 us, as SLVSEZ8A and TI's model). Bracket: TI's model with ST delayed 40 us (what-if).
    rows = []
    for vbat, load in itertools.product((3.8, 4.2, 4.5), LOADS):
        r, _ = safe(vbat, load, '47u'); rows.append(r)
        print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    for vbat, load in itertools.product((3.8, 4.5), ('30 mA', '210 mA')):
        try:
            r, _ = safe(vbat, load, '47u', st_delay=40, lm='ti'); rows.append(r)
            print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
        except RuntimeError:
            print('no convergence: TI model, ST 40 us', vbat, load, flush=True)
    r, _ = safe(4.2, '210 mA', '47u', c_ct='10n'); rows.append(r)
    print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    with open('out/c2_plugin.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def thresholds():
    """Case 4/5: the plug-in handover at the datasheet's threshold limits (behavioral LM66100 only)."""
    rows = []
    for vbat, load, von, voff in [(4.2, '210 mA', -0.150, 0.035), (4.2, '210 mA', -0.080, 0.0), (4.2, '30 mA', -0.080, 0.0),
                                  (4.2, '210 mA', -0.250, 0.080), (3.8, '210 mA', -0.080, 0.0)]:
        ic, ia, iv = LOADS[load]
        ctf = 1e-7; sr = 2.3e-6 / ctf; tdel = 2.2e-6 * ctf / 1e-12
        t_en = T0 - tdel - (vbat - 0.3) / sr
        tend = T0 + 0.7 / sr + 3e-3
        p = dict(lm='beh', von=von, voff=voff, vbat=vbat, c_sys='47u', r_bat=0.75, i_core=ic, i_aux=ia, i_vs=iv,
                 c_ct='100n', t_en=t_en, usb_ctl='0 1 1 1')
        name = f'c2t_plugin_{vbat}_{load.split()[0]}mA_von{von}_voff{voff}'
        try:
            d = spice.run(name, m.build(p), f'1u {tend} 0 2u', ['v(vsys)', 'v(sta)', 'i(vibat)', 'i(viusb)', 'v(vusb_ss)', 'v(vbatp)'])
        except RuntimeError:
            try:
                p['u7'] = 'beh'
                d = spice.run(name + '_u7beh', m.build(p), f'1u {tend} 0 2u', ['v(vsys)', 'v(sta)', 'i(vibat)', 'i(viusb)', 'v(vusb_ss)', 'v(vbatp)'])
            except RuntimeError:
                print('no convergence', name, flush=True); continue
        t = d['time']; st = d['vsta'] > 1.0
        edges = np.where(st[1:] != st[:-1])[0]
        t1 = t[edges[0]] if len(edges) else np.nan; tl = t[edges[-1]] if len(edges) else np.nan
        r = dict(vbat=vbat, load=load, von_mV=von * 1e3, voff_mV=voff * 1e3, rbat_x_i_mV=0.75 * sum(LOADS[load]) * 1e3,
                 st_A_edges=len(edges), cycling_ms=(tl - t1) * 1e3, vsys_min=d['vvsys'][t > T0].min(),
                 t_below_floor_us=np.trapz((d['vvsys'] < FLOOR).astype(float), t) * 1e6,
                 i_into_battery_max_mA=max(0, -d['ivibat'].min()) * 1e3, final_on='USB' if st[-1] else 'battery')
        rows.append(r); print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    with open('out/c2_thresholds.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
