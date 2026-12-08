#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean Submission Packager for Lab 16 (zero secrets).
"""

import os
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ZIP_NAME = os.environ.get("SUBMISSION_ZIP_NAME", "Lab16_Submission.zip")
ZIP_PATH = BASE_DIR / ZIP_NAME

EXCLUDED_DIRS = {"__pycache__", ".pytest_cache", ".venv", ".git", ".idea", "plots", "assets"}
EXCLUDED_FILES = {ZIP_NAME, ".env", "Звіт_Лабораторна_16.docx", "Звіт_Лабораторна_16.pdf"}
EXCLUDED_EXTS = {".pyc", ".pyo", ".pyd"}


def package_submission() -> None:
    count = 0
    total_bytes = 0
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]
            for fname in files:
                if fname in EXCLUDED_FILES or os.path.splitext(fname)[1].lower() in EXCLUDED_EXTS:
                    continue
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, BASE_DIR)
                zf.write(full_path, os.path.join("Lab16", rel_path))
                count += 1
                total_bytes += os.path.getsize(full_path)
    print(f"[+] Packaged {ZIP_NAME}: {count} files ({total_bytes / (1024 * 1024):.2f} MB uncompressed, zero secrets).")


if __name__ == "__main__":
    package_submission()
