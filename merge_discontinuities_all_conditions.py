# -*- coding: utf-8 -*-
"""
Created on Tue Feb 17 11:48:34 2026

@author: zoe-talya.ya

This code merges all files with the same name that appear in different
subfolders under the same "big" directory.

NEW BEHAVIOUR
-------------
MIN_DURATION_S : float
    Experiments whose max_time_s is below this threshold are EXCLUDED entirely.
MAX_TIME_S : float
    Events with time_s > MAX_TIME_S are removed from experiments that are
    longer than this threshold (so every retained experiment contributes
    the same analysis window).

Set both values to the desired common analysis window length (e.g. 3600 s).
"""

import os
import pandas as pd

# ── Configuration ──────────────────────────────────────────────────────────────

main_dir        = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm"
target_filename = "merged_discontinuities.csv"
output_file     = os.path.join(main_dir, "merged_discontinuities_all_conditions.csv")

# ★ Set both to the same value: the common analysis window (in seconds).
MIN_DURATION_S = 900.0   # experiments shorter than this are EXCLUDED
MAX_TIME_S     = 1100.0   # events after this time are EXCLUDED

# ── Merge ──────────────────────────────────────────────────────────────────────

all_dfs = []

for folder in os.listdir(main_dir):

    folder_path = os.path.join(main_dir, folder)

    if not os.path.isdir(folder_path):
        continue

    file_path = os.path.join(folder_path, target_filename)

    if not os.path.exists(file_path):
        continue

    print(f"Reading: {file_path}")
    df = pd.read_csv(file_path)

    # ── Require 'max_time_s' column (written by MeregediscontinuitiesfilesPCA.py) ──
    if 'max_time_s' not in df.columns:
        print(f"  !! 'max_time_s' column missing — skipping {folder}. "
              f"Re-run MeregediscontinuitiesfilesPCA.py first.")
        continue

    # ── 1. Exclude experiments that are too short ──────────────────────────────
    experiment_duration = df['max_time_s'].iloc[0]   # same for every row in file
    if experiment_duration < MIN_DURATION_S:
        print(f"  ⚠  SKIPPED (duration {experiment_duration:.1f} s "
              f"< MIN_DURATION_S {MIN_DURATION_S:.1f} s): {folder}")
        continue

    # ── 2. Trim events beyond the common analysis window ──────────────────────
    n_before = len(df)
    df = df[df['time_s'] <= MAX_TIME_S].copy()
    n_after  = len(df)
    if n_before != n_after:
        print(f"  ✂  Trimmed {n_before - n_after} events after {MAX_TIME_S} s in {folder}")

    all_dfs.append(df)
    print(f"  ✅ Kept {n_after} events  (experiment duration: {experiment_duration:.1f} s)")

# ── Save ───────────────────────────────────────────────────────────────────────

if all_dfs:
    merged_df = pd.concat(all_dfs, ignore_index=True)
    merged_df.to_csv(output_file, index=False)
    print(f"\nDone. Merged file saved at: {output_file}")
    print(f"Total experiments kept : {len(all_dfs)}")
    print(f"Total rows             : {len(merged_df)}")
else:
    print("❌ No valid experiments found.")