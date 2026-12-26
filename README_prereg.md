# ALP-ttbar Toy MC v4.2 — Pre-Registration

**Vertex-Resolution Scan of Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified LHCb VELO Geometry**

- DOI: [10.5281/zenodo.25590694](https://doi.org/10.5281/zenodo.25590694)
- Follows: v4.1b pre-registration [10.5281/zenodo.25436040](https://doi.org/10.5281/zenodo.25436040); v4.1b post-registration [10.5281/zenodo.25548836](https://doi.org/10.5281/zenodo.25548836)
- Date: 2026-12-25
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study of a displaced 17 MeV ALP → e⁺e⁻ in tt̄, not a detector simulation.

## Question

v4.1b found that a joint near/far fit of the dielectron mass after the full material-tag cut lowers the toy expected-limit indicator (R_cat = 0.9637 at x = 0, 0.8188 at x = 100), with the x = 0 result set mostly by the background floor. The near/far boundary uses the longitudinal resolution σ_z, held at about 1 mm. v4.2 asks, within the toy: how does the gain depend on σ_z, does it exceed the floor artefact at the toy resolution, and does it disappear past the point where the near window covers the module region?

**Not a VELO-like resolution.** For this signal (median opening angle 0.26 mrad) the free two-track vertex resolution of a field-free VELO, estimated as in Ilten et al. (arXiv:1509.06765, Eq. B4), is about 67 mm at the median. That is far beyond the degeneracy point (2.8 mm). The 67 mm is that approximation applied to the toy's kinematics, not a measured LHCb value and not the resolution of the Upgrade I VELO in general. The scan studies the toy method, not LHCb.

## Notation

| Symbol | Meaning |
|---|---|
| k | resolution scale: σ_z → k σ_z and z_m → z + k (z_m − z); k = 1 is the published toy (σ_z ≈ 1 mm) |
| near, far | z_m within band half-width + 2σ_z of a band centre, or not |
| R_cat | UL_joint / UL_single for the same candidates |
| R_null | R_cat with zero background, so every bin is the floor: the floor artefact |
| D | R_null − R_cat, recomputed in each paired-bootstrap replicate; D > 0 is a gain beyond the floor artefact |
| floor | minimum expected background per bin (0.05 registered) |

## Design

- k = 0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 4.0; overlay x = 0 and 100; fit term L0.
- Evaluation seeds 900–999, calibration 1000–1049; excluded 50–873 (earlier studies and the v4.2 pilot).
- Cut re-calibrated at each (k, x) (median_low of scan1 over the calibration seeds).
- Statistic unchanged from v4.1b (imported from the MD5-checked v4.1b runner).
- Paired bootstrap (200 draws, seed 42201) for (0.25, 100), (0.5, 100), (1.0, 100), (1.0, 0); R_null is recomputed in every replicate on the same drawn seeds. The intervals are stability checks, not formal significance tests.
- Floors 0.02 and 0.10 reported at every cell without prediction.
- G0: at k = 1, 560 published v4.1b template values reproduced exactly before any registered seed is run; on failure the run stops.

## Predictions

| ID | Tier | Criterion |
|---|---|---|
| C1 | Core (primary) | 95% lower bound of D(1.0, 100) > 0 |
| C2 | Core | R_cat(0.25, 100) < R_cat(0.5, 100) < R_cat(1.0, 100) |
| C3 | Core | the categories lose their separating power past the degeneracy point: signal near fraction at k = 4.0 (x = 0) > 0.90 and R_cat(4.0, 100) ≥ R_null(4.0, 100) − 0.02 |
| C4 | Core | \|R_cat(1.0, 100) − 0.8188\| < 0.10 |
| S1 | Secondary | R_cat(0.25, 0) < R_cat(1.0, 0) |
| S2 | Secondary | 95% lower bound of D(1.0, 0) ≤ 0 |
| D1 | Diagnostic | UL_joint(released)/UL_joint(cut) > 1 for every k at x = 100 |

Verdict: C1 refuted → NOT SUPPORTED; C1–C4 confirmed → SUPPORTED; otherwise PARTIAL. A gate failure gives NOT EVALUATED; a core prediction that cannot be evaluated gives INDETERMINATE.

## Files

- `run_v42_prereg.py`: runner (`--closure`, `--pilot`, `--smoke`, full run)
- `logic_tests_v42.py` and its output; `v42_resolution_reference.py` and its JSON
- `v42_prefreeze_closure.json`, `closure_run.log`, `smoke_run.log`
- Exploratory pilot: `v42_pilot_results.json`, `v42_pilot_templates.csv`, `v42_pilot_prediction_scorecard.csv`, `pilot_run.log`
- `generate_v42_prereg.py` and the pre-registration PDF
- Unchanged and MD5-verified: `run_v41b_prereg.py` and its published outputs, `run_v41_prereg.py` … `run_v32_prereg.py`, `fitterm_v41.py`, `fitterm_v33.py`, `pileup_v32.py`, `velo_geom_v40.py`, reference data, `frozen/`

## Reproduce

```
python run_v42_prereg.py --closure    # G0
python logic_tests_v42.py
python run_v42_prereg.py              # registered run (after publication only)
```

Requires Python 3, NumPy, SciPy, Matplotlib and ReportLab (frozen with Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1). The PDF generator loads DejaVu fonts from `/usr/share/fonts/truetype/dejavu/`.

## License

Code: MIT. Text and figures: CC BY 4.0.
