import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import RepeatedKFold, cross_val_score
from sklearn.inspection import partial_dependence
from joblib import Parallel, delayed, cpu_count
import matplotlib.ticker as mticker
import os
from tqdm import tqdm

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 20
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelweight'] = 'bold'

# Configuration
data_path = r"H:/desktop/ecosystem_value_density/new_interaction_effect_heatmap/tables/ARD.xlsx"
output_dir = r'H:/desktop/python_plot_output'
os.makedirs(output_dir, exist_ok=True)
n_splits = 10
n_repeats = 20
random_state = 42
target = "ARD"

# Read data
data = pd.read_excel(data_path)
features = [col for col in data.columns if col != target]
X = data[features]
y = data[target]

# Random Forest
n_jobs = cpu_count()
rf = RandomForestRegressor(
    n_estimators=200,
    max_depth=8,
    min_samples_leaf=2,
    n_jobs=n_jobs,
    random_state=random_state,
    verbose=1
)
rkf = RepeatedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=random_state)
cv_scores = cross_val_score(rf, X, y, cv=rkf, scoring='r2', n_jobs=n_jobs)
print(f"RF repeated KFold R2 (mean ± std): {np.mean(cv_scores):.4f} ± {np.std(cv_scores):.4f}")

rf.fit(X, y)


def plot_custom_pdp(model, X, feature, save_dir, show_fig=False, q_range=(0, 1), grid_res=50):
    # Adjusting figsize parameter here to fix the figure size
    fig, ax = plt.subplots(figsize=(12, 7))  # Modify values here to adjust the plot size

    pd_result = partial_dependence(
        model, X, [feature],
        percentiles=q_range,
        grid_resolution=grid_res,
        kind='average'
    )
    grid = pd_result['grid_values'][0]
    pd_vals = pd_result['average'][0]

    # --- Fixed dashed grid lines, not overlapping with the main ticks ---
    # You can specify manually, like x_gridlines = np.arange(0, 10, 2)
    # Or automatically split the grid and shift it from the main ticks
    x_gridlines = np.linspace(np.min(grid), np.max(grid), 7)[1:-1]  # Excluding the endpoints
    y_gridlines = np.linspace(np.min(pd_vals), np.max(pd_vals), 7)[1:-1]  # Excluding the endpoints

    # Vertical dashed lines
    for x in x_gridlines:
        ax.axvline(x, linestyle=(0, (7, 5)), color=(0.3, 0.3, 0.3, 0.35), linewidth=1.3, zorder=0)

    # Horizontal dashed lines
    for y in y_gridlines:
        ax.axhline(y, linestyle=(0, (7, 5)), color=(0.3, 0.3, 0.3, 0.35), linewidth=1.3, zorder=0)

    # --- Main PDP line ---
    ax.plot(grid, pd_vals, color='black', linewidth=3, alpha=1)

    # --- Y-axis with three decimal places ---
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.3f'))

    # --- Other formatting ---
    ax.set_xlabel(feature, fontsize=56, fontweight="bold", fontname="Times New Roman")  # X-axis label font size
    ax.set_ylabel("")
    ax.set_title("")

    # Adjust the plot line width and ticks
    ax.tick_params(axis='both', labelsize=46, width=3)  # width parameter controls the tick line thickness

    # Set the plot frame line width
    for spine in ax.spines.values():
        spine.set_linewidth(4)  # Adjust the plot frame border thickness here

    # Set the font for tick labels
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontsize(65)  # Adjust the tick number size here
        label.set_fontweight('bold')
        label.set_fontname('Times New Roman')
    plt.tight_layout()
    pdp_path = os.path.join(save_dir, f"{feature}_pdp.png")
    plt.savefig(pdp_path, dpi=300, bbox_inches='tight', facecolor='white')
    if show_fig:
        plt.show()
    plt.close()
    print(f"[PDP] {feature} → {pdp_path}")


# Batch plotting
print("Batch plotting PDP (Main line + fixed dashed grid + Y-axis with three decimals)...")
Parallel(n_jobs=n_jobs)(
    delayed(plot_custom_pdp)(rf, X, feature, output_dir, False) for feature in tqdm(features, desc='PDP')
)
print(f"All PDP plots have been saved to: {output_dir}")
