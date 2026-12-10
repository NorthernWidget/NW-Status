"""Case 5: the risks the studies flag.
 5a chatter between a fresh alkaline pack and a weak USB port (margay-power-path-lm66100.md, 'Against fresh batteries');
 5b USB attach with no battery: charge drawn above 100 mA (USB 2.0 7.2.4.1 as read in margay-power-path-decision.md 7);
 5c the pack pulled while running on it, no USB: VSYS ramp-down against TPS7A05 8.1.3 (IN at least 10 ms below 15 C)
    and 7.3.5 (VEN must not exceed VIN)."""
import numpy as np, spice, margay_v4 as m, csv, sys
from c1_unplug import LOADS
def fmt(r): return ', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items())
def run_safe(name, p, *a, **k):
    try:
        return spice.run(name + '_u7ti', m.build(p), *a, **k), 'ti'
    except RuntimeError:
        q = dict(p); q['u7'] = 'beh'
        return spice.run(name + '_u7beh', m.build(q), *a, **k), 'beh'

def chatter(vbat, vusb, load, ct='100n'):
    ic, ia, iv = LOADS[load]
    ctf = float(ct[:-1]) * {'n': 1e-9, 'u': 1e-6}[ct[-1]]
    # ramp started 0.3 V below the pack at 1 ms (as in c2_plugin.py), then 30 ms beyond the end of the ramp
    sr = 2.3e-6 / ctf; tdel = 2.2e-6 * ctf / 1e-12
    t_en = 1e-3 - tdel - (vbat - 0.3) / sr
    tend = 1e-3 + (vusb - vbat + 0.3) / sr + 30e-3
    p = dict(lm='beh', vbat=vbat, vusb=vusb, r_usb=0.5, r_bat=0.75, i_core=ic, i_aux=ia, i_vs=iv, c_ct=ct, c_sys='47u',
             t_en=t_en)
    d, u7 = run_safe(f'c6a_chatter_{vbat}_{vusb}_{load.split()[0]}mA', p, f'1u {tend} 0 5u',
                     ['v(vsys)', 'v(sta)', 'i(vibat)', 'i(viusb)', 'v(vusb_ss)', 'v(vbatp)'])
    t = d['time']; st = d['vsta'] > 1.0
    n_sw = int(np.sum(st[1:] != st[:-1]))
    late = t > tend - 25e-3
    return dict(vbat_oc=vbat, vusb_src=vusb, load=load, u7=u7, st_A_transitions=n_sw,
                final_source='USB' if st[-1] else 'battery', vsys_last25ms_min=d['vvsys'][late].min(),
                vsys_last25ms_max=d['vvsys'][late].max(), i_usb_end_mA=d['iviusb'][-1] * 1e3,
                i_bat_end_mA=d['ivibat'][-1] * 1e3), d

def attach_nobat(ct, csys):
    ctf = float(ct[:-1]) * {'p': 1e-12, 'n': 1e-9, 'u': 1e-6}[ct[-1]]
    tend = 1e-3 + 4.4e-6 * ctf / 1e-12 + 20e-3
    p = dict(lm='beh', vbat=0.0, bat_ctl='0 0 1 0', c_ct=ct, c_sys=csys, usb_ctl='0 0 1m 0 1.00001m 1', t_en=1e-3,
             i_core=8.6e-3, i_aux=21.4e-3, pc6='0 0 1 0', ics='v(vsys)=0 v(vbatp)=0 v(v3aux)=0')
    d, u7 = run_safe(f'c6b_attach_nobat_ct{ct}_{csys}', p, f'1u {tend} 0 {max(1e-6, tend/20000)}',
                     ['v(vsys)', 'i(vusbsrc)', 'v(vusb)', 'v(vusb_ss)'])
    t = d['time']; i = -d['ivusbsrc']; a = t > 1e-3
    q_over = np.trapz(np.where(i[a] > 0.1, i[a], 0), t[a])
    t34 = spice.first_cross(t, d['vvsys'], 3.4, 'rise', 1e-3) - 1e-3
    return dict(c_ct=ct, csys=csys, u7=u7, i_usb_peak_mA=i[a].max() * 1e3, q_above_100mA_uC=q_over * 1e6,
                vusb_min=d['vvusb'][a].min(), t_vsys_3p4V_ms=t34 * 1e3), d

def pack_pulled(load, csys, aux_on=True):
    ic, ia, iv = LOADS[load]
    if not aux_on:
        ia = 1e-9
    p = dict(vbat=4.5, r_bat=0.75, usb_ctl='0 0 1 0', i_core=ic, i_aux=ia, i_vs=iv, c_sys=csys,
             bat_ctl='0 1 1m 1 1.000001m 0', pc6='0 3.3 1 3.3' if aux_on else '0 0 1 0')
    tend = 1e-3 + 0.2
    for u7 in ('ti', 'beh'):
        p['u7'] = u7
        body = m.build(p)
        # PC6 follows the core 3V3, which U6 makes from VSYS (behavioral, as in c5_rtc.py)
        body = body.replace('VPC6 pc6 0 PWL(0 3.3 1 3.3)', 'BPC6 pc6 0 V = V(v3v3)')
        body += ('\nBU6 vsys v3v3 I = max(0, min(0.19, min(V(vsys, v3v3) / 10.5, (3.3 - V(v3v3)) / 0.01)))'
                 '\nC14 v3v3 0 1.1u\nRU6L v3v3 0 1Meg\n')
        body = body.replace(f"BCORE vsys 0 I = {ic} * min(1, max(V(vsys), 0) / 2)",
                            'BCORE v3v3 0 I = %g * min(1, max(V(v3v3), 0) / 2)' % ic)
        try:
            d = spice.run(f'c6c_pack_pulled_{load.split()[0]}mA_{csys}_aux{int(aux_on)}_u7{u7}', body,
                          f'1u {tend} 0 20u', ['v(vsys)', 'v(en7)', 'v(v3aux)', 'v(v3v3)'])
            break
        except RuntimeError:
            continue
    t = d['time']; v = d['vvsys']; v0 = np.interp(0.99e-3, t, v)
    t90 = spice.first_cross(t, v, 0.9 * v0, 'fall', 1e-3); t10 = spice.first_cross(t, v, 0.1 * v0, 'fall', 1e-3)
    t13 = spice.first_cross(t, v, 1.3, 'fall', 1e-3)   # TPS7A05 UVLO, rising 1.3 V typ (6.5)
    a = t > 1e-3
    return dict(load=load, csys=csys, aux_on=aux_on, u7=u7, vsys_start=v0, fall_90_10_ms=(t10 - t90) * 1e3,
                fall_to_uvlo_1p3V_ms=(t13 - 1e-3) * 1e3, max_ven_minus_vin_mV=(d['ven7'][a] - v[a]).max() * 1e3), d

if __name__ == '__main__':
    which = sys.argv[1]
    rows = []
    if which == 'a':
        for vbat, vusb, load in [(4.95, 4.9, '210 mA'), (4.95, 4.9, '30 mA'), (4.95, 4.75, '210 mA'), (4.8, 4.9, '210 mA'),
                                 (5.4, 5.0, '210 mA'), (4.95, 5.0, '210 mA')]:
            r, d = chatter(vbat, vusb, load); rows.append(r); print(fmt(r), flush=True)
    if which == 'b':
        for ct, csys in [('100n', '200u'), ('10n', '200u'), ('100p', '200u'), ('100p', '70u')]:
            r, d = attach_nobat(ct, csys); rows.append(r); print(fmt(r), flush=True)
    if which == 'c':
        for load, csys, aux in [('30 mA', '70u', True), ('30 mA', '200u', True), ('210 mA', '70u', True),
                                ('710 mA', '70u', True), ('30 mA', '70u', False)]:
            r, d = pack_pulled(load, csys, aux); rows.append(r); print(fmt(r), flush=True)
    with open(f'out/c6{which}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
