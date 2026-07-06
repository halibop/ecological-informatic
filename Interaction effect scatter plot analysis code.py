import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import shap
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.preprocessing import StandardScaler
from matplotlib.ticker import MaxNLocator, FormatStrFormatter
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm

# Ignore all warnings
import warnings
warnings.filterwarnings("ignore")

# 1. Data Reading and Preparation
path = r"H:/desktop/ecosystem_value_density/new_interaction_effect_heatmap/tables/ARD.xlsx"
df = pd.read_excel(path)
X = df.drop(['ARD'], axis=1)
y = df['ARD']
y_log = np.log1p(y)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_log, test_size=0.3, random_state=42
)

model_xgb = XGBRegressor(random_state=42)
model_xgb.fit(X_train, y_train)

explainer = shap.TreeExplainer(model_xgb)
shap_interaction_values = explainer.shap_interaction_values(X_scaled)

# Get interaction values between Pi and SHEI
s_index = X.columns.get_loc('SHDI')
dm_index = X.columns.get_loc('C')
interaction_values = shap_interaction_values[:, s_index, dm_index]

dm_values = X['SHDI']  # Use Dm for color

# ========== Use the same color scheme as the heatmap ==========
# Modify color map: remove the darkest red and blue, and take the middle part of RdYlBu_r
original_cmap = plt.cm.RdYlBu_r
# Take the portion between 0.1 and 0.9, removing the darkest 0-0.1 and 0.9-1.0 parts
colors = original_cmap(np.linspace(0.1, 0.9, 256))
custom_cmap = LinearSegmentedColormap.from_list('modified_RdYlBu', colors)

# Set up a segmented color bar
n_colors = 10
vmin = dm_values.min()
vmax = dm_values.max()
bounds = np.linspace(vmin, vmax, n_colors + 1)
norm = BoundaryNorm(bounds, custom_cmap.N)

# ====== Lock the figure size ======
# Fixed figure size (in inches)
plot_width = 2.4   # Plot width (inches)
plot_height = 2.5  # Plot height (inches)

# Font size setting
font_size = 20  # You can adjust this value to test

# Dynamically calculate the margins required based on the font size
label_margin_factor = font_size / 100  # Adjust margin factor based on font size

# Calculate margins (in inches)
left_margin = 1.5 + label_margin_factor * 2      # Left margin, leave space for y-axis labels
bottom_margin = 1.2 + label_margin_factor * 1.5  # Bottom margin, leave space for x-axis labels
right_margin = 1.5  # Right margin, leave space for color bar
top_margin = 0.5    # Top margin

# Calculate total figure size
total_width = left_margin + plot_width + right_margin
total_height = bottom_margin + plot_height + top_margin

# Set rcParams
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['axes.unicode_minus'] = False

# Create figure
fig, ax = plt.subplots(figsize=(total_width, total_height))

# Set the position of the plot, ensuring the size of the plot frame is always fixed
ax_left = left_margin / total_width
ax_bottom = bottom_margin / total_height
ax_width = plot_width / total_width
ax_height = plot_height / total_height

ax.set_position([ax_left, ax_bottom, ax_width, ax_height])

# Set tick and grid
ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
ax.yaxis.set_major_locator(MaxNLocator(nbins=5))

ax.grid(True, color='gray', linestyle='--', linewidth=0.7, alpha=0.7)
ax.axhline(y=0, color='black', linestyle='--', linewidth=1.8, zorder=0)

# Plot scatter plot (using modified color scheme and segmented color bar)
sc = ax.scatter(
    X['C'], interaction_values, c=dm_values,
    cmap=custom_cmap, norm=norm, edgecolors='k', alpha=0.8
)

# ==== Colorbar settings ====
# Create colorbar, position fixed relative to the plot frame
cbar_left = ax_left + ax_width + 0.02
cbar_bottom = ax_bottom
cbar_width = 0.03
cbar_height = ax_height

cbar_ax = fig.add_axes([cbar_left, cbar_bottom, cbar_width, cbar_height])
cbar = fig.colorbar(sc, cax=cbar_ax, boundaries=bounds, ticks=bounds, spacing='uniform')

cbar.set_label('SHDI', fontweight='bold', fontsize=font_size, family='Times New Roman')
cbar.ax.tick_params(labelsize=font_size-3)

# Format the colorbar tick labels
tick_labels = [f'{bound:.2f}' for bound in bounds]
cbar.ax.set_yticklabels(tick_labels)

# Set colorbar label font
for label in cbar.ax.get_yticklabels():
    label.set_fontname('Times New Roman')
    label.set_fontsize(font_size-3)
    label.set_color('black')
    label.set_fontweight('bold')

# ==== XY-axis title settings ====
ax.set_xlabel('C', fontweight='bold', fontsize=font_size-2, family='Times New Roman')
ax.set_ylabel('SHAP Interaction Value', fontweight='bold', fontsize=font_size-2, family='Times New Roman')

# ==== Y-axis retain three decimal places ====
ax.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))

# ==== XY-axis tick label font settings ====
for label in (ax.get_xticklabels() + ax.get_yticklabels()):
    label.set_fontname('Times New Roman')
    label.set_fontsize(font_size)
    label.set_fontweight('bold')

# ====== Save Image ======
output_path = r'H:/desktop/ecosystem_value_density/new_interaction_effect_heatmap/ARD3.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')

# Print color scheme information
print("The fixed plot size color scheme has been applied:")
print("- Color Scheme: Modified RdYlBu_r (removing the darkest red and blue)")
print("- Colorbar: Segmented color blocks displayed")
print("- Number of segments: 10 color blocks")
print(f"- Plot size: {plot_width} x {plot_height} inches")
print(f"- Total figure size: {total_width:.2f} x {total_height:.2f} inches")
print(f"- Current font size: {font_size}")
print(f"- Dm value range: {dm_values.min():.3f} - {dm_values.max():.3f}")
print(f"- Image saved to: {output_path}")

plt.show()
