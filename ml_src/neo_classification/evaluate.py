import os
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve, confusion_matrix

def evaluate_neo_models(processed_dir="data/processed", models_dir="models/neo", reports_dir="reports"):
    """
    Load test datasets and models, calculate classification metrics,
    generate comparison tables, plot ROC curves and confusion matrices,
    and save reports and figures.
    """
    print(f"\n--- Starting Evaluation for NEO Classification ---")
    
    # 1. Load test data
    X_test = pd.read_csv(f"{processed_dir}/neo_X_test.csv")
    y_test = pd.read_csv(f"{processed_dir}/neo_y_test.csv").values.ravel()
    
    # Define models to load
    model_files = {
        "Logistic Regression": "logistic_regression.joblib",
        "Random Forest": "random_forest.joblib",
        "SVC": "svc.joblib",
        "Neural Network": "neural_network.joblib"
    }
    
    metrics_summary = []
    roc_data = {}
    confusion_matrices = {}
    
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
        
        # Predict classes and probabilities
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)
        
        metrics_summary.append({
            "Model": name,
            "Accuracy": acc,
            "Precision": prec,
            "Recall": rec,
            "F1-Score": f1,
            "ROC AUC": auc
        })
        
        # Save ROC curve data
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        roc_data[name] = (fpr, tpr, auc)
        
        # Save Confusion Matrix
        confusion_matrices[name] = confusion_matrix(y_test, y_pred)
        
        print(f"Evaluated {name}: Accuracy={acc:.4f}, Recall={rec:.4f}, ROC AUC={auc:.4f}")
        
    df_metrics = pd.DataFrame(metrics_summary)
    
    # Print metrics table
    print("\nModel Comparison Table:")
    print(df_metrics.to_string(index=False))
    
    # Save metrics table to csv
    os.makedirs(reports_dir, exist_ok=True)
    df_metrics.to_csv(f"{reports_dir}/neo_metrics_comparison.csv", index=False)
    
    # 3. Plot 1: Model Comparison (Accuracy vs Recall)
    plt.figure(figsize=(10, 6))
    df_melted = df_metrics.melt(id_vars="Model", value_vars=["Accuracy", "Recall"], var_name="Metric", value_name="Score")
    
    ax = sns.barplot(x="Model", y="Score", hue="Metric", data=df_melted, palette="muted")
    plt.title("NEO Classifiers: Accuracy vs Recall Comparison")
    plt.ylim(0.0, 1.05)
    plt.ylabel("Metric Score")
    plt.xlabel("Model")
    
    # Add values on top of bars
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.2f}',
                        (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom',
                        xytext=(0, 3), textcoords='offset points',
                        fontsize=10)
            
    plt.tight_layout()
    comparison_plot_path = f"{reports_dir}/figures/neo_model_comparison.png"
    plt.savefig(comparison_plot_path, dpi=300)
    plt.close()
    print(f"Saved model comparison plot to {comparison_plot_path}")
    
    # 4. Plot 2: ROC Curves
    plt.figure(figsize=(8, 6))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    for idx, (name, (fpr, tpr, auc)) in enumerate(roc_data.items()):
        plt.plot(fpr, tpr, color=colors[idx % len(colors)], lw=2, label=f'{name} (AUC = {auc:.3f})')
        
    plt.plot([0, 1], [0, 1], color='navy', lw=1.5, linestyle='--', label='Random Guess')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Receiver Operating Characteristic (ROC) Curves')
    plt.legend(loc="lower right")
    plt.tight_layout()
    
    roc_plot_path = f"{reports_dir}/figures/neo_roc_curves.png"
    plt.savefig(roc_plot_path, dpi=300)
    plt.close()
    print(f"Saved ROC curves plot to {roc_plot_path}")
    
    # 5. Plot 3: Confusion Matrices
    fig, axes = plt.subplots(1, len(confusion_matrices), figsize=(15, 4.5))
    if len(confusion_matrices) == 1:
        axes = [axes]
        
    for idx, (name, cm) in enumerate(confusion_matrices.items()):
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[idx], cbar=False,
                    xticklabels=['Not Hazardous', 'Hazardous'],
                    yticklabels=['Not Hazardous', 'Hazardous'])
        axes[idx].set_title(f'{name}')
        axes[idx].set_ylabel('Actual Label')
        axes[idx].set_xlabel('Predicted Label')
        
    plt.suptitle("Confusion Matrices - Near-Earth Object Classification")
    plt.tight_layout()
    cm_plot_path = f"{reports_dir}/figures/neo_confusion_matrices.png"
    plt.savefig(cm_plot_path, dpi=300)
    plt.close()
    print(f"Saved confusion matrices plot to {cm_plot_path}")
    
    return df_metrics

if __name__ == "__main__":
    evaluate_neo_models()
