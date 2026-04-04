# -*- coding: utf-8 -*-
"""
Discrete Discontinuity Quantification
======================================
* MAX_TIME_S  : global cap — events after this time are ignored.
* event_count : number of events within [0, MAX_TIME_S] per (experiment, PC).
* event_rate  : event_count / MAX_TIME_S  (events per second).
* Every figure is saved as both PNG (300 dpi) and SVG (vector).
* All colours are defined in the COLORS dict at the top — edit freely.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from scipy.stats import entropy as shannon_entropy


# ============================================================
# ★  User-defined colours  ← EDIT HERE
# ============================================================
#
# PC_PALETTE   : one colour per principal component (extend if you have more PCs).
#                Used in all bar charts that break down by PC.
# SCATTER_DOT  : colour for individual experiment dots in scatter plots.
# ERRORBAR     : colour for the mean ± SE marker and caps.
# HEATMAP_CMAP : any matplotlib colormap name for heatmaps.
#                Good options: "viridis", "plasma", "RdYlBu_r", "coolwarm",
#                              "YlOrRd", "Blues", "magma"
# GRID_COLOR   : colour of the dashed grid lines.
#
COLORS = {
    "PC_PALETTE":   ["#fbf7c6", "#c0e4ed", "#fac5c4", "#747146", ],
    "SCATTER_DOT":  "#4C72B0",
    "ERRORBAR":     "#222222",
    "HEATMAP_CMAP": "viridis",
    "GRID_COLOR":   "#AAAAAA",
}


# ============================================================
# ★  Global parameters
# ============================================================

DISCONTINUITY_PATH = (
    r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results"
    r"\Good experiments\All rpm\merged_discontinuities_all_conditions.csv"
)

MAX_TIME_S = 1200.0   # ← set to your chosen analysis window (seconds)


# ============================================================
# ★  Save helper — writes PNG + SVG with a single call
# ============================================================

def save_fig(path_no_ext: str) -> None:
    """Save the current figure as both PNG (300 dpi) and SVG, then close it."""
    plt.savefig(path_no_ext + ".png", dpi=300, bbox_inches="tight")
    plt.savefig(path_no_ext + ".svg", bbox_inches="tight")
    plt.close()


# ============================================================
# 1️⃣  Load & prepare data
# ============================================================

df = pd.read_csv(DISCONTINUITY_PATH)

df["flow_rate"]  = df["file"].str.extract(r'(\d+)\s*rpm').astype(int)
df["experiment"] = df["file"].str.extract(r'(ZY_\d+)')

# Safety trim
df = df[df["time_s"] <= MAX_TIME_S].copy()
print(f"Loaded {len(df)} events  (all <= {MAX_TIME_S} s)")


# ============================================================
# 2️⃣  Compute statistics per (flow_rate, experiment, PC)
# ============================================================

summary_rows = []

for (flow_rate, experiment, PC), group in df.groupby(["flow_rate", "experiment", "PC"]):

    times = np.sort(group["time_s"].values)

    event_count = len(times)
    event_rate  = event_count / MAX_TIME_S

    if event_count < 2:
        continue

    intervals  = np.diff(times)
    mean_dist  = np.mean(intervals)
    std_dist   = np.std(intervals)
    CV         = std_dist / mean_dist if mean_dist != 0 else np.nan
    burstiness = (
        (std_dist - mean_dist) / (std_dist + mean_dist)
        if (std_dist + mean_dist) != 0 else np.nan
    )

    summary_rows.append({
        "flow_rate":                 flow_rate,
        "experiment":                experiment,
        "PC":                        PC,
        "event_count":               event_count,
        "event_rate":                event_rate,
        "mean_inter_event_distance": mean_dist,
        "std_inter_event_distance":  std_dist,
        "CV":                        CV,
        "burstiness_index":          burstiness,
    })

summary_df = pd.DataFrame(summary_rows)


# ============================================================
# 3️⃣  Average across experiments -> (flow_rate, PC)
# ============================================================

avg_df = (
    summary_df
    .groupby(["flow_rate", "PC"])
    .agg({
        "event_count":               "mean",
        "event_rate":                "mean",
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance":  "mean",
        "CV":                        "mean",
        "burstiness_index":          "mean",
    })
    .reset_index()
)


# ============================================================
# 4️⃣  Output directory
# ============================================================

base_dir   = os.path.dirname(DISCONTINUITY_PATH)
output_dir = os.path.join(base_dir, "discrete discontinuity quantification")
os.makedirs(output_dir, exist_ok=True)


# ============================================================
# 5️⃣  Plotting helpers
# ============================================================

def _pc_palette(n_pcs: int) -> list:
    """Return the first n colours from PC_PALETTE, cycling if needed."""
    base = COLORS["PC_PALETTE"]
    return [base[i % len(base)] for i in range(n_pcs)]


def plot_parameter(avg_df, parameter, output_dir, y_label=None):
    """Bar charts: combined (all PCs, hue) + one per PC. Saves PNG + SVG."""
    if y_label is None:
        y_label = parameter

    pcs     = sorted(avg_df["PC"].unique())
    palette = _pc_palette(len(pcs))

    # Combined plot (all PCs)
    plt.figure(figsize=(12, 6))
    sns.barplot(
        data    = avg_df,
        x       = "flow_rate",
        y       = parameter,
        hue     = "PC",
        palette = palette,
    )
    plt.title(f"{y_label} vs Flow Rate (All PCs)")
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel(y_label)
    plt.legend(title="Principal Component")
    plt.grid(axis="y", linestyle="--", alpha=0.7, color=COLORS["GRID_COLOR"])
    plt.tight_layout()
    save_fig(os.path.join(output_dir, f"{parameter}_ALL_PCs"))

    # Separate plot per PC
    for pc, color in zip(pcs, palette):
        pc_data = avg_df[avg_df["PC"] == pc]
        plt.figure(figsize=(12, 6))
        sns.barplot(
            data  = pc_data,
            x     = "flow_rate",
            y     = parameter,
            color = color,
        )
        plt.title(f"{y_label} vs Flow Rate for PC{pc}")
        plt.xlabel("Flow Rate (rpm)")
        plt.ylabel(y_label)
        plt.grid(axis="y", linestyle="--", alpha=0.7, color=COLORS["GRID_COLOR"])
        plt.tight_layout()
        save_fig(os.path.join(output_dir, f"{parameter}_PC{pc}"))


def scatter_with_errorbars(experiment_df, condition_stats,
                           y_col, mean_col, se_col,
                           ylabel, title, filename):
    """Scatter of individual experiments + mean +/- SE. Saves PNG + SVG."""
    plt.figure(figsize=(8, 6))
    plt.scatter(
        experiment_df["flow_rate"],
        experiment_df[y_col],
        color  = COLORS["SCATTER_DOT"],
        alpha  = 0.6,
        zorder = 2,
        label  = "Experiments",
    )
    plt.errorbar(
        condition_stats["flow_rate"],
        condition_stats[mean_col],
        yerr    = condition_stats[se_col],
        fmt     = 'o',
        color   = COLORS["ERRORBAR"],
        capsize = 5,
        zorder  = 3,
        label   = "Mean +/- SE",
    )
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(axis="y", linestyle="--", alpha=0.7, color=COLORS["GRID_COLOR"])
    plt.legend()
    plt.tight_layout()
    save_fig(filename)


# ============================================================
# 6️⃣  Section 1 — bar charts for all parameters
# ============================================================

parameters_to_plot = [
    "event_count",
    "event_rate",
    "mean_inter_event_distance",
    "std_inter_event_distance",
    "CV",
    "burstiness_index",
]

pretty_names = {
    "event_count":               "Event Count",
    "event_rate":                f"Event Rate (events / s, window = {MAX_TIME_S} s)",
    "mean_inter_event_distance": "Mean Inter-Event Distance (s)",
    "std_inter_event_distance":  "STD of Inter-Event Distance (s)",
    "CV":                        "Coefficient of Variation",
    "burstiness_index":          "Burstiness Index",
}

for param in parameters_to_plot:
    plot_parameter(avg_df, param, output_dir, pretty_names[param])

print("Section 1 figures saved.")


# ============================================================
# -- SECTION 2: experiment-level averages with error bars --
# ============================================================

#%%

# Average across PCs -> experiment level
experiment_df = (
    summary_df
    .groupby(["flow_rate", "experiment"], as_index=False)
    .agg({
        "event_count":               "mean",
        "event_rate":                "mean",
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance":  "mean",
        "CV":                        "mean",
        "burstiness_index":          "mean",
    })
)

# Condition mean & SE across experiments
condition_stats = (
    experiment_df
    .groupby("flow_rate")
    .agg(
        burstiness_mean  = ("burstiness_index", "mean"),
        burstiness_std   = ("burstiness_index", "std"),
        CV_mean          = ("CV",               "mean"),
        CV_std           = ("CV",               "std"),
        event_count_mean = ("event_count",      "mean"),
        event_count_std  = ("event_count",      "std"),
        event_rate_mean  = ("event_rate",       "mean"),
        event_rate_std   = ("event_rate",       "std"),
        N                = ("burstiness_index", "count"),
    )
    .reset_index()
)

for col in ["burstiness", "CV", "event_count", "event_rate"]:
    condition_stats[f"{col}_se"] = (
        condition_stats[f"{col}_std"] / np.sqrt(condition_stats["N"])
    )

# Scatter + mean +/- SE plots
scatter_with_errorbars(
    experiment_df, condition_stats,
    "burstiness_index", "burstiness_mean", "burstiness_se",
    "Burstiness Index", "Burstiness vs Flow Rate",
    os.path.join(output_dir, "scatter_burstiness"),
)

scatter_with_errorbars(
    experiment_df, condition_stats,
    "CV", "CV_mean", "CV_se",
    "Coefficient of Variation (CV)", "CV vs Flow Rate",
    os.path.join(output_dir, "scatter_CV"),
)

scatter_with_errorbars(
    experiment_df, condition_stats,
    "event_count", "event_count_mean", "event_count_se",
    "Event Count", f"Event Count vs Flow Rate  (window = {MAX_TIME_S} s)",
    os.path.join(output_dir, "scatter_event_count"),
)

scatter_with_errorbars(
    experiment_df, condition_stats,
    "event_rate", "event_rate_mean", "event_rate_se",
    "Event Rate (events / s)", f"Event Rate vs Flow Rate  (window = {MAX_TIME_S} s)",
    os.path.join(output_dir, "scatter_event_rate"),
)

print("Section 2 figures saved.")


# ============================================================
# -- SECTION 3: full hierarchical summary + heatmaps --
# ============================================================

#%%

summary_rows2 = []

for (flow_rate, experiment, PC), group in df.groupby(["flow_rate", "experiment", "PC"]):

    times = np.sort(group["time_s"].values)

    event_count = len(times)
    event_rate  = event_count / MAX_TIME_S

    if event_count < 2:
        continue

    intervals  = np.diff(times)
    mean_dist  = np.mean(intervals)
    std_dist   = np.std(intervals)
    CV         = std_dist / mean_dist if mean_dist != 0 else np.nan
    burstiness = (
        (std_dist - mean_dist) / (std_dist + mean_dist)
        if (std_dist + mean_dist) != 0 else np.nan
    )

    summary_rows2.append({
        "flow_rate":                 flow_rate,
        "experiment":                experiment,
        "PC":                        PC,
        "event_count":               event_count,
        "event_rate":                event_rate,
        "mean_inter_event_distance": mean_dist,
        "std_inter_event_distance":  std_dist,
        "CV":                        CV,
        "burstiness_index":          burstiness,
    })

df_summary = pd.DataFrame(summary_rows2)

# Average over PCs -> experiment level
df_experiment_avg = (
    df_summary
    .groupby(["flow_rate", "experiment"])
    .mean(numeric_only=True)
    .reset_index()
)
df_experiment_avg["PC"] = "All"

# Average over experiments -> condition level
df_condition_avg = (
    df_experiment_avg
    .groupby("flow_rate")
    .mean(numeric_only=True)
    .reset_index()
)
df_condition_avg["experiment"] = "All"
df_condition_avg["PC"]         = "All"

# Combine all summaries
df_full = pd.concat(
    [df_summary, df_experiment_avg, df_condition_avg],
    ignore_index=True,
)
df_full = df_full.sort_values(by=["flow_rate", "experiment", "PC"])

# Save CSV
summary_path = os.path.join(
    r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm",
    "discontinuity_summary_stats.csv",
)
df_full.to_csv(summary_path, index=False)
print(f"\nSummary statistics saved to:\n{summary_path}")

# -- Heatmaps -------------------------------------------------------

plot_dir = os.path.join(
    r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm",
    "plots",
)
os.makedirs(plot_dir, exist_ok=True)

df_per_PC = df_full[df_full["PC"] != "All"].copy()
df_per_PC["PC"] = pd.to_numeric(df_per_PC["PC"], errors="coerce")

for metric, title in [
    ("CV",          "CV per PC and Flow Rate"),
    ("event_count", "Event Count per PC and Flow Rate"),
    ("event_rate",  f"Event Rate (events/s) per PC and Flow Rate  [window={MAX_TIME_S} s]"),
]:
    pivot = df_per_PC.pivot_table(
        index   = "PC",
        columns = "flow_rate",
        values  = metric,
        aggfunc = "mean",
    )
    plt.figure(figsize=(10, 6))
    sns.heatmap(
        pivot,
        annot = True,
        cmap  = COLORS["HEATMAP_CMAP"],
        fmt   = ".2f",
    )
    plt.title(title)
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel("PC")
    plt.tight_layout()
    save_fig(os.path.join(plot_dir, f"heatmap_{metric}"))

print("Section 3 figures saved.")
print("\nAnalysis complete.")
