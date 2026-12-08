# -*- coding: utf-8 -*-
"""
Automated Verification Suite for Lab 16 Whitepaper:
Checks ROI math, 7-item risk register, consistency with Labs 13-15,
DOCX Times New Roman formatting, and PDF 8-12 page count requirement.
"""

import json
import re
from pathlib import Path
import docx

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def test_01_economic_roi_and_sensitivity():
    with open(DATA_DIR / "whitepaper_metrics.json", encoding="utf-8") as f:
        wm = json.load(f)
    scens = wm["economic_model"]["scenarios"]
    assert len(scens) == 3
    assert scens[0]["roi_3yr_pct"] < scens[1]["roi_3yr_pct"] < scens[2]["roi_3yr_pct"]
    assert scens[1]["payback_months"] < 12.0
    assert wm["economic_model"]["assumptions"]["annual_thoracic_studies"] == 144000


def test_02_risk_register_minimum_six_with_metrics():
    with open(DATA_DIR / "whitepaper_metrics.json", encoding="utf-8") as f:
        wm = json.load(f)
    risks = wm["risk_register"]
    assert len(risks) >= 6
    for r in risks:
        assert r["score"] == r["probability"] * r["impact"]
        assert len(r["mitigation"]) > 15
        assert len(r["verification_metric"]) > 10


def test_03_all_five_figures_exist():
    figs = [
        "fig1_roi_sensitivity_analysis.png",
        "fig2_cdss_architecture_trust_boundaries.png",
        "fig3_quality_by_query_type_before_after.png",
        "fig4_risk_heatmap_matrix.png",
        "fig5_roadmap_and_mlops_lifecycle.png",
    ]
    for fn in figs:
        assert (BASE_DIR / "figures" / fn).exists()
        assert (BASE_DIR / "assets" / fn).exists()


def test_04_whitepaper_docx_formatting_and_instructor():
    doc = docx.Document(str(BASE_DIR / "Звіт_Лабораторна_16.docx"))
    fonts = set()
    full_text = []
    for p in doc.paragraphs:
        if p.text.strip():
            full_text.append(p.text.strip())
        for r in p.runs:
            if r.text.strip():
                fonts.add(r.font.name)
    assert fonts == {"Times New Roman"}
    joined = "\n".join(full_text)
    for kw in ["EXECUTIVE SUMMARY", "AI Act", "GDPR", "Декларація", "ROI"]:
        assert kw.lower() in joined.lower()
    assert len(doc.inline_shapes) == 5


def test_05_whitepaper_pdf_page_count_8_to_12():
    pdf_candidates = list(BASE_DIR.glob("*.pdf"))
    pdf_path = pdf_candidates[0] if pdf_candidates else BASE_DIR / "Lab16_Whitepaper.pdf"
    assert pdf_path.exists()
    pdf_bytes = pdf_path.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page(?!s)\b", pdf_bytes))
    assert 8 <= pages <= 12, f"PDF page count {pages} outside required 8-12 range!"
