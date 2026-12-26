#!/usr/bin/env python3
"""v4.2 Post-Registration PDF generator. Reads the registered outputs written by run_v42_prereg.py
(v42_prereg_results.json, v42_registered_closure.json), the pre-freeze pilot and resolution reference,
and the published v4.1b results. Changes nothing in the registered package."""
import os, io, json, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, KeepTogether, Image as RLImage)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

_DIR = os.path.dirname(os.path.abspath(__file__))
DOI = '10.5281/zenodo.25637333'
PRE = '10.5281/zenodo.25590694'
V41B_POST = '10.5281/zenodo.25548836'
V41B_PRE = '10.5281/zenodo.25436040'
V41_POST = '10.5281/zenodo.25388157'
V40C = '10.5281/zenodo.25236454'
DATE = '2026-12-26'
AUTHOR = 'Won Shik Paik'


def J(f):
    return json.load(open(os.path.join(_DIR, f)))


def md5(f):
    return hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()


R = J('v42_prereg_results.json')
RCL = J('v42_registered_closure.json')
PIL = J('v42_pilot_results.json')
REF = J('v42_resolution_reference.json')
PUB = J('v41b_prereg_results.json')
A = R['analysis']; C = A['cells']; BT = A['bootstrap']
KG = R['config']['k_grid']
PREDS = {p['id']: p for p in R['predictions']}
VERDICT = R['overall_verdict']
PUBC = PUB['analysis']['conditions']
SG = REF['samples']['sig']
PC = PIL['analysis']['cells']

# ── styles (as v4.1b) ──
for name, path in [('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                   ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
                   ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name, path))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic', boldItalic='DejaVu-BoldItalic')
FONT, FONTB, FONTI = 'DejaVu', 'DejaVu-Bold', 'DejaVu-Italic'
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#888888'); LTGREY = HexColor('#dddddd')
WHITE = HexColor('#ffffff'); LTYELLOW = HexColor('#fff8e1'); LTGREEN = HexColor('#e8f5e9')
sTitle = ParagraphStyle('T', fontName=FONTB, fontSize=16, leading=20, textColor=BLUE, alignment=TA_CENTER, spaceAfter=4*mm)
sSub = ParagraphStyle('S', fontName=FONT, fontSize=10, leading=13, textColor=GREY, alignment=TA_CENTER, spaceAfter=6*mm)
sSubMain = ParagraphStyle('SM', parent=sSub, fontSize=11, textColor=BLUE)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE, spaceBefore=5*mm, spaceAfter=2.5*mm, keepWithNext=1)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=1)
sBody = ParagraphStyle('B', fontName=FONT, fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bu', parent=sBody, leftIndent=6*mm, firstLineIndent=-3*mm, spaceAfter=1.5*mm)
sCap = ParagraphStyle('C', fontName=FONTI, fontSize=8, leading=10, textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFoot = ParagraphStyle('F', fontName=FONTI, fontSize=7.5, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=3*mm)
sBox = ParagraphStyle('Bx', parent=sBody, backColor=LTYELLOW, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sGreen = ParagraphStyle('G', parent=sBody, backColor=LTGREEN, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sTH = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)
Rc, Rn = "R<sub>cat</sub>", "R<sub>null</sub>"
ULs, ULj = "UL<sub>single</sub>", "UL<sub>joint</sub>"
sz = "σ<sub>z</sub>"
C1c, C2c, C3c = '#257de0', '#f47230', '#00b894'


def P(t, s=sBody):
    return Paragraph(t, s)


def H(c):
    return [P(x, sTH) for x in c]


def table(h, rows, w):
    t = Table([h] + rows, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLUE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


def ck(k, x):
    return f'{k:g},{x}'


def png(fig):
    bb = io.BytesIO(); fig.savefig(bb, format='png'); plt.close(fig); bb.seek(0)
    return bb


INK, INK2, GRID, NULLC, SHADE = '#191919', '#666666', '#e6e6e6', '#8c8c8c', '#f2f2f2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7, 'text.color': INK, 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.edgecolor': '#bbbbbb', 'axes.linewidth': 0.6})


def _clean(a, ygrid=True):
    for sp in ('top', 'right'):
        a.spines[sp].set_visible(False)
    a.tick_params(labelsize=6.5, length=2.5, width=0.6)
    if ygrid:
        a.yaxis.grid(True, color=GRID, lw=0.6); a.set_axisbelow(True)




def fig1():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6), dpi=220, gridspec_kw=dict(width_ratios=[1.6, 1]))
    a = ax[0]
    k = np.array(KG); deg = REF['degeneracy_sigma_z_mm']
    r100 = np.array([C[ck(q, 100)]['R_cat'] for q in KG]); r0 = np.array([C[ck(q, 0)]['R_cat'] for q in KG])
    rn = np.array([C[ck(q, 100)]['R_null'] for q in KG])
    a.axvspan(deg, 5, color=SHADE, zorder=0)
    a.text(deg * 1.05, 0.675, 'past\ndegeneracy', fontsize=5.8, color=INK2, va='bottom')
    a.fill_between(k, r100, rn, where=r100 < rn, interpolate=True, color=C1c, alpha=0.12, lw=0, zorder=1)
    hn, = a.plot(k, rn, color=NULLC, lw=1.2, ls=(0, (4, 2)), zorder=2)
    h0, = a.plot(k, r0, color=C2c, lw=1.4, marker='o', ms=3.8, mec='white', mew=0.8, zorder=3)
    h1, = a.plot(k, r100, color=C1c, lw=1.6, marker='o', ms=4.2, mec='white', mew=0.8, zorder=4)
    for (q, x), col in (((0.25, 100), C1c), ((0.5, 100), C1c), ((1.0, 100), C1c), ((1.0, 0), C2c)):
        bt = BT[ck(q, x)]
        a.vlines(q * (1.06 if x == 0 else 1.0), bt['lo95'], bt['hi95'], color=col, lw=1.0, alpha=0.8, zorder=3)
    a.axhline(1, color=INK2, lw=0.6)
    a.axhline(PUBC['L0,100']['R_cat'], color=C1c, lw=0.6, ls=':')
    a.text(4.6, PUBC['L0,100']['R_cat'] - 0.004, 'v4.1b, k = 1, x = 100', fontsize=5.6, color=C1c, ha='right', va='top')
    a.legend([h1, h0, hn], ['R_cat, x = 100', 'R_cat, x = 0', 'R_null, x = 100 (floor artefact)'], fontsize=6.2,
             frameon=False, loc='lower right', bbox_to_anchor=(0.80, 0.02), handlelength=2.2)
    a.set_xscale('log'); a.minorticks_off(); a.set_xticks(KG); a.set_xticklabels([f'{q:g}' for q in KG])
    a.set_xlim(0.21, 4.8); a.set_ylim(0.66, 1.02)
    a.set_xlabel('resolution scale k (≈ σ_z in mm)', fontsize=6.8); a.set_ylabel('R = UL_joint / UL_single', fontsize=6.8)
    a.set_title('(a) registered category ratio vs resolution (lower is better)', fontsize=7, loc='left', color=INK)
    _clean(a)
    b = ax[1]
    d = rn - r100
    cols = [C1c if v > 0.005 else NULLC for v in d]
    b.barh(range(len(KG))[::-1], 100 * d, color=cols, height=0.62)
    for y, (q, v) in enumerate(zip(KG[::-1], d[::-1])):
        b.text(100 * v + (0.6 if v >= 0 else -0.6), y, f"{100 * v:+.1f}", fontsize=6.2, va='center',
               ha='left' if v >= 0 else 'right', color=INK)
    b.set_yticks(range(len(KG))); b.set_yticklabels([f'k = {q:g}' for q in KG[::-1]], fontsize=6.3)
    b.axvline(0, color=INK2, lw=0.6); b.set_xlim(-6, 24)
    b.set_xlabel('D = R_null − R_cat (percentage points)', fontsize=6.8)
    b.set_title('(b) gain beyond the floor, x = 100', fontsize=7, loc='left', color=INK)
    _clean(b, ygrid=False); b.xaxis.grid(True, color=GRID, lw=0.6); b.set_axisbelow(True)
    fig.tight_layout(w_pad=1.8)
    return png(fig)


def fig2():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.3), dpi=220)
    for a, (cell, col, lab) in zip(ax, (('1,100', C1c, 'k = 1, x = 100 (C1)'), ('1,0', C2c, 'k = 1, x = 0 (S2)'))):
        dd = 100 * np.array([t for t in BT[cell]['D_draws'] if t is not None])
        a.hist(dd, bins=np.linspace(-8, 16, 33), color=col, alpha=0.75, lw=0)
        a.axvline(0, color=INK, lw=0.8)
        a.axvline(100 * BT[cell]['D_lo95'], color=col, lw=1.0, ls='--')
        a.axvline(100 * C[cell]['D'], color=INK, lw=1.2, ls=':')
        a.text(0.98, 0.92, f"lower bound {100 * BT[cell]['D_lo95']:+.2f}\npoint {100 * C[cell]['D']:+.2f}\nmedian "
               f"{100 * BT[cell]['D_median']:+.2f} (pp)", transform=a.transAxes, fontsize=6, color=INK, ha='right', va='top')
        a.set_xlabel('D = R_null − R_cat per replicate (pp)', fontsize=6.8); a.set_ylabel('replicates', fontsize=6.8)
        a.set_title(f'({"ab"[list(ax).index(a)]}) paired bootstrap, {lab}', fontsize=7, loc='left', color=INK)
        _clean(a)
    fig.tight_layout(w_pad=1.8)
    return png(fig)


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v4.2_Post-Registration_Vertex-Resolution-Scan-of-Near-Far-Material-'
                   f'Categories-in-Joint-Dielectron-Mass-Fit-in-Simplified-LHCb-VELO-Geometry-Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v4.2 Post-Registration', author=AUTHOR)
c = lambda q, x: C[ck(q, x)]
Dp = lambda q, x: 100 * c(q, x)['D']
r11, b11, b10 = c(1, 100)['R_cat'], BT['1,100'], BT['1,0']
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v4.2 — Post-Registration", sTitle))
S.append(P("Vertex-Resolution Scan of Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified "
           "LHCb VELO Geometry — Results", sSubMain))
S.append(P(f"{AUTHOR} (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {DOI}"
           f"&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Pre-registration: DOI {PRE}", sSub))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY)); S.append(Spacer(1, 4*mm))

S.append(P("1. Abstract", sH1))
S.append(P(
    f"The v4.2 pre-registration (DOI {PRE}) scaled the longitudinal vertex resolution {sz} of every candidate by "
    f"k = {', '.join(f'{q:g}' for q in KG)} in the near/far category study of v4.1b, re-calibrated the cut at each k, and "
    f"compared the joint near/far fit with {Rn}, the ratio the background floor alone produces for the same signal split. "
    f"On 100 new seeds (900–999; calibration 1000–1049) all gates passed. With the pile-up overlay (x = 100) the gain "
    f"beyond the floor falls steadily as the resolution worsens: D = {Rn} − {Rc} = {Dp(0.25, 100):+.1f}, "
    f"{Dp(0.5, 100):+.1f} and {Dp(1, 100):+.1f} percentage points at k = 0.25, 0.5 and 1, and exactly zero from k = 1.5 "
    f"on, where the selected background is zero or negligible and every bin is floored. At the toy resolution the primary prediction "
    f"holds only narrowly: the bootstrap 95% lower bound of D is {100 * b11['D_lo95']:+.2f} pp. Without overlay the k = 1 "
    f"gain is not resolved from the floor artefact, and the k = 1, x = 100 ratio ({r11:.4f}) does not replicate the v4.1b "
    f"value ({PUBC['L0,100']['R_cat']:.4f}) within the registered margin."))
S.append(P(
    f"<b>Verdict: {VERDICT}</b> — C1 (primary), C2 and C3 confirmed; C4 refuted (difference "
    f"{abs(r11 - PUBC['L0,100']['R_cat']):.3f}, margin 0.10); S1, S2 and D1 confirmed. <b>Main reading:</b> in this toy "
    f"the near/far split carries information beyond the floor only when {sz} is clearly finer than the toy's 1 mm; at "
    f"1 mm the gain is marginal, and beyond about 1.5 mm it is the floor artefact alone. For this signal a field-free "
    f"VELO-like estimate of {sz} (illustrative, inspired by Eqs. B1 and B4 of [I4]) is about {SG['sz_ilten_pct'][2]:.0f} mm (an estimate, not a measured value), so the "
    f"result describes the toy method, not LHCb.", sGreen))

S.append(P("Notation", sH2))
nt = [["k", f"resolution scale: {sz} → k {sz}, z<sub>m</sub> → z + k (z<sub>m</sub> − z); k = 1 is the published toy "
            f"(median {sz} = 1.00 mm), read as an equivalent {sz} in mm"],
      ["near, far", f"near if z<sub>m</sub> lies within the band half-width + 2{sz} of any band centre; far otherwise"],
      ["UL", "the pilot's expected-limit indicator (lower is better); not an analysis limit"],
      [Rc, f"{ULj}/{ULs} for the same selected candidates"],
      [Rn, f"{Rc} with the same signal templates and zero background (every bin is the floor): the floor artefact"],
      ["D", f"{Rn} − {Rc}, recomputed in each paired-bootstrap replicate; D &gt; 0 is a gain beyond the floor artefact"],
      ["x", "pile-up overlay strength of the toy (0 or 100)"],
      ["floor", "minimum expected background per bin (0.05 registered; 0.02 and 0.10 reported)"],
      ["B<sub>raw</sub>", "seed-averaged background after the cut, before the floor"]]
S.append(table(H(["Symbol", "Meaning"]), [[P(a_, sTDB), P(b_, sTDL)] for a_, b_ in nt], [24*mm, 146*mm]))

S.append(P("2. Registration and Execution", sH1))
g0 = R['gates']['g0']; env = R['environment']
rows = [["Pre-registration", f"DOI {PRE}, published 2026-12-25; PDF md5 2b131829ba3243d6e6f47a9114716677; archive md5 "
                             f"bd64153510ea2344cb149cb61e5f84fd"],
        ["Registered runner", f"run_v42_prereg.py md5 {md5('run_v42_prereg.py')} (as archived)"],
        ["Run", f"first start 2026-12-25 12:21:19 UTC (01:21 NZDT on 12-26), after publication; interrupted by the cloud "
                f"session after G0 (see below); restarted unchanged 13:24:32 UTC; runtime {R['runtime_s']:.0f} s on 2 cores"],
        ["Environment", f"Python {env['python']}, NumPy {env['numpy']}, SciPy {env['scipy']}"],
        ["Seeds", "evaluation 900–999, calibration 1000–1049 (both new); excluded 50–873"],
        ["Outputs (md5)", f"results.json {md5('v42_prereg_results.json')}; templates.csv {md5('v42_prereg_templates.csv')}; "
                          f"scorecard {md5('v42_prereg_prediction_scorecard.csv')}; registered_closure.json "
                          f"{md5('v42_registered_closure.json')}"],
        ["Deviations", "none in code, seeds, margins or predictions. The interruption is described below."]]
S.append(table(H(["Item", "Value"]), [[P(a_, sTDL), P(b_, sTDL)] for a_, b_ in rows], [32*mm, 138*mm]))
S.append(P(
    f"<b>Gates.</b> G0 PASS: {g0['n_values']} published v4.1b template values reproduced at k = 1 with "
    f"{g0['n_mismatches']} mismatches, in both the interrupted and the completed run. G1 PASS: seeds disjoint, every "
    f"threshold defined, worker state and L0 identity checked, templates finite and complete. <b>Interruption.</b> The "
    f"first start was stopped by the hosting environment while the calibration seeds were being processed; it had "
    f"printed only the G0 result and wrote no calibration, template or ratio value. Its log and closure file are archived "
    f"(registered_run_interrupted_1.log, v42_registered_closure_interrupted_1.json). The run is fully seeded, so the "
    f"restart computes the same numbers the first start would have."))
thr = A['thresholds']
S.append(P("Calibrated thresholds t (x = 0 / x = 100): " + "; ".join(f"k = {q:g}: {thr[ck(q, 0)]:g} / {thr[ck(q, 100)]:g}"
                                                                   for q in KG) + ".", sBody))

S.append(P("3. Results", sH1))
rows = []
for q in KG:
    a_, b_ = c(q, 0), c(q, 100)
    rows.append([f'{q:g}', f"{a_['B_raw_total']:.2f} / {b_['B_raw_total']:.2f}",
                 f"{a_['n_bins_floored']} / {b_['n_bins_floored']}", f"{a_['near_frac_sig_base']:.2f}",
                 f"{a_['R_cat']:.4f}", f"{b_['R_cat']:.4f}", f"{b_['R_null']:.4f}", f"{100 * b_['D']:+.1f}",
                 f"{b_['floors']['0.02']['R_cat']:.3f} / {b_['floors']['0.1']['R_cat']:.3f}"])
S.append(table(H(["k", "B<sub>raw</sub> (0 / 100)", "floored bins", "near frac. signal", f"{Rc} x = 0", f"{Rc} x = 100",
                  f"{Rn} x = 100", "D, x = 100 (pp)", "x = 100: floor 0.02 / 0.10"]),
               [[P(t_, sTD) for t_ in r_] for r_ in rows],
               [12*mm, 21*mm, 16*mm, 16*mm, 17*mm, 18*mm, 18*mm, 18*mm, 36*mm]))
S.append(P("Table 1. Registered cells (seeds 900–999). Floored bins of 14 at x = 0 / 100; signal near fraction over base "
           "candidates at x = 0. D in percentage points (point values).", sCap))
S.append(RLImage(fig1(), width=165*mm, height=165*mm * 2.6 / 7.2))
S.append(P("Figure 1. (a) Registered R<sub>cat</sub> against k at x = 0 and 100 with paired-bootstrap 95% ranges where "
           "registered, R<sub>null</sub> at x = 100 (dashed) and the v4.1b value (dotted); the shaded band is the gain beyond "
           "the floor artefact. (b) D = R<sub>null</sub> − R<sub>cat</sub> at x = 100.", sCap))
bt_rows = [[f"{q:g}, {x}", f"{c(q, x)['R_cat']:.4f}", f"[{BT[ck(q, x)]['lo95']:.4f}, {BT[ck(q, x)]['hi95']:.4f}]",
            f"{100 * c(q, x)['D']:+.2f}", f"{100 * BT[ck(q, x)]['D_median']:+.2f}",
            f"[{100 * BT[ck(q, x)]['D_lo95']:+.2f}, {100 * BT[ck(q, x)]['D_hi95']:+.2f}]",
            f"{BT[ck(q, x)]['n_failed']} / {BT[ck(q, x)]['D_n_failed']}"]
           for q, x in ((0.25, 100), (0.5, 100), (1.0, 100), (1.0, 0))]
S.append(table(H(["k, x", Rc, f"{Rc} 95%", "D point (pp)", "D median (pp)", "D 95% (pp)", "failed (R / D)"]),
               [[P(t_, sTD) for t_ in r_] for r_ in bt_rows], [18*mm, 18*mm, 32*mm, 22*mm, 24*mm, 34*mm, 22*mm]))
S.append(P("Table 2. Paired bootstrap, 200 replicates (seed 42201), R<sub>null</sub> recomputed in each replicate.", sCap))

S.append(P("3.1 Prediction scorecard", sH2))
def fmt(v):
    v = v if isinstance(v, list) else [v]
    return ', '.join(f"{t:.2f}" if len(v) > 4 else f"{t:.4f}" for t in v)
sc = [[p['id'], p['tier'], P(p['criterion'].replace('<', '&lt;').replace('>', '&gt;'), sTDL),
       P(fmt(p['value']), sTDL), p['status']] for p in R['predictions']]
S.append(table(H(["ID", "Tier", "Criterion", "Value", "Status"]),
               [[P(r_[0], sTDB), P(r_[1], sTDL), r_[2], r_[3], P(r_[4], sTDB)] for r_ in sc],
               [10*mm, 22*mm, 66*mm, 44*mm, 28*mm]))
S.append(P(f"Table 3. C1 lists {Rc}(1, 100), {Rn}(1, 100) and the D lower bound; C3 the k = 4 near fraction, {Rc} and "
           f"{Rn}; S2 {Rc}(1, 0), {Rn}(1, 0) and the D lower bound; D1 the released/cut ratio for each k at x = 100. "
           f"Overall verdict: {VERDICT}.", sCap))

S.append(P("4. Interpretation", sH1))
S.append(P("The paragraphs below are descriptive analysis of the registered outputs, not registered predictions.", sBox))
for t in [
    f"<b>C2, S1 — resolution sets the gain.</b> At x = 100 the near/far gain beyond the floor shrinks monotonically, "
    f"{Dp(0.25, 100):+.1f} → {Dp(0.5, 100):+.1f} → {Dp(1, 100):+.1f} pp, and the same holds at x = 0 "
    f"({Dp(0.25, 0):+.1f}, {Dp(0.5, 0):+.1f}, {Dp(1, 0):+.1f} pp). A finer {sz} lets the tag cut harder (t = "
    f"{thr['0.25,100']:g} at k = 0.25 against {thr['1,100']:g} at k = 1) while keeping about {c(0.25, 100)['B_raw_total']:.1f} "
    f"background events, almost all of them in the narrow near window: the far category becomes nearly background-free "
    f"and holds about {c(0.25, 0)['S_far'] / (c(0.25, 0)['S_near'] + c(0.25, 0)['S_far']) * 100:.0f}% of the signal. "
    f"Here the categories separate real background from signal.",
    f"<b>C1 — marginal at the toy resolution.</b> At k = 1, x = 100 the point value D is {Dp(1, 100):+.2f} pp and the "
    f"registered lower bound {100 * b11['D_lo95']:+.2f} pp, so C1 is confirmed by a small margin. As in v4.1b the bootstrap "
    f"is not centred on the point value: the median D is {100 * b11['D_median']:+.2f} pp and "
    f"{np.mean([t > c(1, 100)['D'] for t in b11['D_draws'] if t is not None]) * 100:.0f}% of the replicates lie above the "
    f"point value (Figure 2a). The gain at 1 mm is real in the registered sense but small and fragile; it should not be "
    f"read as a stable few-percent effect.",
    f"<b>C3 and k ≥ 1.5 — the floor takes over.</b> From k = 1.5 onward at x = 100 the selected background "
    f"is zero or negligible (B<sub>raw</sub> ≤ {max(c(q, 100)['B_raw_total'] for q in (1.5, 2, 2.5, 4)):.4f}), all 14 bins are floored, and {Rc} equals {Rn} exactly. The remaining "
    f"\"gain\" of about {100 * (1 - c(4, 100)['R_cat']):.0f}% is the floor artefact alone. Past the degeneracy point the "
    f"signal near fraction reaches {c(4, 0)['near_frac_sig_base']:.2f} and C3 holds; but the information was already gone "
    f"at k = 1.5, well before the geometric degeneracy at 2.8 mm. The limiting factor is the empty background templates, "
    f"not the window geometry.",
    f"<b>C4 refuted — v4.1b does not replicate in size.</b> At k = 1, x = 100 the ratio is {r11:.4f}, against "
    f"{PUBC['L0,100']['R_cat']:.4f} in v4.1b on seeds 700–799: a gain of about {100 * (1 - r11):.0f}% instead of 18%. "
    f"The v4.1b point value already lay just below its own bootstrap interval; the new seeds place it at the edge of a "
    f"wide seed-to-seed spread. The larger gain observed in v4.1b at x = 100 is consistent with an upward statistical fluctuation.",
    f"<b>S2 — no information at x = 0.</b> At k = 1 without overlay {Rc} = {c(1, 0)['R_cat']:.4f} lies above {Rn} = "
    f"{c(1, 0)['R_null']:.4f} (D = {Dp(1, 0):+.1f} pp), and the D lower bound is {100 * b10['D_lo95']:+.2f} pp. The v4.1b "
    f"x = 0 gain is fully accounted for by the floor artefact.",
    f"<b>Floor sensitivity.</b> At k = 1, x = 100 the ratio is {c(1, 100)['floors']['0.02']['R_cat']:.3f} with floor 0.02 "
    f"and {c(1, 100)['floors']['0.1']['R_cat']:.3f} with 0.10; at k = 0.25 it stays between "
    f"{min(c(0.25, 100)['floors']['0.02']['R_cat'], c(0.25, 100)['floors']['0.1']['R_cat']):.2f} and "
    f"{max(c(0.25, 100)['floors']['0.02']['R_cat'], c(0.25, 100)['floors']['0.1']['R_cat']):.2f}. The fine-resolution gain "
    f"is robust to the floor choice; the 1 mm gain is not.",
    f"<b>D1.</b> Releasing the full-tag cut makes the joint limit {min(PREDS['D1']['value']):.1f}–"
    f"{max(PREDS['D1']['value']):.1f} times worse at every k: the categories complement the tag and never replace it.",
]:
    S.append(P(t, sBody))
S.append(RLImage(fig2(), width=165*mm, height=165*mm * 2.3 / 7.2))
S.append(P("Figure 2. Paired-bootstrap distributions of D at k = 1: (a) x = 100, (b) x = 0. Dashed: registered 95% lower "
           "bound; dotted: point value.", sCap))

S.append(P("5. Possible Implications", sH1))
for t in [
    "• <b>Did the near/far idea help?</b> In this toy, only when σ<sub>z</sub> is clearly finer than the toy's 1 mm: "
    "at k ≤ 0.5 the split adds 12–17 pp beyond the floor and is robust to the floor choice; "
    "at the toy's 1 mm it adds little; beyond about 1.5 mm nothing. The idea that candidates surviving a material tag "
    "still carry usable position information is supported only where they can be localised to well under a millimetre.",
    "• <b>Floor artefacts must be controlled before claiming a category gain.</b> R<sub>null</sub> showed that about 5–8% "
    "of an apparent gain can come from the floor rule alone. Any category study with nearly empty background templates "
    "should report such a reference.",
    "• <b>Replication on independent seeds matters.</b> The v4.1b x = 100 gain (18%) shrank to about 8% on new seeds. "
    "Point values from 100 averaged seeds of a sparse background still fluctuate by several per cent.",
    "• <b>Scope.</b> These are statements about a toy model; they motivate questions for full simulation but are not "
    "sensitivity predictions for LHCb.",
]:
    S.append(P(t, sBullet))

S.append(P("5.1 Why the near/far split is hard to use in a real detector", sH2))
S.append(P("The categories of this series are defined by the reconstructed vertex z of a free two-track fit. In the LHCb "
           "VELO this definition meets the following obstacles:", sBody))
for t in [
    f"• <b>Tiny opening angle.</b> The e<super>+</super>e<super>−</super> pair of a boosted 17 MeV ALP opens by a median of "
    f"{SG['alpha_mrad_pct'][2]:.2f} mrad (toy signal). The z of the crossing point of two nearly parallel tracks is "
    f"poorly constrained however precisely each track is measured.",
    f"• <b>Almost no magnetic field.</b> The VELO sits in a nearly field-free region, so the pair cannot be separated by "
    f"bending before the first measurement. An illustrative field-free estimate inspired by Eqs. (B1) and (B4) of [I4], applied to the toy kinematics, gives "
    f"{sz} ≈ {SG['sz_ilten_pct'][2]:.0f} mm at the median ({SG['sz_ilten_pct'][0]:.0f}–{SG['sz_ilten_pct'][4]:.0f} mm "
    f"for 5–95%), and {100 * SG['sz_ilten_frac_below_2p8mm']:.0f}% of the candidates below the 2.8 mm degeneracy point "
    f"(an estimate, not a measured value).",
    f"• <b>The gain needs sub-millimetre localisation.</b> v4.2 finds a gain beyond the floor only for {sz} ≲ 0.5 mm, a "
    f"marginal one at 1 mm and none from 1.5 mm. The VELO-like estimate is about a hundred times coarser.",
    "• <b>Sparse background.</b> After the material tag the selected background is below one event per mass bin, so the "
    "result depends on how empty bins are modelled. A real analysis needs a large control sample for the background "
    "shape in each category.",
    "• <b>Seed-to-seed instability.</b> The v4.1b gain at x = 100 (18%) shrank to about 8% on independent seeds: with so "
    "little background the size of a category gain is itself unstable.",
    "• <b>Simplified geometry.</b> The toy has no azimuthal structure, no corrugated RF-foil shape, no material-map "
    "uncertainty and no reconstruction efficiency; each of these blurs the near/far boundary further.",
]:
    S.append(P(t, sBullet))
S.append(P("<b>Conclusion.</b> The near/far categories as defined here (free-vertex z) are hard to use as they stand in the "
           "LHCb VELO. If position information is to be used there, it needs a new category definition based on the hit "
           "pattern of the pair relative to the modules.", sBox))

S.append(P("6. Interpretive Limits", sH1))
for t in [
    f"• The scan multiplies the toy's {sz}; it does not model a field-free VELO, hit-pattern localisation or a resolution "
    "that depends on the distance to the next module.",
    "• The geometry is the one-dimensional line-of-flight caricature of v4.0 at η = 2; the only background is material "
    "conversions; the UL is the pilot's indicator with fixed templates and an ad hoc floor.",
    f"• {Rn} measures the floor artefact for one floor value and one signal split; it is a reference, not a correction.",
    "• The bootstrap reflects the finite seed sample only and is not centred on the point values; the margins of C1 and "
    "C4 are small compared with this spread.",
]:
    S.append(P(t, sBullet))

S.append(P("7. Future Directions", sH1))
S.append(P("Plan only: criteria, margins and validation of later studies are fixed in their own pre-registrations. "
           "Order: background-model follow-up → hit-pattern categories → realistic response checks → later candidates.",
           sBox))
S.append(P("7.1 Next studies", sH2))
for t in [
    "• <b>Background-model follow-up (next).</b> v4.2 shows that from k = 1.5 the floor, not the geometry, decides the "
    "result. The next study replaces the floor by a background model fixed in advance: either a conversion sample large "
    "enough to fill every selected template, or the shape of each category taken from the uncut (or loosely cut) sample "
    "with its normalisation from the cut. Candidate predictions: R<sub>null</sub> moves towards 1; the gains at k = 0.25 "
    "and 0.5 survive; the k = 1 gain shrinks or vanishes. The floor variations of v4.1b and v4.2 become a cross-check.",
    "• <b>Hit-pattern categories.</b> A field-free toy response in which each electron is assigned the first module "
    "with a hit; a pair whose first hits are in the same module as a material band is 'near'. The category then depends "
    "on module granularity, not on a free-vertex σ<sub>z</sub>, and may exist at VELO-like conditions [I4]. The first "
    "question is whether such categories separate conversions from ALP decays at all, before any limit is computed.",
    "• <b>Small Geant4 check of the response.</b> Photon conversions, multiple scattering and energy loss of low-mass "
    "e<super>+</super>e<super>−</super> pairs in thin silicon layers, compared with the toy's smearing; the expected "
    "conversion probability for a 5 GeV photon at normal incidence on 200 μm Si, about (7/9)·t/X<sub>0</sub> ≈ 0.17%, "
    "is a closure test (photon energy and incidence angle are to be stated with every such check). This needs a computing "
    "environment in which Geant4 and its data sets can be installed; an independently run small Geant4 job may be used "
    "for this step. The check stays within small samples.",
]:
    S.append(P(t, sBullet))
S.append(P("7.2 Relevance to LHCb and FCC-ee", sH2))
for t in [
    "• <b>LHCb.</b> Displaced e<super>+</super>e<super>−</super> searches veto vertices in material [V3]. v4.2 suggests that "
    "what survives such a veto can only be split usefully by position if the pair is localised to well under a "
    "millimetre, which a field-free free-vertex fit does not provide for sub-mrad pairs; a hit-pattern definition is the "
    "realistic route. Upgrade II will raise the pile-up; at k = 1, v4.2 resolved a gain beyond the floor only with the overlay.",
    "• <b>FCC-ee.</b> The vertex detectors sit inside a solenoid field and are thinner and more precise [F3, F4, F7]. "
    "Depending on the production channel and the ALP boost distribution, the pair may open wider than at the LHC, so "
    "FCC-ee may offer better vertex localisation. Its lower material budget may also reduce the conversion background; "
    "how much survives a material tag depends on the photon yield and the selection efficiency and needs to be checked. "
    "In this toy a sparser background made the result more floor-dependent (v4.1b x = 0, v4.2 S2). The net benefit of "
    "near/far categorisation at FCC-ee remains an open question requiring a dedicated simulation with that field, "
    "geometry and production, after the background-model follow-up; v4.2 gives no reason to abandon the idea there.",
]:
    S.append(P(t, sBullet))
S.append(P("7.3 Later candidates", sH2))
for t in [
    "• A resolution-aware longitudinal fit term (band profile convolved with σ<sub>z</sub>).",
    "• π<super>0</super> Dalitz pairs as a second background class, which the toy does not model.",
    "• A two-dimensional geometry using the transverse flight distance.",
    "• Full-chain simulation with the experiments' own software is outside the scope of this series.",
]:
    S.append(P(t, sBullet))

S.append(P("8. Files", sH1))
S.append(P(
    "Registered outputs: v42_prereg_results.json, v42_prereg_templates.csv, v42_prereg_prediction_scorecard.csv, "
    "v42_registered_closure.json, registered_run.log, run_start_utc.txt, run_restart_utc.txt; interrupted first start: "
    "registered_run_interrupted_1.log, v42_registered_closure_interrupted_1.json. This report: generate_v42_postreg.py and "
    "this PDF. Pre-registration package, byte-identical to its archive: the pre-registration PDF, README_prereg.md, "
    "run_v42_prereg.py, logic tests and output, resolution reference, pilot outputs and logs, the unchanged v4.1b … v3.2 "
    "modules, reference data and frozen/. A rerun should be made in a separate unzipped copy because the runner overwrites "
    "the registered outputs; the results JSON records the run time, so compare values rather than its MD5.",
    ParagraphStyle('BL', parent=sBody, alignment=TA_LEFT)))

S.append(P("9. DOI Chain", sH1))
chain = [("<b>v4.2 post-reg</b>", DOI, "Vertex-resolution scan — results (this document, PARTIAL)"),
         ("v4.2 prereg", PRE, "Vertex-resolution scan of the near/far categories"),
         ("v4.1b post-reg", V41B_POST, "Near/far material categories — results (SUPPORTED, floor caveat)"),
         ("v4.1b prereg", V41B_PRE, "Near/far material categories in a joint mass fit"),
         ("v4.1 post-reg", V41_POST, "Fit-term variants L0, L1, L2 — results (PARTIAL)"),
         ("v4.0c pilot", V40C, "Material categories in a joint dielectron mass fit — exploratory pilot")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a_, sTDB if a_.startswith('<b>') else sTD), P(b_, sTD), P(c_, sTDL)]
                                                       for a_, b_, c_ in chain], [28*mm, 50*mm, 92*mm]))
REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[I4] P. Ilten, J. Thaler, M. Williams, W. Xue, Dark photons from charm mesons at LHCb, Phys. Rev. D 92 (2015) "
        "115017, arXiv:1509.06765.",
        "[V1] LHCb Collaboration, The LHCb Upgrade I, JINST 19 (2024) P05065, arXiv:2305.10515.",
        "[V3] M. Alexander et al., Mapping the material in the LHCb vertex locator using secondary hadronic interactions, "
        "JINST 13 (2018) P06008, arXiv:1803.07466.",
        "[F3] A. Ilg, F. Palla, Design, performance and future prospects of vertex detectors at the FCC-ee, arXiv:2506.02675 (2025).",
        "[F4] A. Ilg, A. Macchiolo, F. Palla, The vertexing challenge at FCC-ee, arXiv:2502.04071 (2025).",
        "[F7] The IDEA detector concept for FCC-ee, arXiv:2502.21223 (2025).",
        "[N1] B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor, The preregistration revolution, Proc. Natl. "
        "Acad. Sci. USA 115 (2018) 2600.",
        f"[I1] {AUTHOR}, v4.2 pre-registration, DOI: {PRE}. [I2] {AUTHOR}, v4.1b post-registration, DOI: {V41B_POST}. "
        f"[I3] {AUTHOR}, v4.1b pre-registration, DOI: {V41B_PRE}."]
S.append(KeepTogether([P("10. References", sH1), P(REFS[0])]))
for r_ in REFS[1:-1]:
    S.append(P(r_))
S.append(KeepTogether([P(REFS[-1]), Spacer(1, 3*mm), HRFlowable(width="100%", thickness=0.5, color=GREY),
                       P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). Post-registration DOI {DOI}; "
                         f"pre-registration DOI {PRE}.", sFoot)]))
doc.build(S)
print(OUT)
