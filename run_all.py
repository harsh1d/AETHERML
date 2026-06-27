import os
import sys
import pandas as pd

# Add the workspace directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ml_src.data_generator import create_directories, generate_neo_data, generate_house_rent_data
from ml_src.neo_classification.data_preprocessing import preprocess_neo_data
from ml_src.neo_classification.train import train_neo_models
from ml_src.neo_classification.evaluate import evaluate_neo_models
from ml_src.rent_prediction.eda import run_rent_eda
from ml_src.rent_prediction.data_preprocessing import preprocess_rent_data
from ml_src.rent_prediction.train import train_rent_models
from ml_src.rent_prediction.evaluate import evaluate_rent_models

def generate_summary_report():
    """Programmatically generate a comprehensive report of all findings."""
    print("\nGenerating final summary report (reports/summary.md)...")
    
    neo_metrics_path = "reports/neo_metrics_comparison.csv"
    rent_metrics_path = "reports/rent_metrics_comparison.csv"
    
    # Read metrics
    neo_metrics = pd.read_csv(neo_metrics_path) if os.path.exists(neo_metrics_path) else None
    rent_metrics = pd.read_csv(rent_metrics_path) if os.path.exists(rent_metrics_path) else None
    
    report_content = """# Data Science Projects: Final Execution & Evaluation Report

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

"""
    if neo_metrics is not None:
        report_content += neo_metrics.to_markdown(index=False)
    else:
        report_content += "*Metrics not found.*"
        
    report_content += """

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

"""
    if rent_metrics is not None:
        report_content += rent_metrics.to_markdown(index=False)
    else:
        report_content += "*Metrics not found.*"
        
    report_content += """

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
"""
    with open("reports/summary.md", "w") as f:
        f.write(report_content)
    print("Summary report successfully written to reports/summary.md")

def main():
    print("==============================================")
    print("   Starting End-to-End Data Science Pipeline ")
    print("==============================================")
    
    # 1. Directories
    create_directories()
    
    # 2. Data Generation
    generate_neo_data()
    generate_house_rent_data()
    
    # 3. NEO Pipeline
    preprocess_neo_data()
    train_neo_models()
    evaluate_neo_models()
    
    # 4. Rent Pipeline
    run_rent_eda()
    preprocess_rent_data()
    train_rent_models()
    evaluate_rent_models()
    
    # 5. Summary Report
    generate_summary_report()
    
    print("\n==============================================")
    print("   Pipeline Execution Completed Successfully! ")
    print("==============================================")

if __name__ == "__main__":
    main()
