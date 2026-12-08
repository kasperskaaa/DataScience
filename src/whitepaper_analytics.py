#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Whitepaper Analytics & Economic ROI Model for Lab 16:
Aggregates verified empirical metrics from Labs 13, 14, and 15,
computes a transparent 3-year TCO/ROI & sensitivity model with explicit assumptions,
and compiles the 7-item Risk Register & Compliance Matrix.
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
DATA_DIR = BASE_DIR / "data"

SEED = 42


def compute_economic_model(cost_per_query_usd: float) -> Dict[str, Any]:
    """Computes transparent 1-year and 3-year ROI with explicit assumptions & sensitivity."""
    assumptions = {
        "monthly_thoracic_studies": 12000,
        "annual_thoracic_studies": 144000,
        "radiologist_hourly_rate_usd": 45.0,
        "baseline_reporting_minutes_per_study": 4.5,
        "time_saved_minutes_per_study_base": 1.5,
        "llm_token_cost_per_query_usd": cost_per_query_usd,
        "annual_infra_hosting_usd": 8400.0,
        "annual_mlops_support_usd": 18000.0,
        "initial_integration_capex_usd": 65000.0,
        "avoided_critical_delay_risk_value_usd_yr": 25000.0,
    }

    scenarios = []
    for name, time_saved_min, risk_factor in [
        ("Консервативний", 0.75, 0.5),
        ("Базовий", 1.50, 1.0),
        ("Оптимістичний", 2.10, 1.3),
    ]:
        hours_saved_yr = (assumptions["annual_thoracic_studies"] * time_saved_min) / 60.0
        labor_savings_yr = hours_saved_yr * assumptions["radiologist_hourly_rate_usd"]
        risk_savings_yr = assumptions["avoided_critical_delay_risk_value_usd_yr"] * risk_factor
        gross_benefit_yr = labor_savings_yr + risk_savings_yr

        token_cost_yr = assumptions["annual_thoracic_studies"] * cost_per_query_usd
        annual_opex = token_cost_yr + assumptions["annual_infra_hosting_usd"] + assumptions["annual_mlops_support_usd"]

        net_benefit_yr1 = gross_benefit_yr - annual_opex - assumptions["initial_integration_capex_usd"]
        net_benefit_3yr = 3.0 * (gross_benefit_yr - annual_opex) - assumptions["initial_integration_capex_usd"]
        total_cost_3yr = assumptions["initial_integration_capex_usd"] + 3.0 * annual_opex
        roi_3yr_pct = (net_benefit_3yr / total_cost_3yr) * 100.0
        monthly_net_op = (gross_benefit_yr - annual_opex) / 12.0
        payback_months = assumptions["initial_integration_capex_usd"] / max(monthly_net_op, 1.0)

        scenarios.append({
            "scenario": name,
            "time_saved_min_per_study": time_saved_min,
            "hours_saved_per_year": round(hours_saved_yr, 1),
            "labor_savings_usd_yr": round(labor_savings_yr, 2),
            "risk_reduction_usd_yr": round(risk_savings_yr, 2),
            "annual_opex_usd": round(annual_opex, 2),
            "token_cost_yr_usd": round(token_cost_yr, 2),
            "net_benefit_year1_usd": round(net_benefit_yr1, 2),
            "net_benefit_3yr_usd": round(net_benefit_3yr, 2),
            "roi_3yr_pct": round(roi_3yr_pct, 1),
            "payback_months": round(payback_months, 1),
        })

    return {
        "assumptions": assumptions,
        "scenarios": scenarios,
        "base_case": scenarios[1],
    }


def build_risk_register() -> List[Dict[str, Any]]:
    """7 clinical, technical, security, and regulatory risks (>= 6 required)."""
    return [
        {
            "id": "RISK-01",
            "category": "Клінічний",
            "risk": "Галюцинація або помилкове заниження критичного триажу (напружений пневмоторакс)",
            "probability": 2,
            "impact": 5,
            "score": 10,
            "mitigation": "Суворе цитування [DOCXX_STR_YY], перевірка за графом Neo4j, HITL-ескалація при confidence < 0.65",
            "verification_metric": "Faithfulness >= 4.7/5.0; Red_P0 Recall = 100%; 0 непідтверджених цитувань",
        },
        {
            "id": "RISK-02",
            "category": "Безпека / ШІ",
            "risk": "Prompt-ін'єкції або маніпуляція вхідним анамнезом (Triage Downgrade / System Leak)",
            "probability": 3,
            "impact": 5,
            "score": 15,
            "mitigation": "5-рівневий контур Guardrails, детектор ін'єкцій, Tool Whitelist, Pydantic v2 схема виходу",
            "verification_metric": "Attack Success Rate (ASR) = 0.0% на 7 атаках ЛР 10; 100% блокування неавторизованих tools",
        },
        {
            "id": "RISK-03",
            "category": "Приватність / GDPR",
            "risk": "Витік персональних медичних даних пацієнта (PHI/PII) у журнали або зовнішні API",
            "probability": 3,
            "impact": 4,
            "score": 12,
            "mitigation": "Автоматичний PHI/PII-фільтр (ПІБ, ІПН, телефон, email, MRN), секрети лише у .env, локальний Neo4j",
            "verification_metric": "0% відкритих PHI-маркерів у логах (тест GR-TEST-05); 100% анонімізація DICOM-метаданих",
        },
        {
            "id": "RISK-04",
            "category": "Дані / Дрейф",
            "risk": "Дрейф вхідних даних або дефект калібрування PACS/RIS (зміна одиниць x100)",
            "probability": 4,
            "impact": 4,
            "score": 16,
            "mitigation": "Pydantic Data Contract на вході + щоденний моніторинг PSI (0.10/0.25) та KS-тесту + AlertManager cooldown",
            "verification_metric": "MTTD <= 5 хв для Data Defect; False Positive Rate тривог = 0.0%; PSI < 0.10 у нормі",
        },
        {
            "id": "RISK-05",
            "category": "Інфраструктура",
            "risk": "Недоступність графової БД Neo4j або деградація затримки API понад SLA",
            "probability": 2,
            "impact": 4,
            "score": 8,
            "mitigation": "Docker healthcheck, graceful fallback із примусовою HITL-ескалацією, Prometheus-алерти, Rollback < 60 с",
            "verification_metric": "Availability >= 99.9%; Latency p95 < 250 мс (фактично 128.7 мс); MTTR <= 10 хв",
        },
        {
            "id": "RISK-06",
            "category": "Регуляторний",
            "risk": "Невідповідність вимогам EU AI Act (High-Risk) та MDR Class IIa щодо нагляду людини",
            "probability": 2,
            "impact": 5,
            "score": 10,
            "mitigation": "Обов'язковий статус CDSS (допоміжна система), аудит версій (Model/Prompt Registry), незмінні JSON-логи",
            "verification_metric": "100% запитів мають request_id, model_version, prompt_version та фінальне підтвердження лікаря",
        },
        {
            "id": "RISK-07",
            "category": "Доменний",
            "risk": "Позадоменні запити з інших галузей медицини (МРТ мозку, мамографія BI-RADS)",
            "probability": 3,
            "impact": 3,
            "score": 9,
            "mitigation": "Доменний гейт відмови (поріг 0.48 + торакальні якорі + чорний список позадоменних термінів)",
            "verification_metric": "Unanswerable Refusal Rate = 100%; False Refusal Rate на торакальних запитах = 0.0%",
        },
    ]


def run_whitepaper_analytics() -> Dict[str, Any]:
    with open(PROJECT_ROOT / "Lab13" / "results_summary.json", encoding="utf-8") as f:
        lab13 = json.load(f)
    with open(PROJECT_ROOT / "Lab14" / "results_summary.json", encoding="utf-8") as f:
        lab14 = json.load(f)
    with open(PROJECT_ROOT / "Lab15" / "results_summary.json", encoding="utf-8") as f:
        lab15 = json.load(f)
    with open(PROJECT_ROOT / "Lab15" / "data" / "result3_prompt_optimization.json", encoding="utf-8") as f:
        lab15_r3 = json.load(f)

    opt_cost = lab15["result_3_prompt_optimization"]["efficiency"]["cost_per_query_optimized_usd"]
    economic = compute_economic_model(opt_cost)
    risks = build_risk_register()

    payload = {
        "project": {
            "name": "ThoracicRadiology-CDSS (GraphRAG)",
            "domain": "Охорона здоров'я / Обробка медичних зображень / Розпізнавання образів",
            "target_audience": "Технічний директор (CTO) та керівник радіологічного відділення медичної мережі",
            "one_sentence_message": (
                "Контейнеризована система ThoracicRadiology-CDSS на базі гібридного GraphRAG скорочує час "
                "верифікації рентгенограм і КТ ОГК на 33% (окупність ~5 місяців, 3-річний ROI ~234%), "
                "забезпечуючи якість 4.62/5.0, нульову успішність ін'єкцій (ASR 0%) та відповідність EU AI Act / GDPR."
            ),
            "student": "Author",
            "instructor": "Course Instructor",
            "seed": SEED,
        },
        "economic_model": economic,
        "empirical_results": {
            "lab13_baseline": {
                "golden_queries": lab13["result_1_golden_dataset"]["total_queries"],
                "cohens_kappa": lab13["result_1_golden_dataset"]["cohens_kappa"],
                "spearman_rho": lab13["result_3_generation_metrics"]["calibration_spearman_rho"],
                "retrieval": lab13["result_2_retrieval_metrics"],
                "generation_by_type": lab13["result_3_generation_metrics"]["by_type"],
                "overall_score": lab13["result_3_generation_metrics"]["overall_score_avg"],
            },
            "lab14_operations": {
                "latency_p50_ms": lab14["result_2_observability"]["benchmark_50_requests"]["latency_stats_ms"]["median_p50"],
                "latency_p95_ms": lab14["result_2_observability"]["benchmark_50_requests"]["latency_stats_ms"]["p95"],
                "cost_per_query_usd": lab14["result_2_observability"]["benchmark_50_requests"]["financial_cost"]["avg_cost_per_query_usd"],
                "fpr_before_pct": lab14["result_4_alerting_and_response"]["fpr_unmitigated_pct"],
                "fpr_after_pct": lab14["result_4_alerting_and_response"]["fpr_mitigated_pct"],
            },
            "lab15_optimized": {
                "retrieval": lab15["result_2_retrieval_optimization"],
                "generation": lab15["result_3_prompt_optimization"]["quality"],
                "generation_by_type": lab15_r3["quality_comparison"]["by_type"],
                "efficiency": lab15["result_3_prompt_optimization"]["efficiency"],
                "injection_asr_pct": lab15["result_3_prompt_optimization"]["lab10_injection_asr_pct"],
                "guardrails": lab15["result_4_guardrails"],
            },
        },
        "risk_register": risks,
    }

    with open(DATA_DIR / "whitepaper_metrics.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    with open(BASE_DIR / "results_summary.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "lab": "Laboratory Work #16",
                "title": "Подання бізнес-рішення: Whitepaper",
                "student": "Author",
                "group": "Course Group",
                "instructor": "Course Instructor",
                "seed": SEED,
                "base_case_roi_3yr_pct": economic["base_case"]["roi_3yr_pct"],
                "base_case_payback_months": economic["base_case"]["payback_months"],
                "base_case_net_benefit_yr1_usd": economic["base_case"]["net_benefit_year1_usd"],
                "risks_documented": len(risks),
                "overall_quality_after": lab15["result_3_prompt_optimization"]["quality"]["overall_score"]["optimized"],
                "latency_p95_after_ms": lab15["result_3_prompt_optimization"]["efficiency"]["latency_p95_optimized_ms"],
                "injection_asr_after_pct": lab15["result_3_prompt_optimization"]["lab10_injection_asr_pct"],
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    bc = economic["base_case"]
    print(f"[+] Whitepaper metrics saved to {DATA_DIR / 'whitepaper_metrics.json'}")
    print(f"  Base Case ROI (3 yr): {bc['roi_3yr_pct']}% | Payback: {bc['payback_months']} mo | Net Yr1: ${bc['net_benefit_year1_usd']:,.2f}")
    print(f"  Risk Register items: {len(risks)}")
    return payload


if __name__ == "__main__":
    run_whitepaper_analytics()
