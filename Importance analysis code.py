import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set fonts, prioritize fonts that support superscripts
plt.rcParams['font.sans-serif'] = ['Times New Roman', 'DejaVu Sans', 'Arial', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

# Set file paths
input_file = r"H:\desktop\ecosystem_value_density\new_important_plots\tables\ARD1.xlsx"
output_folder = r"H:\desktop\ecosystem_value_density\new_important_plots\tables\filtered"

# Ensure output folder exists
os.makedirs(output_folder, exist_ok=True)

# Read the Excel file
try:
    df = pd.read_excel(input_file)
    print("Data loaded successfully!")
    print(f"Data shape: {df.shape}")
    print(f"Column names: {df.columns.tolist()}")
except Exception as e:
    print(f"Error reading the file: {e}")
    exit()

# Check the data
print("\nFirst 5 rows of data:")
print(df.head())

# Assume 'TEBD' is the target variable, the other columns are the influencing factors
target_col = 'ARD'  # Modify based on the actual target column name

# Check if the target variable exists
if target_col not in df.columns:
    print(f"Target variable '{target_col}' not found")
    print("Please choose the target variable from the following columns:")
    for i, col in enumerate(df.columns):
        print(f"{i + 1}. {col}")

    # If TEBD does not exist, try finding similar column names
    possible_targets = [col for col in df.columns if 'TEBD' in col.upper() or 'tebd' in col.lower()]
    if possible_targets:
        target_col = possible_targets[0]
        print(f"Possible target variable found: {target_col}")
    else:
        print("Please modify the 'target_col' variable in the code to the correct column name")
        exit()

# Prepare the data
# Remove non-numeric columns and the target variable, keeping only the feature variables
feature_cols = []
for col in df.columns:
    if col != target_col and df[col].dtype in ['int64', 'float64']:
        feature_cols.append(col)

if len(feature_cols) == 0:
    print("No numeric feature variables found")
    exit()

print(f"\nFeature variables: {feature_cols}")

# Handle missing values
df_clean = df.dropna(subset=[target_col] + feature_cols)
print(f"Data shape after cleaning: {df_clean.shape}")

X = df_clean[feature_cols]
y = df_clean[target_col]

# Random forest feature importance analysis
print("\n=== Random Forest Feature Importance Analysis ===")
rf = RandomForestRegressor(n_estimators=100, random_state=62)
rf.fit(X, y)

# Calculate predictions and R²
y_pred = rf.predict(X)
r2 = r2_score(y, y_pred)

print(f"Random Forest R²: {r2:.4f}")

# Create importance dataframe and normalize
rf_importance = pd.DataFrame({
    'Driving factor': feature_cols,
    'Importance': rf.feature_importances_
})

# Normalize the importance (sum equals 1)
rf_importance['Normalized_Importance'] = rf_importance['Importance'] / rf_importance['Importance'].sum()

# Sort by importance
rf_importance = rf_importance.sort_values('Normalized_Importance', ascending=False)

print("\nRandom Forest Feature Importance (Normalized - sum equals 1):")
print(rf_importance[['Driving factor', 'Normalized_Importance']].round(4))
print(f"Importance sum validation: {rf_importance['Normalized_Importance'].sum():.4f}")

# Create visualization chart
plt.figure(figsize=(12, 8))

# Set colors
colors = ['#2B8F4A' if i % 2 == 0 else '#CCEA9C' for i in range(len(rf_importance))]

# Create horizontal bar chart
bars = plt.barh(range(len(rf_importance)), rf_importance['Normalized_Importance'],
                color=colors, alpha=1.0, edgecolor='black', linewidth=0.5)

# Set Y-axis labels (using Times New Roman font)
plt.yticks(range(len(rf_importance)), rf_importance['Driving factor'])
for label in plt.gca().get_yticklabels():
    label.set_fontfamily('Times New Roman')
    label.set_fontsize(12)
    label.set_fontweight('bold')

# Set X-axis tick labels font
for label in plt.gca().get_xticklabels():
    label.set_fontfamily('Times New Roman')
    label.set_fontsize(12)
    label.set_fontweight('bold')

# Set X-axis limits dynamically
plt.xlim(0, max(rf_importance['Normalized_Importance']) * 1.1)
plt.xlabel('Normalized Importance', fontsize=14, fontweight='bold', fontfamily='Times New Roman')
plt.ylabel('Driving Factors', fontsize=14, fontweight='bold', fontfamily='Times New Roman')

# Add R² value to the chart (avoid superscript characters)
plt.text(0.98, 0.98, f'R2 = {r2:.4f}', transform=plt.gca().transAxes,
         fontsize=16, fontweight='bold', ha='right', va='top',
         fontfamily='Times New Roman',
         bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

# Set chart style
plt.gca().spines['top'].set_visible(True)
plt.gca().spines['right'].set_visible(True)
plt.gca().spines['bottom'].set_linewidth(1)
plt.gca().spines['left'].set_linewidth(1)

# Add grid lines
plt.grid(True, alpha=0.3, linestyle='--')

# Adjust layout
plt.tight_layout()

# Save the chart
plot_file = os.path.join(output_folder, 'TEBD_importance_plot.png')
plt.savefig(plot_file, dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

# Create final result table
final_results = pd.DataFrame({
    'Driving factor': rf_importance['Driving factor'],
    'Normalized_Importance': rf_importance['Normalized_Importance'],
    'R_squared': [r2] * len(rf_importance)  # Display R² value for each row
})

# Save results to Excel file
output_file = os.path.join(output_folder, 'ARD1.xlsx')
final_results.to_excel(output_file, index=False)

print(f"\nResults saved to: {output_file}")
print(f"Chart saved to: {plot_file}")

# Display final results
print("\n=== Final Results ===")
print(final_results.round(4))

print(f"\n=== Analysis Completed ===")
print(f"Random Forest model R²: {r2:.4f}")
print(f"Analyzed {len(feature_cols)} influencing factors")
print(f"Result file saved at: {output_folder}")
