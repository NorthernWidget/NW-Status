"""Small driver: write a netlist, run ngspice in batch, read vectors back with wrdata."""
import os, re, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
NGSPICE = '/home/awickert/anaconda3/envs/ngspice/bin/ngspice'
MODELS = os.environ.get('MODELDIR', '/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/models')
LM66100 = MODELS + '/lm66100/LM66100_PSPICE_TRANS/LM66100_TRANS.lib'
TPS7A05 = MODELS + '/tps7a0533/TPS7A0533P_TRANS.lib'
TPS22917 = MODELS + '/tps22917/TPS22917_TRANS.LIB'

OPTIONS = '.options reltol=1e-3 itl4=100'

FALLBACKS = ['.options reltol=1e-3 itl4=100 gminsteps=50 srcsteps=50', '.options method=gear reltol=1e-3 itl4=100 gminsteps=50 srcsteps=50']

def run(name, body, tran, vectors, extra_control='', lm_lib=None):
    """body: circuit lines. tran: '.tran' arguments. vectors: list of ngspice expressions.
    If the default options fail to converge, retry with FALLBACKS; the options used are written in the
    netlist and returned in d.options (a string)."""
    cir = os.path.join(HERE, 'netlists', name + '.cir')
    dat = os.path.join(HERE, 'out', name + '.dat')
    log = os.path.join(HERE, 'out', name + '.log')
    for opt in [OPTIONS] + FALLBACKS:
        txt = ['* ' + name, '.include ' + os.path.join(HERE, 'zx_ngspice.lib'),
               '.include ' + (lm_lib or LM66100), '.include ' + TPS7A05_PATCHED, '.include ' + TPS22917_PATCHED, body,
               opt, '.tran ' + tran, '.control', 'set wr_singlescale', 'set wr_vecnames',
               'run', extra_control, 'wrdata ' + dat + ' ' + ' '.join(vectors), '.endc', '.end']
        open(cir, 'w').write('\n'.join(txt) + '\n')
        if os.path.exists(dat):
            os.remove(dat)
        try:
            r = subprocess.run([NGSPICE, '-b', cir], cwd=HERE, capture_output=True, text=True, timeout=TIMEOUT)
            out = r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            out = 'TIMEOUT'
        open(log, 'w').write(out)
        if os.path.exists(dat) and 'aborted' not in out and 'TIMEOUT' != out:
            d = np.genfromtxt(dat, names=True)
            os.remove(dat)
            OPTS_USED[name] = opt
            return d
    raise RuntimeError('ngspice failed for %s, see %s' % (name, log))

OPTS_USED = {}
TIMEOUT = 40

def first_cross(t, y, level, direction, t0=0.0):
    """First time after t0 that y crosses level going 'rise' or 'fall' (linear interpolation)."""
    m = t >= t0
    tt, yy = t[m], y[m]
    if direction == 'rise':
        idx = np.where((yy[:-1] < level) & (yy[1:] >= level))[0]
    else:
        idx = np.where((yy[:-1] > level) & (yy[1:] <= level))[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    return tt[i] + (level - yy[i]) * (tt[i+1] - tt[i]) / (yy[i+1] - yy[i])

# TPS7A0533P patched copy, two changes, both stated in the report:
# (1) TI's model carries a 1 Mohm EN-to-GND resistor (R_R10) that the datasheet does not have
#     (SBVS254D gives EN only IEN = 10 nA typ, and 7.3.5 says nothing of a pull-down); raised to
#     1 Tohm so the model does not supply #73's pull-down by itself.
# (2) Its generic subcircuits share names with different contents in the LM66100 file
#     (COMPHYS_BASIC_GEN, INV_DELAY_BASIC_GEN, ...); ngspice keeps the first definition, so each is
#     renamed with a _T7 suffix here to keep TI's own TPS7A05 contents.
TPS7A05_PATCHED = os.path.join(MODELS, 'tps7a0533', 'TPS7A0533P_TRANS_patched.lib')
s = open(TPS7A05).read()
assert s.count('R_R10         EN GND  1E6') == 1
s = s.replace('R_R10         EN GND  1E6', 'R_R10         EN GND  1E12')
for n in ['COMPHYS_BASIC_GEN', 'INV_DELAY_BASIC_GEN', 'BUF_DELAY_BASIC_GEN', 'AND2_BASIC_GEN',
          'SRLATCHRHP_BASIC_GEN', 'BUF_BASIC_GEN', 'D_D1']:
    s = re.sub(r'\b' + n + r'\b', n + '_T7', s, flags=re.I)
open(TPS7A05_PATCHED, 'w').write(s)

# TPS22917 patched copy: CRLF to LF, and its generic subcircuit and model names renamed with an
# _S22 suffix for the same name-collision reason. No change to any value.
TPS22917_PATCHED = os.path.join(MODELS, 'tps22917', 'TPS22917_TRANS_patched.lib')
s = open(TPS22917, encoding='latin-1').read().replace('\r\n', '\n')
for n in ['COMPHYS_BASIC_GEN', 'INV_DELAY_BASIC_GEN', 'BUF_DELAY_BASIC_GEN', 'AND2_BASIC_GEN', 'OR2_BASIC_GEN',
          'NOR2_BASIC_GEN', 'NAND2_BASIC_GEN', 'INV_BASIC_GEN', 'COMP_BASIC_GEN', 'RISING_ONESHOT', 'one_shot',
          'SRLATCHRHP_BASIC_GEN', 'BUF_BASIC_GEN', 'D_D1', 'RVAR', 'DD', 'PMOS01', 'NMOS01', 'DD1']:
    s = re.sub(r'\b' + n + r'\b', n + '_S22', s, flags=re.I)
open(TPS22917_PATCHED, 'w').write(s)

def lm66100_st_delay(delay_us):
    """What-if copy of TI's LM66100 model with ST's fixed 1 us delay (X_U870 INV_DELAY ... DELAY=1U) changed.
    Used only to bracket the unknown silicon timing of ST against the FET; never as the reference."""
    out = os.path.join(MODELS, 'lm66100', f'LM66100_TRANS_st{delay_us}us.lib')
    s = open(LM66100).read()
    assert s.count('VTHRESH=0.5 DELAY=1U') == 1
    open(out, 'w').write(s.replace('VTHRESH=0.5 DELAY=1U', f'VTHRESH=0.5 DELAY={delay_us}U'))
    return out
