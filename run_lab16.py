#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Master Execution Script for Lab 16: Business Whitepaper
Runs analytics, figures, Whitepaper DOCX/PDF, notebook, pytest verification & ZIP packaging.
"""

import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.whitepaper_analytics import run_whitepaper_analytics
from generate_figures import generate_all_figures
from generate_whitepaper import build_whitepaper
from create_notebook import create_and_execute_notebook
from package_submission import package_submission


def run_complete_lab16() -> None:
    print("=" * 80)
    print("LAB 16: BUSINESS WHITEPAPER — FULL PIPELINE EXECUTION (SEED=42)")
    print("=" * 80)
    run_whitepaper_analytics()
    generate_all_figures()
    build_whitepaper()
    create_and_execute_notebook()
    package_submission()

    res = subprocess.run(
        [sys.executable, "-m", "pytest", str(BASE_DIR / "tests" / "test_whitepaper_data.py"), "-v"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    print(res.stdout)
    if res.returncode != 0:
        print(res.stderr)
        sys.exit(res.returncode)
    print("=" * 80)
    print("LAB 16 COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    run_complete_lab16()
