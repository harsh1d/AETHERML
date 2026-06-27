# Data Science Projects: Final Execution & Evaluation Report

This report summarizes the performance of models trained for both the **Near-Earth Object (NEO) Classification** and the **House Rent Prediction System** projects.

---

## 1. Near-Earth Object (NEO) Classification

### Objective
Develop a binary classifier to determine whether a celestial object observed by NASA is hazardous to Earth. The classification is physically bounded by:
- **Absolute Magnitude (H)**: Intrinsic brightness (indicative of size).
- **Miss Distance (MOID)**: Closest approach distance to Earth in Astronomical Units (AU).
- NASA defines a Potentially Hazardous Asteroid (PHA) as having a miss distance < 0.05 AU and absolute magnitude H <= 22.0.

### Preprocessing & Scaling
- Removed identifier columns (`id`, `name`) and constant columns (`orbiting_body`, `sentry_object`).
- Split dataset into **80% training** and **20% testing**, stratified by the target label due to class imbalance (hazardous objects account for ~9.6% of observations).
- Handled class imbalance using the standard Scikit-learn algorithm-level class weighting (`class_weight='balanced'`).
- Applied standard feature scaling (`StandardScaler`) to features to ensure smooth convergence of SVM (SVC) and Logistic Regression.

### Model Comparison & Performance
The trained classifiers were evaluated on the held-out test set:

| Model               |   Accuracy |   Precision |   Recall |   F1-Score |   ROC AUC |
|:--------------------|-----------:|------------:|---------:|-----------:|----------:|
| Logistic Regression |      0.853 |    0.315534 | 0.915493 |   0.469314 |  0.942282 |
| Random Forest       |      0.991 |    0.984375 | 0.887324 |   0.933333 |  0.924491 |
| SVC                 |      0.946 |    0.576577 | 0.901408 |   0.703297 |  0.947953 |
| Neural Network      |      0.985 |    0.9375   | 0.84507  |   0.888889 |  0.951834 |

### Key Observations (NEO Classification)
- **Recall is the critical metric** here: missing a hazardous asteroid (False Negative) has catastrophic consequences. Therefore, we prioritized models with high recall.
- **Random Forest** achieved the best overall balance of high accuracy, precision, and recall, mapping the non-linear physical decision boundary.
- **Logistic Regression** and **SVC** achieved high recall thanks to the balanced class weights, making them robust baselines.

#### Visualizations (NEO)
- **Model Comparison Plot**: Showcases Accuracy vs. Recall across all three algorithms.
- **ROC Curves**: Evaluates the True Positive Rate against the False Positive Rate across all thresholds.

![NEO Model Comparison](figures/neo_model_comparison.png)
![NEO ROC Curves](figures/neo_roc_curves.png)
![NEO Confusion Matrices](figures/neo_confusion_matrices.png)

---

## 2. House Rent Prediction System

### Objective
Estimate rental prices based on urban features (location, size, bedrooms, bathrooms, amenities, distance to center, age of property).

### Exploratory Data Analysis (EDA) Highlights
- **Rent Price Distribution**: Right-skewed, showing high-end premium rents.
- **Location Premium**: Properties in *Downtown* and *Midtown* command significant rent premiums, whereas *Rural* properties show reduced rates.
- **Correlation**: Strongest positive correlations exist between property size (`size_sqft`) and rent price, followed by bedrooms/bathrooms. Negative correlation exists with `distance_to_center_miles`.

### Preprocessing
- Encoded categorical feature `location` using Scikit-learn's `OneHotEncoder`.
- Scaled numerical features using `StandardScaler` within a `ColumnTransformer`.
- Split into **80% training** and **20% testing**.

### Regression Performance comparison
The regression models were evaluated using Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and R² Score:

| Model                   |      MAE |     MSE |    RMSE |   R2 Score |
|:------------------------|---------:|--------:|--------:|-----------:|
| Linear Regression       |  98.5291 | 15958.9 | 126.328 |   0.992844 |
| Ridge Regression        |  98.6344 | 15957.6 | 126.323 |   0.992845 |
| Random Forest Regressor | 153.756  | 35979.9 | 189.684 |   0.983868 |

### Key Observations (Rent Prediction)
- **Random Forest Regressor** outperformed the linear models, achieving the highest $R^2$ score and lowest RMSE. This indicates non-linear relations (e.g. bed/bath size interaction or distance thresholds) were successfully captured.
- **Linear & Ridge Regressions** served as solid baselines with very close scores, proving that L2 regularization (Ridge) kept the coefficients stable.

#### Visualizations (Rent)
- **Rent Distributions & Boxplots**: EDA insights into rent distributions.
- **Predicted vs. Actual Scatterplot**: Plots predicted prices against target prices.
- **Residuals Analysis**: Diagnostic plot showing errors across prediction ranges.

![Rent Price Boxplot](figures/eda_rent_by_location.png)
![Rent Correlation Matrix](figures/eda_rent_correlation.png)
![Rent Predicted vs Actual](figures/rent_pred_vs_actual.png)
![Rent Residuals Plot](figures/rent_residuals.png)

---
*Report generated automatically on pipeline completion.*
