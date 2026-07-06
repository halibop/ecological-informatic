
import pandas as pd
import shap
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, KFold, cross_val_score
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load data
file_path = r"H:/zhuomian/eco_value_density/new_interaction_effect_heatmap/tables/ARD.xlsx"
df = pd.read_excel(file_path)

# 2. Assume the target variable is 'ARD', the rest are features
target = 'ARD'
features = df.drop(columns=[target])

# 3. Split the dataset into training and test sets
X = features
y = df[target]

# 4. Initialize the model
rf_model = RandomForestRegressor(n_estimators=500, random_state=42)

# 5. Perform K-Fold cross-validation (5-fold, repeated 20 times)
kf = KFold(n_splits=5, shuffle=True, random_state=42)
cv_results = []

for _ in range(20):
    scores = cross_val_score(rf_model, X, y, cv=kf, scoring='neg_mean_squared_error')
    cv_results.append(np.mean(scores))

print(f"Mean of K-Fold Cross-Validation scores over 20 repetitions: {np.mean(cv_results)}")
print(f"Standard deviation of K-Fold Cross-Validation scores over 20 repetitions: {np.std(cv_results)}")

# 6. Train the final model
rf_model.fit(X, y)

# 7. Compute SHAP values and interaction values
explainer = shap.TreeExplainer(rf_model)
shap_values = explainer.shap_values(X)
shap_interaction_values = explainer.shap_interaction_values(X)  # (n_samples, n_features, n_features)

# 8. Calculate main effects
main_effects = np.mean(np.abs(shap_values), axis=0)

# 9. Calculate interaction effects (standard definition: sum the off-diagonal interaction terms, average them)
# Interaction effect matrix (mean absolute values), the diagonal is the main effect
interaction_matrix = np.mean(np.abs(shap_interaction_values), axis=0)  # shape: (n_features, n_features)

# Calculate total interaction effects for each feature (excluding its own main effect)
interaction_effects = []
for i in range(len(X.columns)):
    # Exclude the diagonal (itself), sum and average the interactions with other features
    effect = (np.sum(interaction_matrix[i, :]) - interaction_matrix[i, i]) / (len(X.columns) - 1)
    interaction_effects.append(effect)

# 10. Normalize main effects and interaction effects
main_relative = main_effects / np.sum(main_effects)
interaction_relative = np.array(interaction_effects) / np.sum(interaction_effects)

# 11. Create a DataFrame to store the results
results = pd.DataFrame({
    'Feature': X.columns,
    'Main Effect': main_effects,
    'Interaction Effect': interaction_effects,
    'Main Relative': main_relative,
    'Interaction Relative': interaction_relative
})

# 12. Save the results to an Excel file
output_path = r"H:/zhuomian/eco_value_density/new_interaction_effect_heatmap/tables/interaction_effects/ARD.xlsx"
results.to_excel(output_path, index=False)
print(f"Main and Interaction Effects have been saved to {output_path}")

# 13. Visualization: Interaction effect heatmap
plt.figure(figsize=(10,8))
sns.heatmap(
    interaction_matrix,
    xticklabels=X.columns,
    yticklabels=X.columns,
    annot=False,
    cmap="Oranges"
)
plt.title("SHAP Feature Interaction Matrix")
plt.tight_layout()
plt.show()
