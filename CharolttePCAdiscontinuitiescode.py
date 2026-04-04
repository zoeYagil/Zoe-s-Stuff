# ── Visual style parameters (shared by all 3 figures) ─────────────────────────
line_color         = '#747146'      # smoothed signal line color
line_width         = 3                # line thickness
marker_color       = '#fbf7c6'        # discontinuity marker fill color
marker_edge_color  = 'black'          # discontinuity marker edge color
marker_size        = 100              # marker size (points²)
font_size_title    = 32               # title font size
font_size_label    = 30               # axis label font size
font_size_legend   = 28              # legend font size
font_size_ticks    = 18              # tick label font size
# ──────────────────────────────────────────────────────────────────────────────
#%%
#For currents
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from scipy.signal import find_peaks, savgol_filter

# Parameters to play with
window_length = 14
polyorder = 2
peak_threshold = 8
trough_threshold = 3
magnitude_threshold = 1


# File path
file_path = "C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\FTIR\CZ_00023 - 40 rpm\PCA_scores.txt"
data = pd.read_csv(file_path, header=None, skiprows=1)

# User-selectable parameters
pc_column = 2  # Choose the column (2 for PC1, 3 for PC2, 4 for PC3)
pc_label = f"PC{pc_column - 1}"
curr_label = os.path.splitext(os.path.basename(file_path))[0]

time = data[0].values[:] * 1.1
pc_values = data[pc_column - 1].values[:]
pc_smoothed = savgol_filter(pc_values, window_length=window_length, polyorder=polyorder)

# Create output folder
folder = os.path.dirname(file_path)
folder_path = os.path.join(folder, f"{pc_label}_discontinuities")
os.makedirs(folder_path, exist_ok=True)
filename = os.path.basename(folder) + f"_{pc_label}_discontinuities"

def analyze_discontinuities(time, smoothed_values, peak_threshold, trough_threshold, magnitude_threshold):
    peaks, _ = find_peaks(smoothed_values, prominence=peak_threshold)
    troughs, _ = find_peaks(-smoothed_values, prominence=trough_threshold)
    discontinuities = np.sort(np.concatenate((peaks, troughs)))
    magnitudes = []

    for i in discontinuities:
        if i > 0 and i < len(smoothed_values) - 1:
            magnitude_before = abs(smoothed_values[i] - smoothed_values[i-1])
            magnitude_after = abs(smoothed_values[i] - smoothed_values[i+1])
            magnitudes.append(max(magnitude_before, magnitude_after))

    magnitudes = np.array(magnitudes)
    valid_indices = magnitudes >= magnitude_threshold
    discontinuities = discontinuities[valid_indices]
    magnitudes = magnitudes[valid_indices]

    return time[discontinuities], magnitudes, smoothed_values[discontinuities]

disc_times, disc_magnitudes, disc_values = analyze_discontinuities(
    time, pc_smoothed, peak_threshold, trough_threshold, magnitude_threshold
)

#plots for discontinuities in PC
# plt.figure(figsize=(12, 8))
# plt.plot(time, pc_smoothed, label=f'{pc_label} Smoothed', linewidth=2, color='blue')
# plt.scatter(disc_times, disc_values, label='Discontinuities', color='red', edgecolor='black', s=100)
# plt.xlabel('Time (s)', fontsize=14)
# plt.ylabel(pc_label, fontsize=14)
# plt.title(f'{pc_label} with Identified Discontinuities', fontsize=16)
# plt.legend(fontsize=12)
# plt.tight_layout()

#plots for discontinuities in current
# plt.figure(figsize=(12, 8))
# plt.plot(time, pc_smoothed, label=f'Current Smoothed', linewidth=2, color='blue')
# plt.scatter(disc_times, disc_values, label='Discontinuities', color='red', edgecolor='black', s=100)
# plt.xlabel('Time (s)', fontsize=14)
# plt.ylabel('Current', fontsize=14)
# plt.title(f'Current for exp {curr_label} with Identified Discontinuities', fontsize=16)
# plt.legend(fontsize=12)
# plt.tight_layout()

plt.figure(figsize=(12, 8))
plt.plot(time, pc_smoothed, label='Current Smoothed', linewidth=2, color='blue', zorder=1)
plt.scatter(
    disc_times,
    disc_values,
    label='Discontinuities',
    color=marker_color,
    edgecolor=marker_edge_color,
    s=marker_size,
    marker='o',
    linewidths=1,
    zorder=2
)
plt.xlabel('Time (s)', fontsize=14)
plt.ylabel('Current', fontsize=14)
plt.title(f'Current for exp {curr_label} with Identified Discontinuities', fontsize=16)
plt.legend(fontsize=12)
plt.tight_layout()

# plt.show()

png_path = os.path.join(folder_path, f"{curr_label}Current.png")
svg_path = os.path.join(folder_path, f"{filename}.svg")
plt.savefig(png_path, dpi=300)
plt.savefig(svg_path, format='svg')
plt.show()

metadata = {
    'SG Filter Window Length': [window_length],
    'SG Filter Polyorder': [polyorder],
    'Peak Threshold': [peak_threshold],
    'Trough Threshold': [trough_threshold],
    'Magnitude Threshold': [magnitude_threshold]
}
metadata_df = pd.DataFrame(metadata)

discontinuity_info = pd.DataFrame({
    'Discontinuity Time (s)': disc_times,
    'Discontinuity Magnitude': disc_magnitudes,
    'Discontinuity Value': disc_values
})

csv_filename = os.path.join(folder_path,f'Discontinuities_Metadata_{curr_label}.csv')
with open(csv_filename, 'w') as f:
    metadata_df.to_csv(f, index=False)
    f.write("\n")
    discontinuity_info.to_csv(f, index=False)

print(f"CSV report saved to: {csv_filename}")

#%%
#For specific PC in a specific experiment
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from scipy.signal import find_peaks, savgol_filter

# Parameters to play with
window_length = 90  #number of data points used for smothing
polyorder = 2 # the polynomy
peak_threshold = 1 #The minimum prominence required to consider a peak in your smoothed signal.
trough_threshold = 0.01 #The minimum prominence for troughs (valleys) in the signal.
magnitude_threshold = 0.001 #The minimum size of the change at a discontinuity.

# File path
file_path= r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\18 rpm - ZY_00047\PCA_scores.txt"
data = pd.read_csv(file_path, delim_whitespace=True, header=None)

# User-selectable parameters
pc_column = 4  # Choose the column (2 for PC1, 3 for PC2, 4 for PC3)
pc_label = f"PC{pc_column - 1}"
time = data[0].values[:] * 1.1
pc_values = data[pc_column - 1].values[:]


# Cut out the first 100 seconds
cut_index = np.where(time > 100)[0][0]
time = time[cut_index:]
pc_values = pc_values[cut_index:]

pc_smoothed = savgol_filter(pc_values, window_length=window_length, polyorder=polyorder)

# Create output folder
folder = os.path.dirname(file_path)
folder_path = os.path.join(folder, f"{pc_label}_discontinuities")
os.makedirs(folder_path, exist_ok=True)
filename = os.path.basename(folder) + f"_{pc_label}_discontinuities"

def analyze_discontinuities(time, smoothed_values, peak_threshold, trough_threshold, magnitude_threshold):
    peaks, _ = find_peaks(smoothed_values, prominence=peak_threshold)
    troughs, _ = find_peaks(-smoothed_values, prominence=trough_threshold)
    discontinuities = np.sort(np.concatenate((peaks, troughs)))
    magnitudes = []

    for i in discontinuities:
        if i > 0 and i < len(smoothed_values) - 1:
            magnitude_before = abs(smoothed_values[i] - smoothed_values[i-1])
            magnitude_after = abs(smoothed_values[i] - smoothed_values[i+1])
            magnitudes.append(max(magnitude_before, magnitude_after))

    magnitudes = np.array(magnitudes)
    valid_indices = magnitudes >= magnitude_threshold
    discontinuities = discontinuities[valid_indices]
    magnitudes = magnitudes[valid_indices]

    return time[discontinuities], magnitudes, smoothed_values[discontinuities]

disc_times, disc_magnitudes, disc_values = analyze_discontinuities(
    time, pc_smoothed, peak_threshold, trough_threshold, magnitude_threshold
)

plt.figure(figsize=(12, 8))
plt.plot(time, pc_smoothed, label=f'{pc_label} Smoothed', linewidth=line_width, color=line_color)
plt.scatter(disc_times, disc_values, label='Discontinuities',
            color=marker_color, edgecolor=marker_edge_color, s=marker_size)
plt.xlabel('Time (s)', fontsize=font_size_label)
plt.ylabel(pc_label, fontsize=font_size_label)
plt.title(f'{pc_label} with Identified Discontinuities', fontsize=font_size_title)
plt.legend(fontsize=font_size_legend)
plt.xticks(fontsize=font_size_ticks)
plt.yticks(fontsize=font_size_ticks)
plt.tight_layout()

png_path = os.path.join(folder_path, f"{filename}.png")
svg_path = os.path.join(folder_path, f"{filename}.svg")
plt.savefig(png_path, dpi=300)
plt.savefig(svg_path, format='svg')
plt.show()

metadata = {
    'SG Filter Window Length': [window_length],
    'SG Filter Polyorder': [polyorder],
    'Peak Threshold': [peak_threshold],
    'Trough Threshold': [trough_threshold],
    'Magnitude Threshold': [magnitude_threshold]
}
metadata_df = pd.DataFrame(metadata)

discontinuity_info = pd.DataFrame({
    'Discontinuity Time (s)': disc_times,
    'Discontinuity Magnitude': disc_magnitudes,
    'Discontinuity Value': disc_values
})

csv_filename = os.path.join(folder_path, 'Discontinuities_Metadata.csv')
with open(csv_filename, 'w') as f:
    metadata_df.to_csv(f, index=False)
    f.write("\n")
    discontinuity_info.to_csv(f, index=False)

print(f"CSV report saved to: {csv_filename}")
#%%
#For summed PCs

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from scipy.signal import find_peaks, savgol_filter

# Parameters to play with
window_length = 80
polyorder = 2
peak_threshold = 1
trough_threshold = 0.5
magnitude_threshold = 0.01

# File path
file_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\18 rpm - ZY_00049\PC_scores_summed_PC1-4\PC_scores_summed_PC1-4.csv"
file_name = os.path.basename(file_path)            # → "my_file.csv"
file_name_no_ext = os.path.splitext(file_name)[0]  # → "my_file"

print(file_name_no_ext)

data = pd.read_csv(file_path, sep=',', header=None)


# User-selectable parameters
pc_column = 2  # Choose the column (2 for PC1, 3 for PC2, 4 for PC3)
pc_label = f"PC{pc_column - 1}"
time = data.iloc[:, 0].astype(float).values * 1.1
pc_values = data.iloc[:, pc_column - 1].astype(float).values

# Cut out the first 100 seconds (same method as before)
cut_index = np.where(time > 100)[0][0]
time = time[cut_index:]
pc_values = pc_values[cut_index:]

pc_smoothed = savgol_filter(pc_values, window_length=window_length, polyorder=polyorder)

# Create output folder
folder = os.path.dirname(file_path)
folder_path = os.path.join(folder, file_name_no_ext)
os.makedirs(folder_path, exist_ok=True)
filename = os.path.basename(folder) + "_SummedPCs_discontinuities"

def analyze_discontinuities(time, smoothed_values, peak_threshold, trough_threshold, magnitude_threshold):
    peaks, _ = find_peaks(smoothed_values, prominence=peak_threshold)
    troughs, _ = find_peaks(-smoothed_values, prominence=trough_threshold)
    discontinuities = np.sort(np.concatenate((peaks, troughs)))
    magnitudes = []

    for i in discontinuities:
        if i > 0 and i < len(smoothed_values) - 1:
            magnitude_before = abs(smoothed_values[i] - smoothed_values[i-1])
            magnitude_after = abs(smoothed_values[i] - smoothed_values[i+1])
            magnitudes.append(max(magnitude_before, magnitude_after))

    magnitudes = np.array(magnitudes)
    valid_indices = magnitudes >= magnitude_threshold
    discontinuities = discontinuities[valid_indices]
    magnitudes = magnitudes[valid_indices]

    return time[discontinuities], magnitudes, smoothed_values[discontinuities]

disc_times, disc_magnitudes, disc_values = analyze_discontinuities(
    time, pc_smoothed, peak_threshold, trough_threshold, magnitude_threshold
)

plt.figure(figsize=(12, 8))
plt.plot(time, pc_smoothed, label=f'{pc_label} Smoothed', linewidth=line_width, color=line_color)
plt.scatter(disc_times, disc_values, label='Discontinuities',
            color=marker_color, edgecolor=marker_edge_color, s=marker_size)
plt.xlabel('Time (s)', fontsize=font_size_label)
plt.ylabel(pc_label, fontsize=font_size_label)
plt.title(file_name_no_ext + ' Identified Discontinuities', fontsize=font_size_title)
plt.legend(fontsize=font_size_legend)
plt.xticks(fontsize=font_size_ticks)
plt.yticks(fontsize=font_size_ticks)
plt.tight_layout()

png_path = os.path.join(folder_path, f"{filename}.png")
svg_path = os.path.join(folder_path, f"{filename}.svg")
plt.savefig(png_path, dpi=300)
plt.savefig(svg_path, format='svg')
plt.show()

metadata = {
    'SG Filter Window Length': [window_length],
    'SG Filter Polyorder': [polyorder],
    'Peak Threshold': [peak_threshold],
    'Trough Threshold': [trough_threshold],
    'Magnitude Threshold': [magnitude_threshold]
}
metadata_df = pd.DataFrame(metadata)

discontinuity_info = pd.DataFrame({
    'Discontinuity Time (s)': disc_times,
    'Discontinuity Magnitude': disc_magnitudes,
    'Discontinuity Value': disc_values
})

csv_filename = os.path.join(folder_path, 'Discontinuities_Metadata_SummemedPCs.csv')
with open(csv_filename, 'w') as f:
    metadata_df.to_csv(f, index=False)
    f.write("\n")
    discontinuity_info.to_csv(f, index=False)

print(f"CSV report saved to: {csv_filename}")



