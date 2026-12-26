# ALP-ttbar Toy MC v4.2 — Post-Registration

**Vertex-Resolution Scan of Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified LHCb VELO Geometry — Results**

- DOI: [10.5281/zenodo.25637333](https://doi.org/10.5281/zenodo.25637333)
- Pre-registration: [10.5281/zenodo.25590694](https://doi.org/10.5281/zenodo.25590694) (code: [ALP-ttbar-Toy-MC-v4.2-Prereg](https://github.com/wspaik5/ALP-ttbar-Toy-MC-v4.2-Prereg))
- Follows: v4.1b post-registration [10.5281/zenodo.25548836](https://doi.org/10.5281/zenodo.25548836)
- Date: 2026-12-26
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study of a displaced 17 MeV ALP → e⁺e⁻ in tt̄, not a detector simulation.

## Verdict: PARTIAL

C1 (primary), C2 and C3 confirmed; C4 refuted (0.103 against a margin of 0.10); S1, S2 and D1 confirmed. Gates G0 (560 v4.1b values, 0 mismatches) and G1 passed. The registered run first started 2026-12-25 12:21:19 UTC, after publication; the hosting environment stopped it during calibration, before any calibration, template or ratio value was written (log archived). It was restarted unchanged at 13:24:32 UTC and took 8592 s. Nothing in code, seeds, margins or predictions was changed.

## Notation

| Symbol | Meaning |
|---|---|
| k | resolution scale: σ_z → k σ_z, z_m → z + k (z_m − z); k = 1 is the published toy (σ_z ≈ 1 mm) |
| R_cat | UL_joint / UL_single for the same candidates |
| R_null | R_cat with zero background (every bin is the floor): the floor artefact |
| D | R_null − R_cat, recomputed in each paired-bootstrap replicate; D > 0 is a gain beyond the floor |
| x | pile-up overlay strength (0 or 100) |

## Results (seeds 900–999, x = 100)

| k | R_cat | R_null | D (pp) | D 95% (pp) |
|---|---|---|---|---|
| 0.25 | 0.7487 | 0.9230 | +17.4 | [+16.3, +21.9] |
| 0.5 | 0.8131 | 0.9317 | +11.9 | [+9.1, +17.7] |
| 1 | 0.9215 | 0.9367 | +1.5 | [+0.6, +10.9] |
| 1.5–4 | = R_null | 0.93–0.95 | 0.0 | – |

- **C2, S1:** the gain beyond the floor falls steadily as σ_z worsens, at x = 0 and x = 100.
- **C1:** at the toy resolution the gain is marginal (lower bound +0.57 pp); the bootstrap is off-centre (median +6.5 pp).
- **C3:** from k = 1.5 the selected background is zero or negligible, all 14 bins are floored and R_cat = R_null exactly; past the degeneracy point (2.8 mm) the categories lose their separating power.
- **C4 refuted:** R_cat(1, 100) = 0.9215 against 0.8188 in v4.1b; the larger v4.1b gain is consistent with an upward statistical fluctuation.
- **S2:** at x = 0 the k = 1 gain is not resolved from the floor artefact.
- **D1:** releasing the cut makes the joint limit 1.4–3.6 times worse at every k.

**Reading:** in this toy the near/far split carries information beyond the floor only when σ_z is clearly finer than 1 mm. An illustrative field-free VELO-like estimate (inspired by Eqs. B1 and B4 of Ilten et al.) for this signal is about 67 mm (an estimate, not a measured value), so the result describes the toy method, not LHCb.

## Why the near/far split is hard to use in a real detector

The categories are defined by the free two-track vertex z. In the LHCb VELO:

1. **Tiny opening angle:** the pair from a boosted 17 MeV ALP opens by about 0.26 mrad (median), so the crossing point of two nearly parallel tracks is poorly constrained in z.
2. **Almost no magnetic field:** an illustrative field-free estimate inspired by Eqs. (B1) and (B4) of Ilten et al. (arXiv:1509.06765), applied to the toy kinematics gives σ_z ≈ 67 mm at the median, with 0% of candidates below the 2.8 mm degeneracy point (an estimate, not a measured value).
3. **The gain needs sub-millimetre localisation:** v4.2 finds a gain beyond the floor only for σ_z ≲ 0.5 mm, a marginal one at 1 mm and none from 1.5 mm.
4. **Sparse background:** below one selected event per mass bin, so the result depends on how empty bins are modelled.
5. **Seed-to-seed instability:** the v4.1b gain at x = 100 (18%) shrank to about 8% on independent seeds.
6. **Simplified geometry:** no azimuthal structure, RF-foil shape, material-map uncertainty or reconstruction efficiency.

**Conclusion:** the free-vertex near/far categories are hard to use as they stand in the VELO; using position information there needs a hit-pattern category definition.

## Files

- **Registered outputs:** `v42_prereg_results.json`, `v42_prereg_templates.csv`, `v42_prereg_prediction_scorecard.csv`, `v42_registered_closure.json`, `registered_run.log`, `run_start_utc.txt`, `run_restart_utc.txt`
- **Interrupted first start:** `registered_run_interrupted_1.log`, `v42_registered_closure_interrupted_1.json`
- **This report:** `generate_v42_postreg.py`, the post-registration PDF
- **Pre-registration package, byte-identical to its archive:** pre-registration PDF, `README_prereg.md`, `run_v42_prereg.py`, logic tests and output, resolution reference, pilot outputs and logs, v4.1b … v3.2 modules and reference data, `frozen/`

## Reproduce

Run in a separate, freshly unzipped copy: the registered run overwrites the `v42_prereg_*` outputs.

```
python run_v42_prereg.py            # registered run (G0, then seeds 1000-1049 and 900-999), ~2.4 h on 2 cores
python generate_v42_postreg.py      # this report from the registered outputs
```

Requires Python 3, NumPy, SciPy, Matplotlib and ReportLab (run with Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1). The results JSON records the run time, so its MD5 can differ on a rerun; compare values.

## Next

- **Background-model follow-up (next):** replace the floor by a background model fixed in advance (a conversion sample that fills every selected template, or each category's shape from the uncut sample with normalisation from the cut). Candidate predictions: R_null moves towards 1; the k = 0.25 and 0.5 gains survive; the k = 1 gain shrinks or vanishes.
- **Hit-pattern categories:** a field-free response in which each electron is assigned the first module with a hit; first test whether such categories separate conversions from ALP decays at all.
- **Small Geant4 check:** conversions, multiple scattering and energy loss of low-mass e⁺e⁻ pairs in thin silicon, compared with the toy smearing (closure: about 0.17% conversion probability for a 5 GeV photon at normal incidence on 200 μm Si; photon energy and incidence angle stated with every check).
- **LHCb / FCC-ee:** at k = 1, v4.2 resolved a gain beyond the floor only with the overlay. At FCC-ee the vertex detector sits in a solenoid field and is thinner and more precise; depending on the production channel and ALP boost, localisation may be better, and the lower material budget may also reduce conversion backgrounds. The net benefit of near/far categories there remains an open question requiring a dedicated simulation.
- **Later:** resolution-aware longitudinal term; π⁰ Dalitz pairs; two-dimensional geometry. Full-chain simulation is outside the scope of this series.

## License

Code: MIT. Text and figures: CC BY 4.0.
