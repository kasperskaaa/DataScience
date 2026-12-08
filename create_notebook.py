#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates and executes `lab16.ipynb` summarizing Whitepaper ROI, empirical metrics,
risk register, and 5 executive figures.
"""

import sys
from pathlib import Path
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
from nbconvert.preprocessors import ExecutePreprocessor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
NB_PATH = BASE_DIR / "lab16.ipynb"


def create_and_execute_notebook() -> None:
    nb = new_notebook()
    nb.cells = [
        new_markdown_cell(
            "# Лабораторна робота №16: Подання бізнес-рішення — Whitepaper\n"
            "**Проєкт:** `ThoracicRadiology-CDSS (GraphRAG)`  \n"
            "**Дисципліна:** Вибрані розділи науки про дані | **Seed:** `42`"
        ),
        new_code_cell(
            "import json\n"
            "import pandas as pd\n"
            "from IPython.display import Image, display\n\n"
            "with open('data/whitepaper_metrics.json', encoding='utf-8') as f:\n"
            "    wm = json.load(f)\n"
            "print('Target audience:', wm['project']['target_audience'])\n"
            "print('Key message:', wm['project']['one_sentence_message'])"
        ),
        new_markdown_cell("## 1. Фінансова модель ROI та аналіз чутливості"),
        new_code_cell(
            "display(pd.DataFrame(wm['economic_model']['scenarios']))\n"
            "display(Image(filename='figures/fig1_roi_sensitivity_analysis.png', width=820))"
        ),
        new_markdown_cell("## 2. Архітектура системи та межі довіри"),
        new_code_cell("display(Image(filename='figures/fig2_cdss_architecture_trust_boundaries.png', width=840))"),
        new_markdown_cell("## 3. Емпіричні результати (ЛР 13–15) за типами запитів"),
        new_code_cell(
            "print('Lab 15 Overall Score:', wm['empirical_results']['lab15_optimized']['generation']['overall_score']['optimized'])\n"
            "print('Lab 15 Latency p95 (ms):', wm['empirical_results']['lab15_optimized']['efficiency']['latency_p95_optimized_ms'])\n"
            "display(Image(filename='figures/fig3_quality_by_query_type_before_after.png', width=820))"
        ),
        new_markdown_cell("## 4. Реєстр ризиків (7 ризиків) та дорожня карта"),
        new_code_cell(
            "display(pd.DataFrame(wm['risk_register'])[['id', 'category', 'probability', 'impact', 'score', 'verification_metric']])\n"
            "display(Image(filename='figures/fig4_risk_heatmap_matrix.png', width=650))\n"
            "display(Image(filename='figures/fig5_roadmap_and_mlops_lifecycle.png', width=820))"
        ),
    ]
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)

    ep = ExecutePreprocessor(timeout=120, kernel_name="python3")
    with open(NB_PATH, "r", encoding="utf-8") as f:
        nb_loaded = nbformat.read(f, as_version=4)
    ep.preprocess(nb_loaded, {"metadata": {"path": str(BASE_DIR)}})
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbformat.write(nb_loaded, f)
    print(f"[+] Executed notebook saved to {NB_PATH}")


if __name__ == "__main__":
    create_and_execute_notebook()
