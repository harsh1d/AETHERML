import os
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def evaluate_rent_models(processed_dir="data/processed", models_dir="models/rent", reports_dir="reports"):
    """
    Load test datasets and models, calculate regression metrics,
    generate comparison tables, plot diagnostics, and save reports/figures.
    """
    print(f"\n--- Starting Evaluation for House Rent Prediction ---")
    
    # 1. Load test data
    X_test = pd.read_csv(f"{processed_dir}/rent_X_test.csv")
    y_test = pd.read_csv(f"{processed_dir}/rent_y_test.csv").values.ravel()
    
    model_files = {
        "Linear Regression": "linear_regression.joblib",
        "Ridge Regression": "ridge_regression.joblib",
        "Random Forest Regressor": "random_forest_regressor.joblib"
    }
    
    metrics_summary = []
    predictions = {}
    
    # Set plot styling
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({'font.size': 11, 'figure.titlesize': 14})
    
    # 2. Evaluate each model
    for name, filename in model_files.items():
        model_path = os.path.join(models_dir, filename)
        if not os.path.exists(model_path):
            print(f"Warning: Model file {model_path} not found. Skipping.")
            continue
            
        model = joblib.load(model_path)
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        metrics_summary.append({
            "Model": name,
            "MAE": mae,
            "MSE": mse,
            "RMSE": rmse,
            "R2 Score": r2
        })
        
        predictions[name] = y_pred
        print(f"Evaluated {name}: MAE={mae:.2f}, RMSE={rmse:.2f}, R2={r2:.4f}")
        
    df_metrics = pd.DataFrame(metrics_summary)
    
    # Print metrics table
    print("\nModel Comparison Table:")
    print(df_metrics.to_string(index=False))
    
    # Save metrics table to csv
    os.makedirs(reports_dir, exist_ok=True)
    df_metrics.to_csv(f"{reports_dir}/rent_metrics_comparison.csv", index=False)
    
    # 3. Plot 1: Predicted vs Actual for all models
    fig, axes = plt.subplots(1, len(predictions), figsize=(16, 5), sharey=True)
    if len(predictions) == 1:
        axes = [axes]
        
    for idx, (name, y_pred) in enumerate(predictions.items()):
        sns.scatterplot(x=y_test, y=y_pred, alpha=0.5, ax=axes[idx], color='purple')
        # Plot y = x line
        min_val = min(y_test.min(), y_pred.min())
        max_val = max(y_test.max(), y_pred.max())
        axes[idx].plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='Ideal Fit')
        
        axes[idx].set_title(f"{name}")
        axes[idx].set_xlabel("Actual Rent Price ($)")
        if idx == 0:
            axes[idx].set_ylabel("Predicted Rent Price ($)")
        axes[idx].legend()
        
    plt.suptitle("Actual vs. Predicted Rent Prices")
    plt.tight_layout()
    pred_plot_path = f"{reports_dir}/figures/rent_pred_vs_actual.png"
    plt.savefig(pred_plot_path, dpi=300)
    plt.close()
    print(f"Saved predictions scatter plot to {pred_plot_path}")
    
    # 4. Plot 2: Residuals Plot for all models
    fig, axes = plt.subplots(1, len(predictions), figsize=(16, 5), sharey=True)
    if len(predictions) == 1:
        axes = [axes]
        
    for idx, (name, y_pred) in enumerate(predictions.items()):
        residuals = y_test - y_pred
        sns.scatterplot(x=y_pred, y=residuals, alpha=0.5, ax=axes[idx], color='coral')
        axes[idx].axhline(0, color='red', linestyle='--', lw=2)
        axes[idx].set_title(f"{name} Residuals")
        axes[idx].set_xlabel("Predicted Rent Price ($)")
        if idx == 0:
            axes[idx].set_ylabel("Residuals ($)")
            
    plt.suptitle("Residuals Analysis (Errors)")
    plt.tight_layout()
    residuals_plot_path = f"{reports_dir}/figures/rent_residuals.png"
    plt.savefig(residuals_plot_path, dpi=300)
    plt.close()
    print(f"Saved residuals plot to {residuals_plot_path}")
    
    # 5. Plot 3: R2 and RMSE bar charts
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    sns.barplot(x="Model", y="R2 Score", data=df_metrics, ax=ax1, palette="viridis")
    ax1.set_title("Model R2 Score Comparison (Higher is Better)")
    ax1.set_ylim(0.0, 1.05)
    ax1.set_ylabel("R2 Score")
    for p in ax1.patches:
        height = p.get_height()
        ax1.annotate(f'{height:.3f}', (p.get_x() + p.get_width() / 2., height),
                    ha='center', va='bottom', xytext=(0, 3), textcoords='offset points')
        
    sns.barplot(x="Model", y="RMSE", data=df_metrics, ax=ax2, palette="magma")
    ax2.set_title("Model RMSE Comparison (Lower is Better)")
    ax2.set_ylabel("RMSE ($)")
    for p in ax2.patches:
        height = p.get_height()
        ax2.annotate(f'${height:.1f}', (p.get_x() + p.get_width() / 2., height),
                    ha='center', va='bottom', xytext=(0, 3), textcoords='offset points')
        
    plt.suptitle("House Rent Regression Models Comparison")
    plt.tight_layout()
    comp_plot_path = f"{reports_dir}/figures/rent_model_comparison.png"
    plt.savefig(comp_plot_path, dpi=300)
    plt.close()
    print(f"Saved metrics bar charts to {comp_plot_path}")
    
    return df_metrics

if __name__ == "__main__":
    evaluate_rent_models()
