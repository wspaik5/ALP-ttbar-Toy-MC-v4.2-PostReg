#!/usr/bin/env python3
"""Logic tests for the v4.2 runner (no registered seed is generated)."""
import os, sys, json, hashlib
import numpy as np

_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _DIR)
import run_v42_prereg as R

N = 0
FAILED = []


def check(name, cond):
    global N
    N += 1
    print(f"[{'PASS' if cond else 'FAIL'}] {name}")
    if not cond:
        FAILED.append(name)


def md5(f):
    return hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()


# ── published inputs ──
check('v4.1b runner MD5', md5('run_v41b_prereg.py') == R.R41B_MD5)
check('v4.1b templates MD5', md5('v41b_prereg_templates.csv') == R.TPL41B_MD5)
pub = json.load(open(os.path.join(_DIR, 'v41b_prereg_results.json')))
check('G0 thresholds equal the published v4.1b L0 thresholds',
      pub['analysis']['thresholds']['L0,0'] == R.G0_THRESHOLDS[0] and
      pub['analysis']['thresholds']['L0,100'] == R.G0_THRESHOLDS[100])
check('G0 seeds are published v4.1b evaluation seeds', set(R.G0_SEEDS) <= set(range(700, 800)))

# ── grid and seeds ──
check('k grid', R.K_GRID == (0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 4.0))
check('k = 1 (published toy) in the grid', 1.0 in R.K_GRID)
check('collapse point beyond the degeneracy value', R.K_COLLAPSE > (R.HALF_SPACING - 0.65) / 2)
check('overlay values', R.XS == (0, 100))
check('single variant L0', R.VARIANT == 'L0')
check('evaluation seeds 900-999', R.EVAL_SEEDS == list(range(900, 1000)))
check('calibration seeds 1000-1049', R.CAL_SEEDS == list(range(1000, 1050)))
check('evaluation and calibration disjoint', not set(R.EVAL_SEEDS) & set(R.CAL_SEEDS))
check('registered seeds disjoint from all earlier seeds',
      not (set(R.EVAL_SEEDS) | set(R.CAL_SEEDS)) & R.EARLIER)
check('pilot seeds counted as earlier', set(R.PILOT_SEEDS + R.PILOT_CAL) <= R.EARLIER)
check('v4.1b seeds counted as earlier', set(range(700, 850)) <= R.EARLIER)
check('floor 0.05 and sensitivities 0.02, 0.10', R.FLOOR == 0.05 and R.FLOOR_SENS == (0.02, 0.10))
check('bootstrap 200 replicates, seed 42201', R.N_BOOT == 200 and R.BOOT_SEED == 42201)
check('bootstrap seed differs from v4.1b', R.BOOT_SEED != R.B.BOOT_SEED)
check('toy statistic unchanged (16000 toys, seed 7261)', R.B.N_TOYS == 16000 and R.B.TOY_SEED == 7261)

# ── resolution scale ──
rng = np.random.default_rng(1)
z = rng.uniform(10, 180, 1000); sz = rng.uniform(0.5, 1.0, 1000)
s = dict(z=z, zm=z + rng.normal(0, 1, 1000) * sz, sz=sz, m=rng.uniform(0, 0.06, 1000), w=np.ones(1000),
         base=np.ones(1000, bool))
check('k = 1 returns the same object (bit-for-bit identity)', R.scale_sample(s, 1.0) is s)
s2 = R.scale_sample(s, 2.0)
check('k = 2 doubles sigma_z', np.allclose(s2['sz'], 2 * sz))
check('k = 2 doubles the residual with the same draw', np.allclose(s2['zm'] - z, 2 * (s['zm'] - z)))
check('k = 2 keeps the pull distribution', np.allclose((s2['zm'] - z) / s2['sz'], (s['zm'] - z) / sz))
check('scaling leaves mass, weight and true z untouched',
      s2['m'] is s['m'] and s2['w'] is s['w'] and s2['z'] is s['z'] and s2['base'] is s['base'])
check('scaling does not modify the input', np.array_equal(s['sz'], sz))
ctx = dict(conv=s, sig=s, tau0=1.0)
check('scale_ctx k = 1 identity', R.scale_ctx(ctx, 1.0) is ctx)
c2 = R.scale_ctx(ctx, 2.0)
check('scale_ctx keeps tau0', c2['tau0'] == 1.0 and c2['conv'] is not s)

# ── degeneracy of the near window (VELO module bands) ──
R.set_state('L0')
bz, hw = R.B.endcap_sim.DISK_Z, R.B.endcap_sim.DISK_HW
grid = np.linspace(25.0, 162.5, 20001)          # between the first and last module


def near_cov(sig):
    return np.mean(np.any(np.abs(grid[:, None] - bz) <= hw + 2 * sig, axis=1))


check('VELO geometry installed: 13 bands', len(bz) == 13)
check('near window does not cover the module region at sigma_z = 1 mm', near_cov(1.0) < 0.5)
check('near window covers the module region at sigma_z = 2.8 mm', near_cov(2.8) > 0.999)
check('near window covers the module region at sigma_z = 4 mm', near_cov(4.0) == 1.0)

# ── predictions and verdict ──
ids = [p[0] for p in R.PREDICTIONS]
check('seven predictions', ids == ['C1', 'C2', 'C3', 'C4', 'S1', 'S2', 'D1'])
check('core set', R.CORE == ('C1', 'C2', 'C3', 'C4'))


def mk(status):
    return [dict(id=i, status=status.get(i, 'CONFIRMED')) for i in ids]


G = dict(g0=dict(passed=True), g1=dict(passed=True))
check('all core confirmed -> SUPPORTED', R.verdict(G, mk({})) == 'SUPPORTED')
check('C1 refuted -> NOT SUPPORTED', R.verdict(G, mk({'C1': 'REFUTED'})) == 'NOT SUPPORTED')
check('C2 refuted -> PARTIAL', R.verdict(G, mk({'C2': 'REFUTED'})) == 'PARTIAL')
check('secondary refuted only -> SUPPORTED', R.verdict(G, mk({'S1': 'REFUTED', 'S2': 'REFUTED'})) == 'SUPPORTED')
check('core NOT EVALUABLE -> INDETERMINATE', R.verdict(G, mk({'C3': 'NOT EVALUABLE'})) == 'INDETERMINATE')
check('gate failure -> NOT EVALUATED',
      R.verdict(dict(g0=dict(passed=False), g1=dict(passed=True)), mk({})).startswith('NOT EVALUATED'))
pe = R.evaluate(None, False)
check('no gates -> every prediction NOT EVALUATED', all(p['status'] == 'NOT EVALUATED' for p in pe))

# a synthetic result, to exercise every criterion
cells, bt = {}, {}
for k in R.K_GRID:
    for x in R.XS:
        r = 0.70 + 0.12 * k if k <= 1 else 0.95
        cells[R.cell(k, x)] = dict(R_cat=r, R_null=0.95, near_frac_sig_base=0.95 if k == 4.0 else 0.4, R_released=2.0)
for k, x in R.BOOT_CELLS:
    d = cells[R.cell(k, x)]['R_null'] - cells[R.cell(k, x)]['R_cat']
    bt[R.cell(k, x)] = dict(hi95=cells[R.cell(k, x)]['R_cat'] + 0.05, D_lo95=d - (0.05 if x == 100 else 0.20))
res = dict(cells=cells, bootstrap=bt)
st = {p['id']: p['status'] for p in R.evaluate(res, True)}
check('synthetic: all core confirmed', all(st[c] == 'CONFIRMED' for c in R.CORE))
check('synthetic: S1, S2, D1 confirmed', st['S1'] == st['S2'] == st['D1'] == 'CONFIRMED')
cells[R.cell(4.0, 100)]['R_cat'] = 0.90
check('synthetic: gain beyond the artefact at k = 4 refutes C3',
      {p['id']: p['status'] for p in R.evaluate(res, True)}['C3'] == 'REFUTED')
cells[R.cell(4.0, 100)]['R_cat'] = 0.95
bt[R.cell(1.0, 100)]['D_lo95'] = 0.0
check('synthetic: D lower bound = 0 refutes C1 (strict)',
      {p['id']: p['status'] for p in R.evaluate(res, True)}['C1'] == 'REFUTED')
bt[R.cell(1.0, 0)]['D_lo95'] = 0.0
check('synthetic: D lower bound = 0 confirms S2 (inclusive)',
      {p['id']: p['status'] for p in R.evaluate(res, True)}['S2'] == 'CONFIRMED')
bt[R.cell(1.0, 100)]['D_lo95'] = None
check('failed bootstrap -> NOT EVALUABLE', {p['id']: p['status'] for p in R.evaluate(res, True)}['C1'] == 'NOT EVALUABLE')
check('bootstrap cells cover every bootstrap criterion', set(R.BOOT_CELLS) == {(0.25, 100), (0.5, 100), (1.0, 100), (1.0, 0)})

src = open(os.path.join(_DIR, 'run_v42_prereg.py')).read()
check('R_null recomputed in every bootstrap replicate on the same drawn seeds', "keys.append(('bnull', c, j))" in src)
check('D = R_null - R_cat per replicate', "else b - a for a, b in zip(r, rn)" in src)

print(f"\n{N - len(FAILED)}/{N} passed")
sys.exit(1 if FAILED else 0)
