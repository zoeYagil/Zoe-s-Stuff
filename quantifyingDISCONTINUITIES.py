# -*- coding: utf-8 -*-
"""
Created on Tue Feb 17 11:23:33 2026

@author: zoe-talya.ya
"""

# -*- coding: utf-8 -*-
"""
Discrete Discontinuity Quantification
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os


# ============================================================
# 1️⃣ Load discontinuity timestamps
# ============================================================

discontinuity_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\merged_discontinuities_all_conditions.csv"

df = pd.read_csv(discontinuity_path)


# ============================================================
# 2️⃣ Extract metadata
# ============================================================

df["flow_rate"] = df["file"].str.extract(r'(\d+)\s*rpm').astype(int)
df["experiment"] = df["file"].str.extract(r'(ZY_\d+)')


# ============================================================
# 3️⃣ Compute statistics per (flow_rate, experiment, PC)
# ============================================================

summary_rows = []

for (flow_rate, experiment, PC), group in df.groupby(["flow_rate", "experiment", "PC"]):
    
    times = np.sort(group["time_s"].values)
    
    if len(times) < 2:
        continue

    intervals = np.diff(times)
    
    mean_dist = np.mean(intervals)
    std_dist = np.std(intervals)
    
    burstiness = (
        (std_dist - mean_dist) / (std_dist + mean_dist)
        if (std_dist + mean_dist) != 0 else np.nan
    )
    
    CV = std_dist / mean_dist if mean_dist != 0 else np.nan

    summary_rows.append({
        "flow_rate": flow_rate,
        "experiment": experiment,
        "PC": PC,
        "mean_inter_event_distance": mean_dist,
        "std_inter_event_distance": std_dist,
        "CV": CV,
        "burstiness_index": burstiness
    })

summary_df = pd.DataFrame(summary_rows)


# ============================================================
# 4️⃣ Average across experiments (for each flow_rate & PC)
# ============================================================

avg_df = (
    summary_df
    .groupby(["flow_rate", "PC"])
    .agg({
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance": "mean",
        "CV": "mean",
        "burstiness_index": "mean"
    })
    .reset_index()
)


# ============================================================
# 5️⃣ Create output directory
# ============================================================

base_dir = os.path.dirname(discontinuity_path)

output_dir = os.path.join(base_dir, "discrete discontinuity quantification")
os.makedirs(output_dir, exist_ok=True)


# ============================================================
# 6️⃣ Plotting function
# ============================================================

def plot_parameter(avg_df, parameter, output_dir, y_label=None):
    
    if y_label is None:
        y_label = parameter

    # ---------- Combined plot (all PCs) ----------
    plt.figure(figsize=(12, 6))
    
    sns.barplot(
        data=avg_df,
        x="flow_rate",
        y=parameter,
        hue="PC"
    )

    plt.title(f"{y_label} vs Flow Rate (All PCs)")
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel(y_label)
    plt.legend(title="Principal Component")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()

    combined_path = os.path.join(output_dir, f"{parameter}_ALL_PCs.png")
    plt.savefig(combined_path, dpi=300)
    plt.close()


    # ---------- Separate plot per PC ----------
    for pc in sorted(avg_df["PC"].unique()):
        
        pc_data = avg_df[avg_df["PC"] == pc]
        
        plt.figure(figsize=(12, 6))
        
        sns.barplot(
            data=pc_data,
            x="flow_rate",
            y=parameter
        )
        
        plt.title(f"{y_label} vs Flow Rate for PC{pc}")
        plt.xlabel("Flow Rate (rpm)")
        plt.ylabel(y_label)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.tight_layout()

        file_path = os.path.join(output_dir, f"{parameter}_PC{pc}.png")
        plt.savefig(file_path, dpi=300)
        plt.close()


# ============================================================
# 7️⃣ Loop over parameters
# ============================================================

parameters_to_plot = [
    "mean_inter_event_distance",
    "std_inter_event_distance",
    "CV",
    "burstiness_index"
]

pretty_names = {
    "mean_inter_event_distance": "Mean Inter-Event Distance",
    "std_inter_event_distance": "STD of Inter-Event Distance",
    "CV": "Coefficient of Variation",
    "burstiness_index": "Burstiness Index"
}

for param in parameters_to_plot:
    plot_parameter(avg_df, param, output_dir, pretty_names[param])


print("All figures saved successfully.")

#%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

from scipy.stats import entropy as shannon_entropy

# --- Load discontinuity timestamps ---
discontinuity_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\merged_discontinuities_all_conditions.csv"
df = pd.read_csv(discontinuity_path)


# --- Extract condition from filename (e.g. "0 rpm", "10 rpm") ---
df["flow_rate"] = df["file"].str.extract(r'(\d+)\s*rpm').astype(int)
df["experiment"] = df["file"].str.extract(r'(ZY_\d+)')

# --- Compute statistics ---
summary_rows = []

for (flow_rate,experiment, PC), group in df.groupby(["flow_rate","experiment", "PC"]): #Calculation for each combination of specific PC & flow rate
    times = np.sort(group["time_s"].values)
    if len(times) < 2:
        continue

    intervals = np.diff(times) #Time intervals between dis events. 
    mean_dist = np.mean(intervals)
    std_dist = np.std(intervals)
    burstiness = (std_dist - mean_dist) / (std_dist + mean_dist) if (std_dist + mean_dist) != 0 else np.nan
    CV = std_dist/mean_dist
    
    # Event entropy calculation (Shannon entropy over histogram of intervals)
    #NUM_BINS =   # You can change this to 30, 100, etc.
    #hist, _ = np.histogram(intervals, bins=NUM_BINS, density=True)

    #hist = hist[hist > 0]  # avoid log(0)
    #event_entropy = shannon_entropy(hist, base=2)  # in bits

    summary_rows.append({
        "flow_rate": flow_rate,
        "experiment": experiment,
        "PC": PC,
        "CV": CV,
        "mean_inter_event_distance": mean_dist,
        "std_inter_event_distance": std_dist,
        "burstiness_index": burstiness,
     #   "event_entropy": event_entropy
    })

summary_df = pd.DataFrame(summary_rows) # conveerts the summary_rows into a DataFrame

# --- Average statistics across experiments for each flow_rate and PC ---
avg_df = (
    summary_df
    .groupby(["flow_rate", "PC"])
    .agg({
        "CV": "mean",
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance": "mean",
        "burstiness_index": "mean"
    })
    .reset_index()
)

def plot_parameter(avg_df, parameter, y_label=None):
    """
    Plots:
    1) Combined barplot (all PCs together)
    2) Separate barplot for each PC
    
    Parameters
    ----------
    avg_df : DataFrame
        Averaged dataframe (flow_rate, PC, metrics)
    parameter : str
        Column name to plot
    y_label : str (optional)
        Custom label for y-axis
    """
    
    if y_label is None:
        y_label = parameter

    # ---- Combined plot (all PCs together) ----
    plt.figure(figsize=(12, 6))
    
    sns.barplot(
        data=avg_df,
        x="flow_rate",
        y=parameter,
        hue="PC"
    )

    plt.title(f"{parameter} vs Flow Rate (All PCs)")
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel(y_label)
    plt.legend(title="Principal Component")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()

    # ---- Separate plot per PC ----
    for pc in sorted(avg_df["PC"].unique()):
        
        pc_data = avg_df[avg_df["PC"] == pc]
        
        plt.figure(figsize=(12, 6))
        
        sns.barplot(
            data=pc_data,
            x="flow_rate",
            y=parameter
        )
        
        plt.title(f"{parameter} vs Flow Rate for PC{pc}")
        plt.xlabel("Flow Rate (rpm)")
        plt.ylabel(y_label)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.tight_layout()
        plt.show()


parameters_to_plot = [
    "mean_inter_event_distance",
    "std_inter_event_distance",
    "CV",
    "burstiness_index"
]

for param in parameters_to_plot:
    plot_parameter(avg_df, param)


#%%
plt.figure(figsize=(10, 6))

for pc in sorted(avg_df["PC"].unique()):
    
    pc_data = avg_df[avg_df["PC"] == pc]
    
    plt.plot(
        pc_data["flow_rate"],
        pc_data["burstiness_index"],
        marker="o",
        linestyle="None",
        label=f"PC{pc}"
    )

plt.title("Burstiness Index vs Flow Rate (Averaged Across Experiments)")
plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Burstiness Index")
plt.legend(title="Principal Component")
plt.grid(True)
plt.tight_layout()
plt.show()


plt.figure(figsize=(12, 6))

# Create a bar plot with burstiness_index as y, flow_rate as x, hue=PC
sns.barplot(
    data=avg_df,
    x="flow_rate",
    y="burstiness_index",
    hue="PC",
    ci="sd"  # optional: shows standard deviation as error bars
)

plt.title("Burstiness Index vs Flow Rate for Each PC")
plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Burstiness Index")
plt.legend(title="Principal Component")
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.tight_layout()
plt.show()

for pc in sorted(avg_df["PC"].unique()):
    
    pc_data = avg_df[avg_df["PC"] == pc]  # Filter data for this PC
    
    plt.figure(figsize=(12, 6))
    
    sns.barplot(
        data=pc_data,
        x="flow_rate",
        y="burstiness_index",
        ci="sd"  # optional: shows standard deviation as error bars
    )
    
    plt.title(f"Burstiness Index vs Flow Rate for PC{pc}")
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel("Burstiness Index")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()


plt.figure(figsize=(10, 6))

for pc in sorted(avg_df["PC"].unique()):
    
    pc_data = avg_df[avg_df["PC"] == pc]
    

plt.figure(figsize=(12, 6))

# Create a bar plot with burstiness_index as y, flow_rate as x, hue=PC
sns.barplot(
    data=avg_df,
    x="flow_rate",
    y="mean_inter_event_distance",
    hue="PC",
    ci="sd"  # optional: shows standard deviation as error bars
)

plt.title("mean inter event distance vs Flow Rate for Each PC")
plt.xlabel("Flow Rate (rpm)")
plt.ylabel("mean_inter_event_distance")
plt.legend(title="Principal Component")
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.tight_layout()
plt.show()

for pc in sorted(avg_df["PC"].unique()):
    
    pc_data = avg_df[avg_df["PC"] == pc]  # Filter data for this PC
    
    plt.figure(figsize=(12, 6))
    
    sns.barplot(
        data=pc_data,
        x="flow_rate",
        y="mean_inter_event_distance",
        ci="sd"  # optional: shows standard deviation as error bars
    )
    
    plt.title(f"Burstiness Index vs Flow Rate for PC{pc}")
    plt.xlabel("Flow Rate (rpm)")
    plt.ylabel("mean_inter_event_distance")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()



#%%
#calculates the avg of all PCs for the same experiment
experiment_avg = (
    summary_df
    .groupby(["flow_rate", "experiment"], as_index=False)
    .agg({
        "CV": "mean",
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance": "mean",
        "burstiness_index": "mean"
    })
)

experiment_df = pd.DataFrame(experiment_avg) # conveerts the summary_ros into a DataFrame

condition_stats = (
    experiment_df
    .groupby("flow_rate")
    .agg(
        burstiness_mean=("burstiness_index", "mean"),
        burstiness_std=("burstiness_index", "std"),
        CV_mean=("CV", "mean"),
        CV_std=("CV", "std"),
        N=("burstiness_index", "count")
    )
    .reset_index()
)

"""
# Standard error = std / sqrt(N)
condition_stats["burstiness_se"] = (
    condition_stats["burstiness_std"] / np.sqrt(condition_stats["N"])
)

condition_stats["CV_se"] = (
    condition_stats["CV_std"] / np.sqrt(condition_stats["N"])
)

"""

#calculates the avg of all experiments for the same condition
Summary_condition_avg = (
    experiment_df
    .groupby(["flow_rate"], as_index=False)
    .agg({
        "CV": "mean",
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance": "mean",
        "burstiness_index": "mean"
    })
)


condition_df = pd.DataFrame(Summary_condition_avg) # conveerts the summary_ros into a DataFrame

plt.figure(figsize=(8,6))

plt.errorbar(
    condition_stats["flow_rate"],
    condition_stats["burstiness_mean"],
    yerr=condition_stats["burstiness_se"],
    fmt='o',
    capsize=5
)

plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Burstiness Index")
plt.title("Burstiness vs Flow Rate")

plt.show()



plt.figure(figsize=(10, 6))
plt.plot(condition_df["flow_rate"], condition_df["CV"], marker="o")
plt.title("Average CV per Flow Rate")
plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Coefficient of Variation")
plt.tight_layout()
plt.show()

sns.lineplot(data=condition_df, x="flow_rate", y="burstiness_index", marker="o")
plt.title("Average Burstiness Index per Flow Rate")
plt.show()

plt.figure(figsize=(8,6))

# individual experiments
plt.scatter(
    experiment_df["flow_rate"],
    experiment_df["burstiness_index"],
    alpha=0.5
)

# mean + error bars
plt.errorbar(
    condition_stats["flow_rate"],
    condition_stats["burstiness_mean"],
    yerr=condition_stats["burstiness_se"],
    fmt='o',
    color='black',
    capsize=5
)

plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Burstiness Index")

plt.show()

#%%

# -*- coding: utf-8 -*-
"""
Burstiness and CV analysis of discontinuity events
Organized version with proper error bar calculation

Author: Zoe Yagil
Date: Feb 2026
"""

# =========================
# Imports
# =========================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# =========================
# Parameters
# =========================

DISCONTINUITY_PATH = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\merged_discontinuities_all_conditions.csv"


# =========================
# Load and prepare data
# =========================

df = pd.read_csv(DISCONTINUITY_PATH)

# Extract flow rate and experiment ID
df["flow_rate"] = df["file"].str.extract(r'(\d+)\s*rpm').astype(int)
df["experiment"] = df["file"].str.extract(r'(ZY_\d+)')


# =========================
# Step 1: Compute statistics per PC per experiment
# =========================

summary_rows = []

grouped = df.groupby(["flow_rate", "experiment", "PC"])

for (flow_rate, experiment, PC), group in grouped:

    times = np.sort(group["time_s"].values)

    if len(times) < 2:
        continue

    intervals = np.diff(times)

    mean_dist = np.mean(intervals)
    std_dist = np.std(intervals)

    CV = std_dist / mean_dist

    burstiness = (
        (std_dist - mean_dist) / (std_dist + mean_dist)
        if (std_dist + mean_dist) != 0 else np.nan
    )

    summary_rows.append({
        "flow_rate": flow_rate,
        "experiment": experiment,
        "PC": PC,
        "mean_inter_event_distance": mean_dist,
        "std_inter_event_distance": std_dist,
        "CV": CV,
        "burstiness_index": burstiness
    })

summary_df = pd.DataFrame(summary_rows)


# =========================
# Step 2: Average across PCs → experiment level
# Independent physical repeats
# =========================

experiment_df = (
    summary_df
    .groupby(["flow_rate", "experiment"], as_index=False)
    .agg({
        "mean_inter_event_distance": "mean",
        "std_inter_event_distance": "mean",
        "CV": "mean",
        "burstiness_index": "mean"
    })
)


# =========================
# Step 3: Compute condition mean and error bars
# Error bars calculated across experiments
# =========================

condition_stats = (
    experiment_df
    .groupby("flow_rate")
    .agg(
        burstiness_mean=("burstiness_index", "mean"),
        burstiness_std=("burstiness_index", "std"),
        CV_mean=("CV", "mean"),
        CV_std=("CV", "std"),
        N=("burstiness_index", "count")
    )
    .reset_index()
)

# Standard error
condition_stats["burstiness_se"] = (
    condition_stats["burstiness_std"] / np.sqrt(condition_stats["N"])
)

condition_stats["CV_se"] = (
    condition_stats["CV_std"] / np.sqrt(condition_stats["N"])
)


# =========================
# Step 4: Plot burstiness
# Scatter of experiments + mean ± SE
# =========================

plt.figure(figsize=(8, 6))

# individual experiments
plt.scatter(
    experiment_df["flow_rate"],
    experiment_df["burstiness_index"],
    alpha=0.6,
    label="Experiments"
)

# mean + error bars
plt.errorbar(
    condition_stats["flow_rate"],
    condition_stats["burstiness_mean"],
    yerr=condition_stats["burstiness_se"],
    fmt='o',
    color='black',
    capsize=5,
    label="Mean ± SE"
)

plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Burstiness Index")
plt.title("Burstiness vs Flow Rate")

plt.legend()
plt.tight_layout()
plt.show()


# =========================
# Step 5: Plot CV
# =========================

plt.figure(figsize=(8, 6))

plt.scatter(
    experiment_df["flow_rate"],
    experiment_df["CV"],
    alpha=0.6,
    label="Experiments"
)

plt.errorbar(
    condition_stats["flow_rate"],
    condition_stats["CV_mean"],
    yerr=condition_stats["CV_se"],
    fmt='o',
    color='black',
    capsize=5,
    label="Mean ± SE"
)

plt.xlabel("Flow Rate (rpm)")
plt.ylabel("Coefficient of Variation (CV)")
plt.title("CV vs Flow Rate")

plt.legend()
plt.tight_layout()
plt.show()


# =========================
# Optional: Save results
# =========================

# summary_df.to_csv("summary_per_PC.csv", index=False)
# experiment_df.to_csv("summary_per_experiment.csv", index=False)
# condition_stats.to_csv("summary_per_condition.csv", index=False)


# =========================
# Done
# =========================

print("Analysis complete.")

#%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os


# =========================
# Load discontinuity timestamps
# =========================

discontinuity_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\merged_discontinuities_all_conditions.csv"

df = pd.read_csv(discontinuity_path)


# =========================
# Extract metadata
# =========================

df["flow_rate"] = df["file"].str.extract(r'(\d+)\s*rpm').astype(int)
df["experiment"] = df["file"].str.extract(r'(ZY_\d+)')


# =========================
# Compute statistics per PC per experiment
# =========================

summary_rows = []

for (flow_rate, experiment, PC), group in df.groupby(["flow_rate", "experiment", "PC"]):

    times = np.sort(group["time_s"].values)

    if len(times) < 2:
        continue

    intervals = np.diff(times)

    mean_dist = np.mean(intervals)
    std_dist = np.std(intervals)

    CV = std_dist / mean_dist

    burstiness = (
        (std_dist - mean_dist) / (std_dist + mean_dist)
        if (std_dist + mean_dist) != 0 else np.nan
    )

    summary_rows.append({
        "flow_rate": flow_rate,
        "experiment": experiment,
        "PC": PC,
        "mean_inter_event_distance": mean_dist,
        "std_inter_event_distance": std_dist,
        "CV": CV,
        "burstiness_index": burstiness
    })


# =========================
# Create summary dataframe
# =========================

df_summary = pd.DataFrame(summary_rows)


# =========================
# Average over PCs → experiment level
# =========================

df_experiment_avg = (
    df_summary
    .groupby(["flow_rate", "experiment"])
    .mean(numeric_only=True)
    .reset_index()
)

df_experiment_avg["PC"] = "All"


# =========================
# Average over experiments → condition level
# =========================

df_condition_avg = (
    df_experiment_avg
    .groupby("flow_rate")
    .mean(numeric_only=True)
    .reset_index()
)

df_condition_avg["experiment"] = "All"
df_condition_avg["PC"] = "All"


# =========================
# Combine all summaries
# =========================

df_full = pd.concat(
    [df_summary, df_experiment_avg, df_condition_avg],
    ignore_index=True
)


# Sort properly
df_full = df_full.sort_values(by=["flow_rate", "experiment", "PC"])


# =========================
# Save summary
# =========================

summary_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\discontinuity_summary_stats.csv"

df_full.to_csv(summary_path, index=False)

print(f"\n📈 Summary statistics saved to:\n{summary_path}")


# =========================
# Plot directory
# =========================

plot_dir = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\plots"

os.makedirs(plot_dir, exist_ok=True)


# =========================
# Filter per-PC data
# =========================

df_per_PC = df_full[df_full["PC"] != "All"]


# =========================
# Plot 1: Heatmap - CV per PC and flow rate
# =========================

plt.figure(figsize=(10, 6))

pivot = df_per_PC.pivot(
    index="PC",
    columns="flow_rate",
    values="CV"
)

sns.heatmap(pivot, annot=True, cmap="viridis", fmt=".2f")

plt.title("CV per PC and Flow Rate")
plt.xlabel("Flow Rate (rpm)")
plt.ylabel("PC")

plt.tight_layout()

plt.sa
