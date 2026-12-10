"""Case 3: U7 (TPS7A05) enable network of #71 (R_EN 10k, C_EN 0.1 uF) and #73 (R_PD to GND), checked against
SBVS254D 8.1.3 (below 15 C, EN ramp-down at least 100 us) and 6.5 (VEN(HI) 0.9 V min, VEN(LO) 0.4 V max).
PC6 is an ideal 0/3.3 V source that can also be released (Hi-Z, as during reset and the bootloader)."""
import numpy as np, spice, csv, itertools
def one(r_pd, c_en):
    pd = f'RPD en 0 {r_pd}' if r_pd else ''
    body = f"""
VSYS vsys 0 4.5
* PC6 drive level: 3.3 V until 1 ms, 0 V until 20 ms, 3.3 V until 40 ms, then released (Hi-Z) at 40 ms
VDRV drv 0 PWL(0 3.3 1m 3.3 1.0001m 0 20m 0 20.0001m 3.3)
VREL rel 0 PWL(0 1 40m 1 40.0001m 0)
SREL drv pc6 rel 0 SWREL
.model SWREL SW(VT=0.5 VH=0.1 RON=25 ROFF=1e12)
REN pc6 en 10k
CEN en 0 {c_en}
{pd}
XU7 en 0 vsys v3aux pad TPS7A0533P_TRANS
C15 v3aux 0 4.8u
RAUX v3aux 0 154
"""
    name = f'c3_enable_pd{r_pd or "none"}_c{c_en}'
    d = spice.run(name, body, '1u 400m 0 20u', ['v(en)', 'v(v3aux)', 'v(pc6)'])
    t = d['time']; e = d['ven']
    vhi = np.interp(0.9e-3, t, e)
    t04 = spice.first_cross(t, e, 0.4, 'fall', 1e-3) - 1e-3
    t90 = spice.first_cross(t, e, 0.9 * vhi, 'fall', 1e-3); t10 = spice.first_cross(t, e, 0.1 * vhi, 'fall', 1e-3)
    tr09 = spice.first_cross(t, e, 0.9, 'rise', 20e-3) - 20e-3
    vhi2 = np.interp(39.9e-3, t, e)
    trel = spice.first_cross(t, e, 0.4, 'fall', 40e-3)
    trel = trel - 40e-3 if np.isfinite(trel) else np.nan
    return dict(r_pd=r_pd or 'none', c_en=c_en, ven_high=vhi, fall_to_0p4_us=t04 * 1e6, fall_90_10_us=(t10 - t90) * 1e6,
                rise_to_0p9_us=tr09 * 1e6, released_fall_to_0p4_ms=trel * 1e3, ven_400ms_after_release=e[-1]), d
if __name__ == '__main__':
    rows = []
    for r_pd, c_en in itertools.product((None, '100k', '1Meg'), ('0.1u', '0.05u')):
        r, d = one(r_pd, c_en); rows.append(r)
        print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    with open('out/c3_enable.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
