#!/usr/bin/env python3
"""v4.2 Pre-Registration PDF generator. Reads only the pre-freeze closure (G0), the exploratory pilot
(seeds 860-873), the resolution reference (seed 0), the smoke log, the logic-test output and the
published v4.1b results. No registered seed (900-1049) is read; none exists at freeze."""
import os, io, json, re, hashlib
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
DOI = '10.5281/zenodo.25590694'
V41B_POST = '10.5281/zenodo.25548836'
V41B_PRE = '10.5281/zenodo.25436040'
V41_POST = '10.5281/zenodo.25388157'
V40C = '10.5281/zenodo.25236454'
V40_POST = '10.5281/zenodo.25116853'
DATE = '2026-12-25'
AUTHOR = 'Won Shik Paik'


def J(f):
    return json.load(open(os.path.join(_DIR, f)))


CLO = J('v42_prefreeze_closure.json')
PIL = J('v42_pilot_results.json')
REF = J('v42_resolution_reference.json')
PUB = J('v41b_prereg_results.json')
SMOKE = open(os.path.join(_DIR, 'smoke_run.log')).read()
LT = re.search(r'(\d+)/(\d+) passed', open(os.path.join(_DIR, 'logic_tests_v42_output.txt')).read())
RMD5 = hashlib.md5(open(os.path.join(_DIR, 'run_v42_prereg.py'), 'rb').read()).hexdigest()
PA = PIL['analysis']
PC = PA['cells']
KG = PIL['config']['k_grid']
PUBC = PUB['analysis']['conditions']
SG = REF['samples']['sig']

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
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.55), dpi=220, gridspec_kw=dict(width_ratios=[1.45, 1]))
    a = ax[0]
    deg = REF['degeneracy_sigma_z_mm']
    st, il = SG['sz_toy_pct'], SG['sz_ilten_pct']
    rows = [('toy MC σ_z (k = 1)', st[0], st[4], st[2], C1c, f"{st[2]:.1f} mm"),
            ('near/far degeneracy', deg, deg, deg, INK, f"{deg:.1f} mm"),
            ('field-free two-track\nestimate [I4]', il[0], il[4], il[2], C2c, f"≈ {il[2]:.0f} mm")]
    a.axvspan(deg, 1e3, color=SHADE, zorder=0)
    a.text(deg * 1.2, 2.55, 'beyond degeneracy:\ncategories cannot separate', fontsize=5.8, color=INK2, va='center')
    labels = []
    for y, (lab, lo, hi, med, col, txt) in zip((2, 1, 0), rows):
        if hi > lo:
            a.plot([lo, hi], [y, y], color=col, lw=6, alpha=0.28, solid_capstyle='round', zorder=2)
        a.plot([med], [y], 'o', color=col, ms=7, mec='white', mew=1.2, zorder=3)
        a.text(max(hi, med) * 1.35, y, txt, fontsize=7, color=col, ha='left', va='center', fontweight='bold')
        labels.append(lab)
    a.set_xscale('log'); a.set_xlim(0.1, 2000); a.set_ylim(-0.6, 2.95)
    a.set_yticks([2, 1, 0]); a.set_yticklabels(labels, fontsize=6.6, color=INK)
    a.tick_params(axis='y', length=0)
    a.set_xlabel('longitudinal vertex resolution σ_z (mm, log scale)', fontsize=6.8)
    a.set_title('(a) where the toy sits: median, bar = 5–95% of signal', fontsize=7, loc='left', color=INK)
    _clean(a, ygrid=False); a.xaxis.grid(True, color=GRID, lw=0.6, which='major')
    b = ax[1]
    xs, fr = np.array(REF['near_coverage']['sigma_z_mm']), np.array(REF['near_coverage']['fraction'])
    b.axvspan(deg, 5, color=SHADE, zorder=0)
    b.fill_between(xs, 0, fr, color=C1c, alpha=0.10, lw=0)
    b.plot(xs, fr, color=C1c, lw=1.6)
    for k in KG:
        f = float(np.interp(min(k, 5), xs, fr))
        b.plot([k], [f], 'o', color=C1c if k <= deg else INK2, ms=4, mec='white', mew=0.8, zorder=3)
    b.annotate('k = 1 (toy)', xy=(1, float(np.interp(1, xs, fr))), xytext=(1.25, 0.20), fontsize=6.2, color=INK,
               arrowprops=dict(arrowstyle='-', color=INK2, lw=0.6))
    b.text(deg + 0.08, 0.08, f'{deg:.1f} mm:\nwindow = half\nmodule spacing', fontsize=5.8, color=INK2)
    b.set_xlim(0, 4.6); b.set_ylim(0, 1.06)
    b.set_xlabel('common σ_z (mm)', fontsize=6.8); b.set_ylabel('module region labelled "near"', fontsize=6.8)
    b.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    b.set_title('(b) near window = half-width + 2σ_z', fontsize=7, loc='left', color=INK)
    _clean(b)
    fig.tight_layout(w_pad=2.0)
    return png(fig)


def fig2():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6), dpi=220, gridspec_kw=dict(width_ratios=[1.6, 1]))
    a = ax[0]
    k = np.array(KG); deg = REF['degeneracy_sigma_z_mm']
    r100 = np.array([PC[ck(q, 100)]['R_cat'] for q in KG]); r0 = np.array([PC[ck(q, 0)]['R_cat'] for q in KG])
    rn = np.array([PC[ck(q, 100)]['R_null'] for q in KG])
    a.axvspan(deg, 5, color=SHADE, zorder=0)
    a.text(deg * 1.05, 0.635, 'past\ndegeneracy', fontsize=5.8, color=INK2, va='bottom')
    a.fill_between(k, r100, rn, where=r100 < rn, interpolate=True, color=C1c, alpha=0.12, lw=0, zorder=1)
    hn, = a.plot(k, rn, color=NULLC, lw=1.2, ls=(0, (4, 2)), zorder=2)
    h0, = a.plot(k, r0, color=C2c, lw=1.4, marker='o', ms=3.8, mec='white', mew=0.8, zorder=3)
    h1, = a.plot(k, r100, color=C1c, lw=1.6, marker='o', ms=4.2, mec='white', mew=0.8, zorder=4)
    for (q, x), col in (((0.25, 100), C1c), ((0.5, 100), C1c), ((1.0, 100), C1c), ((1.0, 0), C2c)):
        bt = PA['bootstrap'].get(ck(q, x))
        if bt and bt.get('lo95') is not None:
            off = 1.06 if x == 0 else 1.0
            a.vlines(q * off, bt['lo95'], bt['hi95'], color=col, lw=1.0, alpha=0.8, zorder=3)
    a.axhline(1, color=INK2, lw=0.6)
    a.legend([h1, h0, hn], ['R_cat, x = 100', 'R_cat, x = 0', 'R_null, x = 100 (floor artefact)'], fontsize=6.2, frameon=False,
             loc='lower right', bbox_to_anchor=(0.80, 0.02), handlelength=2.2)
    a.text(0.55, 0.905, 'gain beyond\nthe floor artefact', fontsize=6, color=C1c, ha='center')
    a.set_xscale('log'); a.minorticks_off(); a.set_xticks(KG); a.set_xticklabels([f'{q:g}' for q in KG])
    a.set_xlim(0.21, 4.8); a.set_ylim(0.62, 1.02)
    a.set_xlabel('resolution scale k (≈ σ_z in mm)', fontsize=6.8); a.set_ylabel('R = UL_joint / UL_single', fontsize=6.8)
    a.set_title('(a) category ratio vs resolution (lower is better)', fontsize=7, loc='left', color=INK)
    _clean(a)
    b = ax[1]
    d = rn - r100
    cols = [C1c if v > 0.005 else NULLC for v in d]
    b.barh(range(len(KG))[::-1], 100 * d, color=cols, height=0.62)
    for y, (q, v) in enumerate(zip(KG[::-1], d[::-1])):
        b.text(100 * v + (0.6 if v >= 0 else -0.6), y, f"{100 * v:+.1f}", fontsize=6.2, va='center',
               ha='left' if v >= 0 else 'right', color=INK)
    b.set_yticks(range(len(KG))); b.set_yticklabels([f'k = {q:g}' for q in KG[::-1]], fontsize=6.3)
    b.axvline(0, color=INK2, lw=0.6)
    b.set_xlim(-6, 32)
    b.set_xlabel('D = R_null − R_cat (percentage points)', fontsize=6.8)
    b.set_title('(b) gain beyond the floor, x = 100', fontsize=7, loc='left', color=INK)
    _clean(b, ygrid=False); b.xaxis.grid(True, color=GRID, lw=0.6); b.set_axisbelow(True)
    fig.tight_layout(w_pad=1.8)
    return png(fig)


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v4.2_Pre-Registration_Vertex-Resolution-Scan-of-Near-Far-Material-'
                   f'Categories-in-Joint-Dielectron-Mass-Fit-in-Simplified-LHCb-VELO-Geometry_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v4.2 Pre-Registration', author=AUTHOR)
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v4.2 — Pre-Registration", sTitle))
S.append(P("Vertex-Resolution Scan of Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified "
           "LHCb VELO Geometry", sSubMain))
S.append(P(f"{AUTHOR} (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {DOI}"
           f"&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Follows: v4.1b pre-registration, DOI {V41B_PRE}; v4.1b "
           f"post-registration, DOI {V41B_POST}", sSub))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY)); S.append(Spacer(1, 4*mm))

R1X, R10 = PUBC['L0,100']['R_cat'], PUBC['L0,0']['R_cat']
g0 = CLO['g0']
S.append(P("1. Abstract", sH1))
S.append(P(
    f"v4.1b (DOI {V41B_POST}) found that a joint near/far fit of the dielectron mass after the full material-tag cut "
    f"lowers the toy expected-limit indicator ({Rc} = {R10:.4f} at overlay x = 0, {R1X:.4f} at x = 100), with the x = 0 "
    f"result set mostly by the background floor. The near/far boundary is built from the longitudinal vertex "
    f"resolution {sz}, which v4.1b held at the toy's value of about 1 mm. v4.2 scales {sz} of every candidate by "
    f"k = {', '.join(f'{k:g}' for k in KG)} with the same normal draws, re-calibrates the cut at each k, and records "
    f"{Rc} at x = 0 and 100 on 100 new seeds (900–999; calibration 1000–1049). It adds {Rn}, the ratio that the floor "
    f"rule alone gives for the same signal split, so that a gain is counted only where {Rc} lies below it. The primary "
    f"prediction is that at k = 1 and x = 100 the difference D = {Rn} − {Rc}, recomputed in each paired-bootstrap "
    f"replicate, has a 95% lower bound above zero; further predictions are that a finer resolution strengthens the gain "
    f"and that beyond k ≈ 2.8, where the near window covers the module region, the categories lose their separating "
    f"power and no gain beyond the floor artefact remains."))
S.append(P(
    f"<b>Not a VELO-like resolution.</b> For this 17 MeV signal the toy's opening angle has a median of "
    f"{SG['alpha_mrad_pct'][2]:.2f} mrad; in a field-free VELO the free two-track vertex resolution estimated as in "
    f"[I4] has a median of about {SG['sz_ilten_pct'][2]:.0f} mm ({SG['sz_ilten_pct'][0]:.0f}–{SG['sz_ilten_pct'][4]:.0f} mm "
    f"for 5–95%), far beyond the degeneracy point. This number is the literature approximation applied to the toy's "
    f"kinematics for a free two-track vertex fit; it is not a measured LHCb value and not the resolution of the Upgrade I "
    f"VELO in general (primary and multi-track vertices are resolved far better). The scan is a sensitivity study of the "
    f"toy category method, not a prediction for LHCb.", sBox))
S.append(P(
    f"<b>Pre-freeze status.</b> G0 reproduced {g0['n_values']} published v4.1b template values at k = 1 with "
    f"{g0['n_mismatches']} mismatches; smoke test {'PASS' if 'PASS' in SMOKE else 'FAIL'}; logic tests {LT.group(1)}/"
    f"{LT.group(2)} passed; an exploratory pilot (seeds 860–873) set the predictions. Seeds 900–1049 have not been run.",
    sGreen))

S.append(P("Notation", sH2))
nt = [["k", f"resolution scale: {sz} → k {sz} and z<sub>m</sub> → z + k (z<sub>m</sub> − z) for every candidate; "
            f"k = 1 is the published toy (median {sz} = 1.00 mm), so k is read as an equivalent {sz} in mm"],
      ["near, far", f"near if z<sub>m</sub> lies within the band half-width + 2{sz} of any band centre; far otherwise"],
      ["single, joint", "mass fit of one summed spectrum (7 bins); simultaneous fit of near and far (2 × 7 bins)"],
      ["UL", "the pilot's expected-limit indicator (lower is better); not an analysis limit"],
      [Rc, f"{ULj}/{ULs} for the same selected candidates"],
      [Rn, f"{Rc} with the same signal templates and zero background, so every bin is the floor: the floor artefact"],
      ["x", "pile-up overlay strength of the toy (0 or 100)"],
      ["floor", "minimum expected background per bin (0.05 registered; 0.02 and 0.10 reported)"],
      ["B<sub>raw</sub>", "seed-averaged background after the cut, before the floor"]]
S.append(table(H(["Symbol", "Meaning"]), [[P(a, sTDB), P(b, sTDL)] for a, b in nt], [24*mm, 146*mm]))

S.append(P("2. Background and Question", sH1))
S.append(P(
    f"<b>The floor artefact.</b> In the pilot statistic the single model sums the floored near and far templates, so a "
    f"mass bin that is empty in both categories carries twice the floor in the single fit but only one floor per "
    f"category in the joint fit. When the selected background is mostly floor, the joint fit is favoured whatever the "
    f"categories contain. In the v4.2 pilot, setting the background to zero gives {Rn} ≈ "
    f"{min(PC[ck(k, 100)]['R_null'] for k in KG):.2f}–{max(PC[ck(k, 100)]['R_null'] for k in KG):.2f} at every k: a gain "
    f"of about 5% that carries no material information. This is the quantitative form of the main caveat of v4.1b "
    f"(its L1 cells and its x = 0 floor dependence), and v4.2 uses {Rn} as the reference."))
S.append(P(
    f"<b>The resolution.</b> The near window grows with {sz}; at {sz} ≈ (6.25 − 0.65)/2 = 2.8 mm it reaches half the "
    f"module spacing and covers the whole module region (Figure 1b), so the categories can no longer differ. The toy's "
    f"{sz} comes from the parent generator's 1.0 mm 'pixel-quality' cap ({100 * SG['sz_toy_frac_at_cap']:.0f}% of "
    f"signal candidates sit at it) with a tangent-point term for a 3.8 T field. The LHCb VELO sits in an almost "
    f"field-free region. There the free two-track vertex resolution is about √(σ<sub>IP</sub>(e<super>+</super>)² + "
    f"σ<sub>IP</sub>(e<super>−</super>)²)/α [I4, Eq. B4], with σ<sub>IP</sub> = (11.0 + 13.1 GeV/p<sub>T</sub>) μm [I4, "
    f"Eq. B1]. Applied to the toy signal's opening angles and momenta, this approximation gives "
    f"{SG['sz_ilten_pct'][2]:.0f} mm at the median (an estimate, not a measured value), and "
    f"{100 * SG['sz_ilten_frac_below_2p8mm']:.1f}% of candidates below 2.8 mm (Figure 1a). Secondary hadronic "
    f"interactions with three or more tracks had about 0.4 mm in z in the pre-upgrade VELO [V3] and primary vertices with 25 tracks 0.071 mm [V4]; a two-track "
    f"vertex with a sub-mrad opening angle is a different regime. Real analyses localise such pairs by their hit "
    f"pattern relative to the modules rather than by a free vertex fit [I4]."))
S.append(RLImage(fig1(), width=165*mm, height=165*mm * 2.55 / 7.2))
S.append(P("Figure 1. (a) Longitudinal resolution of base-selected signal candidates (unregistered seed 0): dot = "
           "median, bar = 5–95% range, for the toy's per-event σ<sub>z</sub> and for the field-free free-vertex "
           "estimate of [I4] applied to the toy kinematics (an estimate, not a measured value); the shaded region lies "
           "beyond the degeneracy point. (b) Fraction of the module region z = 25–162.5 mm inside the near window for a "
           "common σ<sub>z</sub>; dots mark the scan points.", sCap))
S.append(P(
    "<b>Change from the plan in v4.1b.</b> The v4.1b pre-registration planned a σ<sub>z</sub> scan 'towards VELO-like "
    "values' with the fit-term variants L0 and L1. The literature check above shows that VELO-like values for this "
    "signal lie beyond the point where the categories exist, and v4.1b showed that L1 removes all background after the "
    "cut. v4.2 therefore scans the toy method around its own resolution, includes one point past the degeneracy as a "
    "collapse check, and runs L0 only. The VELO-like regime needs a different category definition (hit pattern), which "
    "is left to a later study.", sBody))
S.append(P(f"<b>Question.</b> Within the toy, how does the near/far gain depend on {sz}; does it exceed the floor "
           f"artefact at the toy resolution; and does it disappear past the degeneracy point?", sBox))

S.append(P("3. Design", sH1))
S.append(P("3.1 Samples and selection", sH2))
rows = [["Geometry, response", "simplified LHCb VELO of v4.0 (13 bands), configuration A1, F_MAT = 0.25; arm M; "
                               "17 MeV ALP; conversion background with the 1% tail trimming; fit term L0 as published"],
        ["Resolution scale", f"k ∈ {{{', '.join(f'{k:g}' for k in KG)}}}; applied to the base samples of each seed "
                             f"before the pile-up overlay, so the material tag, Δχ²<sub>L</sub>, λ<sub>pos</sub>, the trim "
                             f"and the near window all see the same scaled {sz}; the fit-noise scale τ<sub>0</sub> stays the "
                             f"seed's k = 1 value; k = 1 returns the published arrays bit for bit"],
        ["Overlay", "x = 0 and x = 100"],
        ["Seeds", "evaluation 900–999 (100); calibration 1000–1049 (50); excluded 50–873 (v3.5–v4.1b and the v4.2 "
                  "pilot)"],
        ["Full-tag cut", "for each (k, x): the v3.5 scan scan1 on every calibration seed; t = median_low of the 50 values "
                         "('none' = −∞); the same t and events enter the single and the joint fit"],
        ["Released diagnostic", "the same categories with no full-tag cut, for every (k, x)"]]
S.append(table(H(["Item", "Value"]), [[P(a, sTDL), P(b, sTDL)] for a, b in rows], [34*mm, 136*mm]))
S.append(P("3.2 Statistic (unchanged from v4.1b)", sH2))
for t in [
    "• Mass bins 0, 10, 14, 17, 20, 24, 35, 60 MeV; per-seed weighted yields averaged over the evaluation seeds into one "
    "template per hypothesis and category; floor 0.05 on every near and far bin; the single model uses the sum of the "
    "same floored templates.",
    "• Ordering Σ n ln(1 + μs/b), CLs-like ratio at the background-only median, 0.05 crossing by Brent's method (xtol "
    "1e-5), 16,000 Poisson draws, toy seed 7261. The functions are imported from the published v4.1b runner (MD5-checked).",
    f"• {Rn}(k, x): the same statistic with the background template set to zero before the floor. It depends only on "
    f"the signal split and the floor rule. D = {Rn} − {Rc}; D &gt; 0 means a gain beyond the floor artefact.",
]:
    S.append(P(t, sBullet))
S.append(P("3.3 Paired bootstrap and floor sensitivity", sH2))
S.append(P(
    "For (k, x) = (0.25, 100), (0.5, 100), (1.0, 100) and (1.0, 0): 200 replicates of 100 seed indices drawn with "
    "replacement (numpy default_rng, seed 42201), the same index sets for every cell; single and joint templates averaged "
    "over the same drawn seeds. Because R<sub>null</sub> also depends on the signal templates, it is recomputed in "
    "every replicate from the same drawn seeds, and D = R<sub>null</sub> − R<sub>cat</sub> is formed replicate by "
    "replicate; a replicate in which either fit fails is a failed draw. 95% intervals from the 2.5 and 97.5 "
    "percentiles. As in v4.1b the draws need not be "
    "centred on the point value and the interval is read as a stability check against a fixed reference, not as a "
    "calibrated confidence interval or a formal significance test. The cells were limited to those the predictions use "
    "because each pair of fits takes about 4 s. Floors 0.02 and "
    "0.10 are evaluated for every (k, x) and reported without prediction."))
S.append(P("3.4 Failure handling", sH2))
for t in [
    "• <b>Closure.</b> If G0 fails, the runner stops before any calibration or evaluation seed is generated (exit 2); "
    "verdict NOT EVALUATED.",
    "• <b>Root search.</b> A UL with no 0.05 crossing in [10<super>−6</super>, 0.5] is recorded as missing, never "
    "replaced; a prediction that needs it is NOT EVALUABLE; a bootstrap interval needs at most 10 of 200 failures. If "
    "any of C1–C4 is NOT EVALUABLE the verdict is INDETERMINATE.",
    "• <b>Environment.</b> Python, NumPy and SciPy versions are written to the closure and results files.",
]:
    S.append(P(t, sBullet))

S.append(P("4. Gates and Pre-Freeze Runs", sH1))
rows = [["G0", "v4.1b reproduction", f"at k = 1, the per-seed L0 templates of v4.1b seeds 700–704 (thresholds 9 and 8, "
                                     f"x = 0 and 100; s and b, cut and released, near and far: {g0['n_values']} values) "
                                     f"equal v41b_prereg_templates.csv exactly"],
        ["G1", "Structure", "registered seeds disjoint from each other and from 50–873; every threshold defined; worker "
                            "state and L0 identity checked; selected ≤ base yields; templates finite; 100 seeds × 14 "
                            "cells complete"]]
S.append(table(H(["Gate", "Name", "Criterion"]), [[P(a, sTDB), P(b, sTDL), P(c, sTDL)] for a, b, c in rows],
               [14*mm, 30*mm, 126*mm]))
for t in [
    f"• <b>G0:</b> {'PASS' if g0['passed'] else 'FAIL'}; {g0['n_values']} values, {g0['n_mismatches']} mismatches.",
    f"• <b>Smoke test</b> on unregistered seeds 0–3 (calibration 4–5), 2 bootstrap draws: "
    f"{'PASS' if 'PASS' in SMOKE else 'FAIL'}; only pass/fail and the thresholds of seeds 4–5 were printed.",
    f"• <b>Logic tests:</b> {LT.group(1)}/{LT.group(2)} passed (published inputs, seed sets, the resolution scale and "
    f"its k = 1 identity, the near-window degeneracy, decision boundaries, verdict).",
    f"• <b>Environment at freeze:</b> Python {CLO['environment']['python']}, NumPy {CLO['environment']['numpy']}, "
    f"SciPy {CLO['environment']['scipy']}.",
]:
    S.append(P(t, sBullet))
S.append(P("4.1 Exploratory pilot (not registered)", sH2))
S.append(P(
    f"Seeds 860–867 (calibration 870–873), the full registered procedure with 50 bootstrap draws. The pilot informed the "
    f"predictions and the k grid; its seeds are excluded from the registered run. With eight seeds the selected "
    f"background is a few events in total and many cells are entirely floor; the pilot's k = 1, x = 100 value "
    f"({PC[ck(1, 100)]['R_cat']:.3f}) lies above the whole v4.1b bootstrap range and differs from v4.1b's "
    f"({R1X:.4f}) by more than the C4 margin, which shows the seed noise at this sample size. Applied to the pilot, "
    f"the predictions of Section 5 give: {', '.join(p['id'] for p in PIL['predictions'] if p['status'] == 'CONFIRMED')} "
    f"confirmed; {', '.join(p['id'] for p in PIL['predictions'] if p['status'] == 'REFUTED')} refuted. C1 and C4 are "
    f"kept as registered predictions because they rest on the 100-seed v4.1b result, not on the eight-seed pilot; the "
    f"pilot shows that they can fail."))
rows = []
for k in KG:
    a, b = PC[ck(k, 0)], PC[ck(k, 100)]
    rows.append([f'{k:g}', f"{a['threshold']:g} / {b['threshold']:g}", f"{a['B_raw_total']:.2f} / {b['B_raw_total']:.2f}",
                 f"{a['near_frac_sig_base']:.2f}", f"{a['R_cat']:.3f}", f"{b['R_cat']:.3f}", f"{b['R_null']:.3f}",
                 f"{100 * (b['R_null'] - b['R_cat']):+.1f}",
                 f"{b['floors']['0.02']['R_cat']:.3f} / {b['floors']['0.1']['R_cat']:.3f}"])
S.append(table(H(["k", "t (x = 0 / 100)", "B<sub>raw</sub> (0 / 100)", "near frac. signal", f"{Rc} x = 0",
                  f"{Rc} x = 100", f"{Rn} x = 100", "D, x = 100 (pp)", "x = 100: floor 0.02 / 0.10"]),
               [[P(c, sTD) for c in r] for r in rows],
               [12*mm, 19*mm, 21*mm, 16*mm, 16*mm, 17*mm, 17*mm, 18*mm, 34*mm]))
S.append(P("Table 1. Pilot cells (seeds 860–867). Signal near fraction over base candidates at x = 0. "
           "D = R<sub>null</sub> − R<sub>cat</sub> in percentage points (point values; the registered C1 and S2 use "
           "its paired-bootstrap lower bound).", sCap))
S.append(RLImage(fig2(), width=165*mm, height=165*mm * 2.6 / 7.2))
S.append(P("Figure 2. Pilot (8 seeds). (a) R<sub>cat</sub> against k at x = 0 and 100 with 50-draw bootstrap 95% "
           "ranges where computed, and R<sub>null</sub> at x = 100 (dashed); the shaded band between them is the gain "
           "beyond the floor artefact. (b) D = R<sub>null</sub> − R<sub>cat</sub> at x = 100. Above k ≈ 1.5 the pilot "
           "cells coincide with the floor artefact.", sCap))

S.append(P("5. Predictions", sH1))
pr = [["C1", "Core (primary)", f"95% lower bound of D(1.0, 100) &gt; 0, D = {Rn} − {Rc} per paired-bootstrap replicate"],
      ["C2", "Core", f"{Rc}(0.25, 100) &lt; {Rc}(0.5, 100) &lt; {Rc}(1.0, 100)"],
      ["C3", "Core", f"signal near fraction at k = 4.0 (x = 0) &gt; 0.90 and {Rc}(4.0, 100) ≥ {Rn}(4.0, 100) − 0.02"],
      ["C4", "Core", f"|{Rc}(1.0, 100) − {R1X:.4f}| &lt; 0.10 (v4.1b registered value)"],
      ["S1", "Secondary", f"{Rc}(0.25, 0) &lt; {Rc}(1.0, 0)"],
      ["S2", "Secondary", f"95% lower bound of D(1.0, 0) ≤ 0 (per paired-bootstrap replicate)"],
      ["D1", "Diagnostic", f"{ULj}(released)/{ULj}(cut) &gt; 1 for every k at x = 100"]]
S.append(table(H(["ID", "Tier", "Criterion"]), [[P(a, sTDB), P(b, sTDL), P(c, sTDL)] for a, b, c in pr],
               [12*mm, 28*mm, 130*mm]))
S.append(P("5.1 Expectations", sH2))
pub_hi = PUB['analysis']['bootstrap']['L0,100']['hi95']
for t in [
    f"<b>C1.</b> In v4.1b the x = 100 upper bound of {Rc} was {pub_hi:.4f}, below the pilot's {Rn}(1.0, 100) = "
    f"{PC[ck(1, 100)]['R_null']:.3f}; at x = 100 only one bin was floored, so the gain there is expected to carry "
    f"material information. This is the claim of v4.1b restated against the floor artefact (pilot: D lower bound "
    f"{PA['bootstrap'][ck(1, 100)]['D_lo95']:+.3f}).",
    f"<b>C2, S1.</b> A finer {sz} narrows the near window, the tag rejects conversions harder and the remaining "
    f"background concentrates in the near category, leaving a cleaner far category; in the pilot {Rc} fell to "
    f"{PC[ck(0.25, 100)]['R_cat']:.2f} at k = 0.25.",
    f"<b>C3.</b> At k = 4.0 the near window covers the module region. The categories do not vanish (they still differ "
    f"at the edges of the module region and by the per-event {sz}), but they lose their separating power, and any "
    f"remaining gain should be the floor artefact (pilot: {Rc} = {PC[ck(4, 100)]['R_cat']:.3f}, {Rn} = "
    f"{PC[ck(4, 100)]['R_null']:.3f}). The margin 0.02 allows for template noise.",
    "<b>C4.</b> The k = 1 cell repeats v4.1b on independent seeds; the margin 0.10 covers about the width of the v4.1b "
    "bootstrap range.",
    f"<b>S2.</b> v4.1b's x = 0 upper bound of {Rc} ({PUB['analysis']['bootstrap']['L0,0']['hi95']:.4f}) lay above the "
    f"pilot's {Rn}(1.0, 0) = {PC[ck(1, 0)]['R_null']:.3f}: without overlay the k = 1 gain is not expected to be resolved "
    f"from the floor artefact (pilot: D lower bound {PA['bootstrap'][ck(1, 0)]['D_lo95']:+.3f}).",
    "<b>D1.</b> In v4.1b releasing the cut made the joint limit about twice as large; this is expected at every k.",
]:
    S.append(P(t, sBody))
S.append(P("5.2 Decision rules", sH2))
for t in [
    "• <b>Margins.</b> Compared quantities are rounded to 10 decimals; criteria are as written (strict where "
    "'&lt;' or '&gt;', inclusive where '≥' or '≤').",
    "• <b>Verdict.</b> NOT EVALUATED if a gate fails; INDETERMINATE if any of C1–C4 is NOT EVALUABLE. C1 is primary: if "
    "it is refuted the verdict is NOT SUPPORTED. SUPPORTED if C1–C4 are all confirmed; PARTIAL if C1 is confirmed and "
    "any of C2–C4 is refuted.",
    "• <b>Reporting.</b> All 14 (k, x) cells with thresholds, B<sub>raw</sub>, floored bins, signal near fractions, "
    f"{Rc}, {Rn}, both floor variations and the released diagnostic; the bootstrap draws; per-seed templates.",
]:
    S.append(P(t, sBullet))

S.append(P("6. Interpretive Limits", sH1))
for t in [
    f"• The scan multiplies the toy's {sz}; it does not model a field-free VELO, a hit-pattern localisation or a "
    "resolution that depends on the distance to the next module. Results describe the toy method, not LHCb.",
    "• The geometry is the one-dimensional line-of-flight caricature of v4.0 at η = 2; the only background is material "
    "conversions; the UL is the pilot's indicator with fixed templates and an ad hoc floor.",
    f"• {Rn} measures the floor artefact for one floor value and one signal split; it is a reference, not a correction, "
    "and the background-model follow-up is still needed to remove the floor altogether.",
    "• The bootstrap reflects the finite seed sample only; template statistics within a seed and the toy draws are fixed.",
]:
    S.append(P(t, sBullet))

S.append(P("7. Archived Code and Outputs", sH1))
S.append(P(
    f"run_v42_prereg.py (md5 {RMD5}; --closure, --pilot, --smoke, full run), logic_tests_v42.py and its output, "
    "v42_resolution_reference.py and v42_resolution_reference.json, v42_prefreeze_closure.json, v42_pilot_results.json, "
    "v42_pilot_templates.csv, v42_pilot_prediction_scorecard.csv, pilot_run.log, closure_run.log, smoke_run.log, "
    "generate_v42_prereg.py; unchanged and MD5-verified: run_v41b_prereg.py and its published outputs "
    "(v41b_prereg_results.json, v41b_prereg_templates.csv, v41b_prereg_prediction_scorecard.csv), run_v41_prereg.py, "
    "fitterm_v41.py, run_v40b_prereg.py … run_v32_prereg.py, fitterm_v33.py, pileup_v32.py, velo_geom_v40.py, reference "
    "data and frozen/. The registered run writes v42_registered_closure.json, v42_prereg_results.json, "
    "v42_prereg_templates.csv and v42_prereg_prediction_scorecard.csv."))

S.append(P("8. Future Directions", sH1))
S.append(P("Plan only: criteria and margins of later studies are fixed in their own pre-registrations. Order: v4.2 → "
           "background-model follow-up → hit-pattern categories → later candidates.", sBox))
for t in [
    "• <b>Background-model follow-up.</b> A conversion sample large enough to fill the selected templates, or the shape "
    f"taken from the uncut sample with the normalisation from the cut, fixed in advance in place of the floor. {Rn} "
    "is then expected to approach 1, so that the remaining gain can be read as information; whether it does is to be "
    "checked in that study, not assumed.",
    "• <b>Hit-pattern categories.</b> A field-free response in which the pair is located by the first module with hits "
    "rather than by a free vertex, so that categories exist at VELO-like resolution [I4].",
    "• <b>Resolution-aware longitudinal term and later candidates.</b> Δχ²<sub>L</sub> with the band profile convolved "
    f"with {sz}; π<super>0</super> Dalitz pairs as a second background class; a two-dimensional geometry. Full-chain "
    "simulation is outside the scope of this series.",
]:
    S.append(P(t, sBullet))

S.append(P("9. DOI Chain", sH1))
chain = [("<b>v4.2 prereg</b>", DOI, "Vertex-resolution scan of the near/far categories (this document)"),
         ("v4.1b post-reg", V41B_POST, "Near/far material categories — results (SUPPORTED, floor caveat)"),
         ("v4.1b prereg", V41B_PRE, "Near/far material categories in a joint mass fit — follow-up of v4.0c"),
         ("v4.1 post-reg", V41_POST, "Fit-term variants L0, L1, L2 — results (PARTIAL)"),
         ("v4.0c pilot", V40C, "Material categories in a joint dielectron mass fit — exploratory pilot"),
         ("v4.0 post-reg", V40_POST, "Two-stage discriminator in a simplified Run 3 LHCb VELO geometry — results")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a, sTDB if a.startswith('<b>') else sTD), P(b, sTD), P(c, sTDL)]
                                                       for a, b, c in chain], [28*mm, 50*mm, 92*mm]))

REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[I4] P. Ilten, J. Thaler, M. Williams, W. Xue, Dark photons from charm mesons at LHCb, Phys. Rev. D 92 (2015) "
        "115017, arXiv:1509.06765 (Appendix B: Eqs. B1 and B4).",
        "[V1] LHCb Collaboration, The LHCb Upgrade I, JINST 19 (2024) P05065, arXiv:2305.10515.",
        "[V3] M. Alexander et al., Mapping the material in the LHCb vertex locator using secondary hadronic interactions, "
        "JINST 13 (2018) P06008, arXiv:1803.07466.",
        "[V4] R. Aaij et al. (LHCb VELO Group), Performance of the LHCb Vertex Locator, JINST 9 (2014) P09007, "
        "arXiv:1405.7808.",
        "[N1] B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor, The preregistration revolution, Proc. Natl. "
        "Acad. Sci. USA 115 (2018) 2600.",
        f"[I1] {AUTHOR}, v4.1b pre-registration, DOI: {V41B_PRE}. [I2] {AUTHOR}, v4.1b post-registration, DOI: "
        f"{V41B_POST}. [I3] {AUTHOR}, v4.0c exploratory pilot, DOI: {V40C}."]
S.append(KeepTogether([P("10. References", sH1), P(REFS[0])]))
for r in REFS[1:-1]:
    S.append(P(r))
S.append(KeepTogether([P(REFS[-1]), Spacer(1, 3*mm), HRFlowable(width="100%", thickness=0.5, color=GREY),
                       P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). Pre-registration DOI {DOI}.", sFoot)]))
doc.build(S)
print(OUT)
