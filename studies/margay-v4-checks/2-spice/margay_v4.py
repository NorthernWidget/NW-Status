"""The proposed Margay v4 power path (Project-Margay #66, #70, #71, #73), as a parametrized netlist.

Every element and value below names where it comes from. 'PROPOSAL' marks a value this study chose.
"""
import numpy as np, spice

BAT43WS = ('.model BAT43WS D(IS=7.9u N=2.31 RS=1.98 CJO=10p BV=30)'
           '  * fitted to DS30100 Rev.15 maxima: 0.33 V at 2 mA, 0.45 V at 15 mA, 1.0 V at 200 mA')

TPS22917_BEH = """
* TPS22917 behavioral (TI's model, run under ngspice, missed the datasheet's turn-on by 4-7x; see report).
* SLVSDW8B, VIN = 5 V: tON = 4 us/pF * CT, tR = 1.8 us/pF * CT, SRON = 2300 (mV/us)*pF / CT,
* RON 80 mohm typ (25 C), VIH(ON) 1 V min. Model: after ON and VIN exceed 1 V, wait (tON - tR), then let the
* output follow a ramp at SRON through RON. Bidirectional when on (RCB acts only above IRCB = 0.5 A typ,
* which no case here reaches; the reverse current is reported instead).
.subckt TPS22917_BEH in out on params: ct=100n ron=0.08 ten=-1
* ten: the time ON and VIN rise above 1 V (set by the caller for each scenario; -1 = on long before t = 0)
Ben en 0 V = (V(on) > 1.0 && V(in) > 1.0) ? 1 : 0
Bramp r 0 V = max(0, 2.3e-6/{ct} * (time - {ten} - 2.2e-6*{ct}/1e-12))
* forward-only while ramping, with a 1 mV soft corner (sqrt form) in place of max(x,0) for convergence
Bsw in out I = (V(en) > 0.5) ? ((V(r) >= V(in)) ? V(in,out)/{ron} : (min(V(in), V(r)) - V(out) + sqrt((min(V(in), V(r)) - V(out))^2 + 1e-6))/(2*{ron})) : 0
.ends TPS22917_BEH
"""

def build(p):
    """p: dict of parameters (see DEFAULTS). Returns netlist body text."""
    q = dict(DEFAULTS); q.update(p)
    L = []
    a = L.append
    a(BAT43WS)
    a(TPS22917_BEH)
    # --- USB source and the VUSB node (ahead of the soft-start) ---
    # Source: 5.0 V behind 0.5 ohm of port and cable (margay-vmain-switchover.md: ASSUMED there, to be measured).
    a(f"VUSBSRC usbsrc 0 {q['vusb']}")
    a(f"VUSBCTL usbctl 0 PWL({q['usb_ctl']})")
    a(f"SUSB usbsrc vusb usbctl 0 SWUSB")
    a(f".model SWUSB SW(VT=0.5 VH=0.1 RON={q['r_usb']} ROFF=1e9)")
    # C6 4.7 uF X7R, about 2.7 uF at 5 V (margay-power-path-decision.md 8), C5 0.1 uF, R21 10k (netlist).
    a(f"C6 vusb 0 {q['c_vusb']}")
    a("C5 vusb 0 0.1u")
    a("R21 vusb 0 10k")
    # FT231X through D1: 8 mA nominal operating current (FT231X datasheet v1.6, sec. 6), as 5 V / 8 mA. PROPOSAL.
    a("RFTDI vusb 0 625")
    # U_SS TPS22917, ON tied to VUSB, CT to VIN (C_CT 0.1 uF, decided 2026-11-10).
    a(f"XUSS vusb vusb_ss vusb TPS22917_BEH params: ct={q['c_ct']} ten={q['t_en']}")
    a(f"CUSS vusb_ss 0 {q['c_uss']}")   # VUSB_SS: no capacitor in #66; parasitic stand-in, PROPOSAL
    a("VIUSB vusb_ss vusb_ssa 0")       # current from the soft-start into U_A (negative = back toward USB)
    # --- Battery: open-circuit voltage behind its internal resistance, connected by a switch at t_bat ---
    a(f"VBATOC batoc 0 {q['vbat']}")
    a(f"RBAT batoc batl {q['r_bat']}")   # pack resistance; 0.75 ohm ASSUMED in margay-vmain-switchover.md
    a(f"LBAT batl batr {q['l_bat']}")    # lead inductance, PROPOSAL (0 = none)
    a(f"VBATCTL batctl 0 PWL({q['bat_ctl']})")
    a("SBAT batr batsw batctl 0 SWBAT")
    a(".model SWBAT SW(VT=0.5 VH=0.1 RON=1m ROFF=1e9)")
    a("VIBAT batsw vbatp 0")             # current out of the pack (negative = into the pack)
    a("C12 vbatp 0 1u")                  # C12 1 uF on VBAT+ (netlist)
    # Bleeds, 10 Mohm (PROPOSAL, numerical only): TI's LM66100 model forces 0.1 uA out of VIN at any voltage,
    # which drives an unsourced node to tens of volts negative. 0.45 uA at 4.5 V, negligible beside every load here.
    a("RBLB vbatp 0 10Meg")
    a("RBLS vsys 0 10Meg")
    a("RBLU vusb_ss 0 10Meg")
    # --- The LM66100 pair, SLVSEZ8A Figure 17 as adapted in #66 (TI model LM66100_TRANS, pins CE GND IN N_C OUT ST) ---
    lm = 'LM66100_TRANS' if q['lm'] == 'ti' else 'LM66100_BEH'
    if q['lm'] != 'ti':
        a('.include ' + spice.HERE + '/lm66100_beh.lib')
    th = '' if q['lm'] == 'ti' else f" params: von={q['von']} voff={q['voff']}"
    a(f"XUA cea 0 vusb_ssa nca vsys sta {lm}{th}")
    a("RCEA cea vbatp 10k")              # R_CE, 10k (#66)
    a("RPU sta vusb_ss 10k")             # R_PU to VUSB_SS (decision 8)
    a("RCEB ceb sta 10k")                # R_CE, 10k (#66)
    a("VIUB vbatp vbub 0")               # current into U_B's VIN (negative = out of U_B into VBAT+)
    a(f"XUB ceb 0 vbub ncb vsys stb {lm}{th}")
    a("RSTB stb 0 1G")                   # U_B's ST to GND or a spare pin: left as a flag, unloaded here
    a("Rnca nca 0 1G")
    a("Rncb ncb 0 1G")
    # --- VSYS: two GRM31CR61A107MEA8L; effective value swept; ESR 5 mohm PROPOSAL ---
    a(f"CSYS vsys csys_esr {q['c_sys']}")
    a("RSYS csys_esr 0 5m")
    # Core: U6 TPS797 (3.3 V, 50 mA) as a current sink from VSYS, I_in ~ I_out (its IQ is 1.2 uA).
    a(f"BCORE vsys 0 I = {q['i_core']} * min(1, max(V(vsys), 0) / 2)")
    # Vs: U11 MIC94090 from VSYS via JP2 pin 1 (decision 6), as a current sink when on.
    a(f"BVS vsys 0 I = {q['i_vs']} * min(1, max(V(vsys), 0) / 2)")
    # 3V3_AUX: U7 TPS7A0533P (TI model, patched copy: no EN pull-down, renamed subcircuits).
    if q['u7'] == 'ti':
        a("XU7 en7 0 vsys v3aux pad7 TPS7A0533P_TRANS")
    else:
        # Behavioral U7 from SBVS254D, used only where TI's model fails to converge (stated per run):
        # regulates 3.3 V; dropout as a resistance, 212 mV / 200 mA = 1.06 ohm (DBV max, -40..85 C, 6.5);
        # EN on above VEN(HI) 0.9 V, off below VEN(LO) 0.4 V (hysteresis held in node u7on); 120 ohm
        # active discharge when off (7.3.2); no reverse current (input current is never negative).
        a("Bu7on u7s 0 V = V(en7) > 0.9 ? 1 : (V(en7) < 0.4 ? 0 : (V(u7on) > 0.5 ? 1 : 0))")
        a("Ru7s u7s u7on 1k")
        a("Cu7s u7on 0 1n")
        a("Bu7 vsys v3aux I = V(u7on) > 0.5 ? max(0, min(V(vsys, v3aux) / 1.06, (3.3 - V(v3aux)) / 0.01)) : 0")
        a("Bu7pd v3aux 0 I = V(u7on) > 0.5 ? 0 : V(v3aux) / 120")
        a("Ru7en en7 0 1e12")
    a("C15 v3aux 0 4.7u")
    a("C16 v3aux 0 0.1u")
    a(f"RAUX v3aux 0 {3.3 / q['i_aux']}")
    # U7 enable: PC6 through R_EN (#71) with C_EN (#71) and R_PD (#73).
    a(f"VPC6 pc6 0 PWL({q['pc6']})")
    a(f"REN pc6 en7 {q['r_en']}")
    a(f"CEN en7 0 {q['c_en']}")
    a(f"RPD en7 0 {q['r_pd']}")
    if q['ics']:
        a('.ic ' + q['ics'])
    return '\n'.join(L)

DEFAULTS = dict(
    vusb=5.0, r_usb=0.5, usb_ctl='0 1 1 1', c_vusb='2.7u', c_ct='100n', t_en=-1, c_uss='1n', lm='ti', von=-0.150, voff=0.035,
    vbat=4.5, r_bat=0.75, l_bat='1p', bat_ctl='0 1 1 1',
    c_sys='47u', i_core=8.6e-3, i_vs=0.0, i_aux=21.4e-3,
    pc6='0 3.3 1 3.3', r_en='10k', c_en='0.1u', r_pd='100k', u7='ti', ics='')
