#!/usr/bin/env python3
"""v4.2 resolution reference (unregistered seed 0 only; no category ratio is computed).

Records, for the base-selected samples of the published toy (k = 1):
  * the per-event sigma_z of the toy,
  * the e+e- opening angle alpha and the track pT,
  * the free two-track vertex resolution of a field-free VELO in the estimate of
    Ilten, Thaler, Williams, Xue, arXiv:1509.06765, Eq. (B4):
        sigma_z ~ sqrt(sigma_IP(e+)^2 + sigma_IP(e-)^2) / alpha,
    with the Run 3 impact-parameter resolution of their Eq. (B1),
        sigma_IP = (11.0 + 13.1 GeV / pT) um,
  * the fraction of the module region (z = 25-162.5 mm) inside the near window, as a function
    of a common sigma_z.
Writes v42_resolution_reference.json.
"""
import os, sys, json
import numpy as np

_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _DIR)
import run_v42_prereg as R

PCT = [5, 25, 50, 75, 95]


def main():
    R.set_state('L0')
    ctx = R.R33.make_context(0)
    out = dict(seed=0, note='unregistered seed 0; base-selected candidates; k = 1', samples={})
    for name in ('sig', 'conv'):
        s = ctx[name]; b = s['base']
        e1, e2 = s['e1'][b], s['e2'][b]
        u1 = e1 / np.linalg.norm(e1, axis=1)[:, None]; u2 = e2 / np.linalg.norm(e2, axis=1)[:, None]
        alpha = np.arccos(np.clip((u1 * u2).sum(1), -1, 1))
        pt1, pt2 = np.hypot(e1[:, 0], e1[:, 1]), np.hypot(e2[:, 0], e2[:, 1])
        sip = lambda pt: (11.0 + 13.1 / pt) * 1e-3          # mm
        d = dict(n=int(b.sum()), sz_toy_pct=np.percentile(s['sz'][b], PCT).tolist(),
                 sz_toy_frac_at_cap=float((s['sz'][b] >= 0.99).mean()),
                 pt_min_median=float(np.median(np.minimum(pt1, pt2))))
        if name == 'sig':
            szI = np.sqrt(sip(pt1) ** 2 + sip(pt2) ** 2) / alpha
            d.update(alpha_mrad_pct=(1e3 * np.percentile(alpha, PCT)).tolist(),
                     sz_ilten_pct=np.percentile(szI, PCT).tolist(),
                     sz_ilten_frac_below_2p8mm=float((szI < 2.8).mean()),
                     sz_toy_hist=np.histogram(np.log10(s['sz'][b]), bins=np.linspace(-2, 3, 101))[0].tolist(),
                     sz_ilten_hist=np.histogram(np.log10(szI), bins=np.linspace(-2, 3, 101))[0].tolist(),
                     hist_edges_log10_mm=np.linspace(-2, 3, 101).tolist())
        else:
            d['note'] = 'photon conversions: alpha = 0 in the toy (massless parent), no free-vertex estimate'
        out['samples'][name] = d
    bz, hw = R.B.endcap_sim.DISK_Z, R.B.endcap_sim.DISK_HW
    grid = np.linspace(25.0, 162.5, 20001)
    sig_axis = np.round(np.arange(0.0, 5.001, 0.05), 3)
    out['near_coverage'] = dict(sigma_z_mm=sig_axis.tolist(), fraction=[
        float(np.mean(np.any(np.abs(grid[:, None] - bz) <= hw + 2 * s, axis=1))) for s in sig_axis])
    out['degeneracy_sigma_z_mm'] = (R.HALF_SPACING - 0.65) / 2
    json.dump(out, open(os.path.join(_DIR, 'v42_resolution_reference.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in out['samples']['sig'].items() if 'hist' not in k}, indent=1))


if __name__ == '__main__':
    main()
