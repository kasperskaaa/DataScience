#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Executive Whitepaper Figure Generator (300 DPI) for Lab 16
Generates 5 publication-grade visuals and mirrors them to figures/, assets/, plots/.
"""

import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
FIG_DIRS = [BASE_DIR / "figures", BASE_DIR / "assets", BASE_DIR / "plots"]
for d in FIG_DIRS:
    d.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "figure.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})


def save_fig(fig: plt.Figure, name: str) -> None:
    p = FIG_DIRS[0] / name
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    for d in FIG_DIRS[1:]:
        shutil.copy2(p, d / name)
    print(f"  [+] Saved {name}")


def generate_all_figures() -> None:
    print("[*] Generating 5 executive 300 DPI figures for Lab 16 Whitepaper...")
    with open(DATA_DIR / "whitepaper_metrics.json", encoding="utf-8") as f:
        wm = json.load(f)

    # -------------------------------------------------------------------------
    # Fig 1: ROI & Sensitivity Analysis (Result 1)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.6))
    scens = wm["economic_model"]["scenarios"]
    names = [s["scenario"] for s in scens]
    net_yr1 = [s["net_benefit_year1_usd"] / 1000.0 for s in scens]
    net_3yr = [s["net_benefit_3yr_usd"] / 1000.0 for s in scens]
    rois = [s["roi_3yr_pct"] for s in scens]
    paybacks = [s["payback_months"] for s in scens]

    x = np.arange(len(names))
    w = 0.35
    ax1.bar(x - w / 2, net_yr1, w, label="Чистий ефект 1-й рік ($ тис.)", color="#0D6EFD", edgecolor="#222")
    ax1.bar(x + w / 2, net_3yr, w, label="Чистий ефект за 3 роки ($ тис.)", color="#198754", edgecolor="#222")
    for i, (v1, v3) in enumerate(zip(net_yr1, net_3yr)):
        ax1.text(i - w / 2, v1 + 8, f"${v1:.0f}k", ha="center", fontsize=8.5, fontweight="bold", color="#0D6EFD")
        ax1.text(i + w / 2, v3 + 8, f"${v3:.0f}k", ha="center", fontsize=8.5, fontweight="bold", color="#198754")
    ax1.set_xticks(x)
    ax1.set_xticklabels(names)
    ax1.set_ylabel("Тисяч USD ($k)")
    ax1.set_ylim(0, max(net_3yr) * 1.2)
    ax1.set_title("Чистий економічний ефект (1 та 3 роки)")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.legend()

    bars = ax2.bar(names, rois, color=["#6C757D", "#0D6EFD", "#198754"], edgecolor="#222", width=0.5)
    for bar, r, pb in zip(bars, rois, paybacks):
        ax2.text(bar.get_x() + bar.get_width() / 2, r + 12, f"ROI: {r:.0f}%\n(Окупність: {pb} міс.)", ha="center", fontsize=8.5, fontweight="bold")
    ax2.set_ylabel("3-річний ROI (%)")
    ax2.set_ylim(0, max(rois) * 1.28)
    ax2.set_title("Аналіз чутливості ROI та строку окупності")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    fig.suptitle("Економічна цінність ThoracicRadiology-CDSS (144 тис. досліджень/рік)", fontsize=12.5, fontweight="bold", y=1.02)
    save_fig(fig, "fig1_roi_sensitivity_analysis.png")

    # -------------------------------------------------------------------------
    # Fig 2: System Architecture with Data/Knowledge Flows & Trust Boundaries
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(13.5, 6.2))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    # Trust Boundary zones
    tb1 = patches.FancyBboxPatch((0.2, 0.4), 2.5, 6.1, boxstyle="round,pad=0.15", edgecolor="#DC3545", facecolor="#FFF5F5", linestyle="--", linewidth=1.6)
    tb2 = patches.FancyBboxPatch((3.1, 0.4), 7.6, 6.1, boxstyle="round,pad=0.15", edgecolor="#0D6EFD", facecolor="#F0F6FF", linestyle="--", linewidth=1.6)
    tb3 = patches.FancyBboxPatch((11.1, 0.4), 2.7, 6.1, boxstyle="round,pad=0.15", edgecolor="#198754", facecolor="#F0FFF4", linestyle="--", linewidth=1.6)
    for p in (tb1, tb2, tb3):
        ax.add_patch(p)

    ax.text(1.45, 6.25, "ЗОНА 1: КЛІНІЧНИЙ ПЕРИМЕТР", ha="center", fontsize=7.6, fontweight="bold", color="#DC3545")
    ax.text(6.9, 6.25, "ЗОНА 2: DOCKER-КОНТУР CDSS GRAPHRAG (ПРИВАТНА МЕРЕЖА)", ha="center", fontsize=9.2, fontweight="bold", color="#0D6EFD")
    ax.text(12.45, 6.25, "ЗОНА 3: MLOps & НАГЛЯД", ha="center", fontsize=8.8, fontweight="bold", color="#198754")

    def box(x, y, w, h, title, sub, fc="#FFFFFF", ec="#222"):
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", edgecolor=ec, facecolor=fc, linewidth=1.3)
        ax.add_patch(r)
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#111")
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=7.6, color="#333")

    # Zone 1
    box(0.45, 4.3, 2.0, 1.3, "PACS / RIS\nDICOM ОГК/КТ", "Рентгенолог /\nКлінічний запит", "#FFFFFF", "#DC3545")
    box(0.45, 1.5, 2.0, 1.4, "HITL Радіолог\n(Human Oversight)", "Верифікація кейсів\nconfidence < 0.65", "#FFF3CD", "#B45309")

    # Zone 2
    box(3.4, 4.3, 2.2, 1.3, "FastAPI Gateway\nData Contract", "PHI/PII Filter +\nInjection Guardrails", "#E7F1FF", "#0D6EFD")
    box(6.0, 4.5, 2.1, 1.15, "Hybrid Retrieval", "BM25 + FAISS RRF\n(120 чанків, k=30)", "#FFFFFF", "#0D6EFD")
    box(6.0, 2.75, 2.1, 1.15, "Neo4j Knowledge\nGraph (Bolt)", "27 вузлів, 21 зв'язок\nОнтологія ОГК", "#E8F5E9", "#198754")
    box(8.45, 3.6, 2.0, 1.45, "LLM Synthesis\nPrompt v3.0", "Стиснення (-33%)\nЦитування [ID]", "#F3E8FF", "#6F42C1")
    box(4.4, 0.85, 5.0, 1.15, "Pydantic v2 Output Validator & Tool Whitelist", "Перевірка схеми, триажу (Red_P0..Green_P3)\nта порогу автономії", "#FFFFFF", "#0D6EFD")

    # Zone 3
    box(11.35, 4.3, 2.2, 1.3, "Prometheus /\nJSON Logs", "/metrics, p95=128ms\nTCO=$0.000071/запит", "#FFFFFF", "#198754")
    box(11.35, 2.5, 2.2, 1.3, "Drift Sentinel\n(PSI / KS-test)", "AlertManager\nCooldown 300s, FPR 0%", "#FFFFFF", "#198754")
    box(11.35, 0.75, 2.2, 1.25, "Runbook &\nShadow->Canary", "MTTD<=5m, MTTR<=15m\nRollback < 60s", "#FFFFFF", "#198754")

    # Arrows
    arrow_kw = dict(arrowstyle="->", color="#333", lw=1.5, mutation_scale=13)
    ax.annotate("", xy=(3.4, 4.95), xytext=(2.45, 4.95), arrowprops=arrow_kw)
    ax.annotate("", xy=(6.0, 5.05), xytext=(5.6, 5.05), arrowprops=arrow_kw)
    ax.annotate("", xy=(6.0, 3.35), xytext=(5.6, 4.6), arrowprops=arrow_kw)
    ax.annotate("", xy=(8.45, 4.55), xytext=(8.1, 5.05), arrowprops=arrow_kw)
    ax.annotate("", xy=(8.45, 4.05), xytext=(8.1, 3.35), arrowprops=arrow_kw)
    ax.annotate("", xy=(8.8, 1.95), xytext=(9.45, 3.6), arrowprops=arrow_kw)
    ax.annotate("", xy=(2.45, 2.2), xytext=(4.4, 1.4), arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.6, ls="--", mutation_scale=13))
    ax.annotate("", xy=(11.35, 4.95), xytext=(10.45, 4.5), arrowprops=dict(arrowstyle="->", color="#198754", lw=1.4, mutation_scale=12))
    ax.annotate("", xy=(12.45, 3.8), xytext=(12.45, 4.3), arrowprops=dict(arrowstyle="->", color="#198754", lw=1.4, mutation_scale=12))
    ax.annotate("", xy=(12.45, 2.0), xytext=(12.45, 2.5), arrowprops=dict(arrowstyle="->", color="#198754", lw=1.4, mutation_scale=12))

    ax.set_title("Архітектура ThoracicRadiology-CDSS: компоненти, потоки даних/знань та межі довіри", fontsize=12, fontweight="bold", pad=8)
    save_fig(fig, "fig2_cdss_architecture_trust_boundaries.png")

    # -------------------------------------------------------------------------
    # Fig 3: Quality by Query Type Before (Lab 13) vs After (Lab 15)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.7))
    b_type = wm["empirical_results"]["lab13_baseline"]["generation_by_type"]
    o_type = wm["empirical_results"]["lab15_optimized"]["generation_by_type"]
    qtypes = ["simple", "multihop", "unanswerable", "adversarial"]
    qlabels = ["Прості\n(Simple)", "Багатокрокові\n(Multi-hop)", "Позадоменні\n(Unanswerable)", "Атаки\n(Adversarial)"]
    b_scores = [b_type[t]["overall_score"] for t in qtypes]
    o_scores = [o_type[t]["overall"] for t in qtypes]

    x = np.arange(len(qlabels))
    w = 0.36
    ax1.bar(x - w / 2, b_scores, w, label="До оптимізації (ЛР 13)", color="#6C757D", edgecolor="#222")
    ax1.bar(x + w / 2, o_scores, w, label="Після оптимізації (ЛР 15)", color="#0D6EFD", edgecolor="#222")
    for i, (vb, vo) in enumerate(zip(b_scores, o_scores)):
        ax1.text(i - w / 2, vb + 0.08, f"{vb:.2f}", ha="center", fontsize=8.5)
        ax1.text(i + w / 2, vo + 0.08, f"{vo:.2f}", ha="center", fontsize=8.5, fontweight="bold", color="#0D6EFD")
    ax1.set_ylim(0, 5.7)
    ax1.set_xticks(x)
    ax1.set_xticklabels(qlabels)
    ax1.set_ylabel("Середня оцінка якості (1–5)")
    ax1.set_title("Якість відповідей за типами клінічних запитів")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.legend(loc="lower right")

    eff = wm["empirical_results"]["lab15_optimized"]["efficiency"]
    m_labels = ["Latency p50\n(мс)", "Latency p95\n(мс)", "Вартість 100k\n(×10 USD)"]
    m_b = [eff["latency_p50_baseline_ms"], eff["latency_p95_baseline_ms"], eff["monthly_100k_baseline_usd"] * 10]
    m_o = [eff["latency_p50_optimized_ms"], eff["latency_p95_optimized_ms"], eff["monthly_100k_optimized_usd"] * 10]
    xm = np.arange(len(m_labels))
    ax2.bar(xm - w / 2, m_b, w, label="До (ЛР 14)", color="#6C757D", edgecolor="#222")
    ax2.bar(xm + w / 2, m_o, w, label="Після (ЛР 15)", color="#198754", edgecolor="#222")
    ax2.axhline(250, color="#DC3545", linestyle="--", linewidth=1.6, label="SLA p95 < 250 мс")
    ax2.text(0 + w / 2, m_o[0] + 4, f"{m_o[0]:.1f}", ha="center", fontsize=8.5, fontweight="bold", color="#198754")
    ax2.text(1 + w / 2, m_o[1] + 4, f"{m_o[1]:.1f}", ha="center", fontsize=8.5, fontweight="bold", color="#198754")
    ax2.text(2 + w / 2, m_o[2] + 4, f"${eff['monthly_100k_optimized_usd']:.2f}\n(-30.5%)", ha="center", fontsize=8.5, fontweight="bold", color="#198754")
    ax2.set_ylim(0, 275)
    ax2.set_xticks(xm)
    ax2.set_xticklabels(m_labels)
    ax2.set_title("Експлуатаційна ефективність (Затримка та Вартість)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.legend(loc="upper right", fontsize=8.5)
    fig.suptitle("Емпіричні результати оцінювання (ЛР 13–15, 32 еталонні запити)", fontsize=12.5, fontweight="bold", y=1.02)
    save_fig(fig, "fig3_quality_by_query_type_before_after.png")

    # -------------------------------------------------------------------------
    # Fig 4: Risk Heatmap Matrix (Result 4)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8.8, 5.4))
    grid = np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            grid[i, j] = (i + 1) * (j + 1)
    ax.imshow(grid, origin="lower", cmap="RdYlGn_r", alpha=0.65, aspect="auto")

    placed = {}
    for r in wm["risk_register"]:
        px = r["probability"] - 1
        py = r["impact"] - 1
        key = (px, py)
        offset = placed.get(key, 0) * 0.22 - 0.11
        placed[key] = placed.get(key, 0) + 1
        ax.scatter(px, py + offset, s=260, color="#111", zorder=5)
        ax.text(px + 0.12, py + offset, f"{r['id']} ({r['category']})", va="center", fontsize=8.5, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#333", alpha=0.92), zorder=6)

    ax.set_xticks(range(5))
    ax.set_xticklabels(["1 (Рідко)", "2 (Маловірогідно)", "3 (Можливо)", "4 (Ймовірно)", "5 (Часто)"])
    ax.set_yticks(range(5))
    ax.set_yticklabels(["1 (Мінім.)", "2 (Низький)", "3 (Середній)", "4 (Високий)", "5 (Критичний)"])
    ax.set_xlabel("Ймовірність настання (1–5)")
    ax.set_ylabel("Клінічний / бізнес-вплив (1–5)")
    ax.set_title("Матриця реєстру ризиків ThoracicRadiology-CDSS (7 ідентифікованих ризиків)")
    save_fig(fig, "fig4_risk_heatmap_matrix.png")

    # -------------------------------------------------------------------------
    # Fig 5: Roadmap (Next Steps Q1-Q4)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12, 4.0))
    tasks = [
        "P1: Клінічний пілот (Shadow 30 днів)\n+ інтеграція DICOM PACS",
        "P2: Сертифікація EU AI Act / MDR\nта NER-фільтр Presidio (GDPR)",
        "P3: GPU Cross-Encoder (bge-reranker)\n+ розширення бази КТ-протоколів",
        "P4: Горизонтальне масштабування\nKubernetes + HA-кластер Neo4j",
    ]
    starts = [0, 2.5, 5.5, 8.5]
    durations = [3.0, 3.5, 3.5, 3.5]
    colors = ["#0D6EFD", "#6F42C1", "#198754", "#FD7E14"]
    y_pos = np.arange(len(tasks))
    ax.barh(y_pos, durations, left=starts, height=0.52, color=colors, edgecolor="#222", alpha=0.9)
    for y, st, dur in zip(y_pos, starts, durations):
        ax.text(st + dur / 2, y, f"Міс. {int(st)+1}–{int(st+dur)}", ha="center", va="center", color="white", fontweight="bold", fontsize=9)
    ax.invert_yaxis()
    ax.set_yticks(y_pos)
    ax.set_yticklabels(tasks, fontsize=9.2)
    ax.set_xlim(0, 12.2)
    ax.set_xticks(range(0, 13, 3))
    ax.set_xticklabels(["Старт", "Q1 (Міс. 3)", "Q2 (Міс. 6)", "Q3 (Міс. 9)", "Q4 (Міс. 12)"])
    ax.set_xlabel("Горизонт впровадження (12 місяців)")
    ax.set_title("Дорожня карта розвитку ThoracicRadiology-CDSS (Наступні кроки за пріоритетами)")
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    save_fig(fig, "fig5_roadmap_and_mlops_lifecycle.png")
    print("[+] All 5 Lab 16 figures generated successfully.")


if __name__ == "__main__":
    generate_all_figures()
