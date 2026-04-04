"""
This code scans the main result folder, finds the discontinuities folders,
and looks for the Discontinuities_Metadata.csv.
It combines everything into one big table and adds a 'max_time_s' column
reflecting the actual duration of each experiment (max timestamp observed).
"""

import os
import pandas as pd

# --- Configuration ---
base_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm\40 rpm - ZY_00060"
output_file = 'merged_discontinuities.csv'
pc_prefix = 'PC'
file_name = 'Discontinuities_Metadata.csv'

# --- Extract parent directory name for the "file" column ---
parent_folder_name = os.path.basename(base_path.rstrip("/\\"))

# --- Initialize empty list for all data ---
merged_data = []

# --- Collect all valid dataframes first to find experiment max_time_s ---
print(f"Looking inside: {base_path}")
for item in os.listdir(base_path):
    folder_path = os.path.join(base_path, item)
    print(f"Found item: {item}")

    if os.path.isdir(folder_path) and item.startswith(f'{pc_prefix}') and item.endswith('_discontinuities'):
        print(f" -> Valid folder: {item}")
        try:
            pc_number = int(item[len(pc_prefix):-len('_discontinuities')])
        except ValueError:
            print(f" !! Could not extract PC number from: {item}")
            continue

        file_path = os.path.join(folder_path, file_name)
        print(f"    -> Looking for file: {file_path}")

        if os.path.exists(file_path):
            print(f"    -> File found.")
            try:
                df = pd.read_csv(file_path, header=None, skiprows=7)
                if df.shape[1] >= 3:
                    merged_data.append({
                        'pc_number': pc_number,
                        'df': df
                    })
                else:
                    print(f"    !! Warning: {file_path} has fewer than 3 columns.")
            except Exception as e:
                print(f"    !! Error reading {file_path}: {e}")
        else:
            print(f"    !! File not found: {file_path}")

# --- Compute experiment-level max_time_s (across all PCs) ---
# This is the latest event timestamp seen in any PC for this experiment.
if merged_data:
    all_times = []
    for entry in merged_data:
        all_times.extend(entry['df'].iloc[:, 0].tolist())
    experiment_max_time_s = max(all_times)
    print(f"\n⏱  Experiment max_time_s: {experiment_max_time_s:.3f} s")

    # --- Build final dataframes ---
    final_rows = []
    for entry in merged_data:
        df = entry['df']
        pc_number = entry['pc_number']
        temp_df = pd.DataFrame({
            'file':        [parent_folder_name] * len(df),
            'PC':          [pc_number] * len(df),
            'index':       list(range(1, len(df) + 1)),
            'time_s':      df.iloc[:, 0],
            'magnitude':   df.iloc[:, 1],
            'value':       df.iloc[:, 2],
            'max_time_s':  [experiment_max_time_s] * len(df),   # ← NEW
        })
        final_rows.append(temp_df)

    final_df = pd.concat(final_rows, ignore_index=True)
    merged_csv_path = os.path.join(base_path, output_file)
    final_df.to_csv(merged_csv_path, index=False)
    print(f"✅ Merged data saved to: {merged_csv_path}")
else:
    print("❌ No valid files found.")