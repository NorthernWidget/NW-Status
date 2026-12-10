"""Representative waveforms, re-run and plotted to plots/*.png."""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import c1_unplug, c2_plugin, c3_enable, c4_coldstart, c6_risks
plt.rcParams.update({'font.size': 10, 'axes.labelweight': 'bold', 'lines.linewidth': 1.8})

def two(t, top, bot, ylab_top, ylab_bot, title, fn, xlab='Time (µs)', tscale=1e6):
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.5, 6), sharex=True)
    for y, lab, sty in top:
        a.plot(t * tscale, y, sty, label=lab)
    for y, lab, sty in bot:
        b.plot(t * tscale, y, sty, label=lab)
    a.set_ylabel(ylab_top); b.set_ylabel(ylab_bot); b.set_xlabel(xlab)
    a.legend(frameon=False, fontsize=8); b.legend(frameon=False, fontsize=8); a.set_title(title, fontsize=10)
    fig.tight_layout(); fig.savefig('plots/' + fn, dpi=130); plt.close(fig)

# 1: unplug, 4.2 V pack, 210 mA, 47 uF effective
r, d = c1_unplug.safe(4.2, '210 mA', '47u', lm='beh')
t = d['time'] - c1_unplug.T0; w = (t > -50e-6) & (t < 400e-6)
two(t[w], [(d['vvsys'][w], 'VSYS', 'k-'), (d['vvusb'][w], 'VUSB', 'k--'), (d['vvbatp'][w], 'VBAT+', '0.5'),
           (d['vv3aux'][w], '3V3_AUX', 'k:'), (np.full(w.sum(), 3.512), 'TPS7A05 floor 3.512 V', '0.7')],
    [(d['ivibat'][w] * 1e3, 'out of the pack', 'k-'), (d['iviusb'][w] * 1e3, 'through U_A', '0.5')],
    'Voltage (V)', 'Current (mA)', 'USB unplugged at t = 0; 4.2 V pack (0.75 Ω), 210 mA, 47 µF effective on VSYS',
    'case1_unplug_4p2V_210mA_47uF.png')
# 1b/4: plug-in, 4.5 V pack, 210 mA, behavioral LM66100 (TI's model does not converge here) and the 40 us ST what-if
for st in (None, 40):
    r, d = c2_plugin.safe(4.2, '210 mA', '47u', st_delay=st, lm='beh')
    t = d['time']; tc = t - (c2_plugin.T0 + r['t_ramp_from_vbat_minus_0p3_to_handover_ms'] * 1e-3)
    w = (tc > -50e-6) & (tc < 150e-6)
    two(tc[w], [(d['vvsys'][w], 'VSYS', 'k-'), (d['vvusb_ss'][w], 'VUSB_SS', 'k--'), (d['vvbatp'][w], 'VBAT+', '0.5'),
                (d['vsta'][w], 'ST of U_A', 'k:')],
        [(d['ivibat'][w] * 1e3, 'out of the pack (negative: into it)', 'k-'), (d['iviusb'][w] * 1e3, 'through U_A', '0.5')],
        'Voltage (V)', 'Current (mA)',
        f'USB plugged in (C_CT 0.1 µF ramp); 4.2 V pack, 210 mA; ' + ('TI model, ST delayed to 40 µs (what-if)' if st else 'behavioral LM66100, tST 1 µs'),
        f'case1b_plugin_4p2V_210mA_st{st or 1}us.png')
# 2: cold start
r, d = c4_coldstart.safe(4.8, 0.25, '1p', '200u')
t = d['time'] - c4_coldstart.T0; w = (t > -10e-6) & (t < 500e-6)
two(t[w], [(d['vvsys'][w], 'VSYS', 'k-'), (d['vvbatp'][w], 'VBAT+', '0.5')],
    [(d['iviub'][w], 'through U_B', 'k-'), (np.full(w.sum(), 2.5), 'LM66100 pulsed limit 2.5 A', '0.6')],
    'Voltage (V)', 'Current (A)', 'Pack connected at t = 0: 4.8 V, 0.25 Ω, no lead inductance, 200 µF on VSYS',
    'case2_coldstart_4p8V_0p25ohm_200uF.png')
# 3: enable
r, d = c3_enable.one('100k', '0.1u')
t = d['time']
fig, a = plt.subplots(figsize=(7.5, 3.6))
a.plot(t * 1e3, d['vpc6'], '0.6', label='PC6'); a.plot(t * 1e3, d['ven'], 'k-', label='U7 EN')
a.plot(t * 1e3, d['vv3aux'], 'k:', label='3V3_AUX')
a.axhline(0.9, color='0.8', lw=1); a.axhline(0.4, color='0.8', lw=1)
a.set_xlim(0, 70); a.set_xlabel('Time (ms)'); a.set_ylabel('Voltage (V)'); a.legend(frameon=False, fontsize=8)
a.set_title('U7 EN with 10 kΩ, 0.1 µF (#71) and 100 kΩ (#73): low at 1 ms, high at 20 ms, PC6 released at 40 ms', fontsize=9)
fig.tight_layout(); fig.savefig('plots/case3_enable_10k_0p1uF_100k.png', dpi=130); plt.close(fig)
print('plots done')
