# -*- coding: utf-8 -*-
"""
Created on Wed Jun 25 12:35:57 2025

@author: zoe-talya.ya
"""
#This code summes 
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

from scipy.stats import entropy as shannon_entropy


firstPCcol = 1;
lastPCcol = 5;

# --- Load discontinuity timestamps ---
discontinuity_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\FTIR\ZY_00056 - Bistability map\PCA_scores.txt"
#output_path = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\FTIR\ZY_00002 - 10 rpm\" + f"PC_scores_summed_PC{firstPCcol}-{lastPCcol-1}.csv"

data = pd.read_csv(discontinuity_path, delimiter='\t')

timestep = 1.1

# Convert columns 1–3 (PC scores) to float
data.iloc[:, firstPCcol:lastPCcol] = data.iloc[:, firstPCcol:lastPCcol].astype(float)

# Also convert the time column (column 0) to float
time = data.iloc[:, 0].astype(float) *timestep

summedScores = np.sum(data.iloc[:,firstPCcol:lastPCcol],axis=1)



print("Length of time column:", len(time))
print("Length of summed scores:", len(summedScores))

plt.figure(figsize=(10, 4), dpi=100)
plt.plot(time, summedScores)
plt.xlabel('Time [s]')
plt.ylabel('Summed scores')
plt.title('Summed PCA Scores Over Time')
plt.tight_layout()
plt.show()


# Create a new DataFrame with two specific columns
output_df = pd.DataFrame({
     'Time [s]': data.iloc[:, 0],
    'Summed Scores': summedScores
})

# Create output folder
folder = os.path.dirname(discontinuity_path)
print(folder)
folder_path = os.path.join(folder, f"PC_scores_summed_PC{firstPCcol}-{lastPCcol-1}")
print(folder_path)
os.makedirs(folder_path, exist_ok=True)

output_path = os.path.join(folder_path, f"PC_scores_summed_PC{firstPCcol}-{lastPCcol-1}.csv")

# Save it to a CSV file
output_df.to_csv(output_path, index=False,header = False)

#%%
# -*- coding: utf-8 -*-
"""
Batch sum PCA scores for selected experiments by number.
You only need to provide the experiment numbers, e.g. [1, 30].
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
master_folder = r"C:\Users\zoe-talya.ya\OneDrive - Technion\Documents\PhD\Results\Good experiments\All rpm"
pca_file_name = "PCA_scores.txt"   # name of PCA file inside each subfolder
delimiter = "\t"                   # tab-separated; change to ',' if CSV
timestep = 1.1

firstPCcol = 1   # inclusive
lastPCcol = 5    # exclusive, sums PC1-PC4

# List the experiment numbers you want to process
experiments_to_run = [61,36,37]  # just type the numbers you want

# --- HELPER FUNCTION ---
def get_subfolder_from_number(number, master_folder):
    """
    Finds a subfolder that contains 'ZY_XXXXX'
    regardless of the RPM prefix.
    """
    number_str = f"ZY_{str(number).zfill(5)}"

    for folder in os.listdir(master_folder):
        if number_str in folder:
            return os.path.join(master_folder, folder)

    raise ValueError(f"No folder found for experiment number {number}")

"""
def get_subfolder_from_number(number, master_folder):
    #Finds a subfolder starting with 'ZY_' that contains the experiment number
    number_str = str(number).zfill(5)  # pad with zeros
    for folder in os.listdir(master_folder):
        if folder.startswith("ZY_") and number_str in folder:
            return os.path.join(master_folder, folder)
    raise ValueError(f"No folder found for experiment number {number}")
"""

# --- PROCESS EACH EXPERIMENT ---
for exp_num in experiments_to_run:
    try:
        folder_path = get_subfolder_from_number(exp_num, master_folder)
        file_path = os.path.join(folder_path, pca_file_name)

        if not os.path.exists(file_path):
            print(f"❌ PCA file not found in {folder_path}, skipping.")
            continue

        # Load PCA data
        data = pd.read_csv(file_path, delimiter=delimiter)
        data.iloc[:, firstPCcol:lastPCcol] = data.iloc[:, firstPCcol:lastPCcol].astype(float)
        time = data.iloc[:, 0].astype(float) * timestep

        # Sum selected PCs
        summedScores = np.sum(data.iloc[:, firstPCcol:lastPCcol], axis=1)

        # Create output folder and file
        output_folder = os.path.join(folder_path, f"PC_scores_summed_PC{firstPCcol}-{lastPCcol-1}")
        os.makedirs(output_folder, exist_ok=True)
        output_file = os.path.join(output_folder, f"PC_scores_summed_PC{firstPCcol}-{lastPCcol-1}.csv")

        # Save summed PCs
        output_df = pd.DataFrame({"Time [s]": time, "Summed Scores": summedScores})
        output_df.to_csv(output_file, index=False, header=False)
        print(f"✅ Experiment {exp_num} processed. Saved to: {output_file}")

        # Optional: quick plot (comment out if batch)
        plt.figure(figsize=(8, 3))
        plt.plot(time, summedScores)
        plt.title(f"Experiment {exp_num}: Summed PCs {firstPCcol}-{lastPCcol-1}")
        plt.xlabel("Time [s]")
        plt.ylabel("Summed Scores")
        plt.tight_layout()
        plt.close()

    except Exception as e:
        print(f"❌ Error processing experiment {exp_num}: {e}")
