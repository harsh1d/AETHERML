import os
import joblib
import pandas as pd
import time
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier

def train_neo_models(processed_dir="data/processed", models_dir="models/neo"):
    """
    Load preprocessed training data, train Logistic Regression,
    Random Forest, SVC, and Neural Network (MLP) classifiers, and save the trained models.
    """
    print(f"\n--- Starting Model Training for NEO Classification ---")
    
    # 1. Load preprocessed training data
    X_train = pd.read_csv(f"{processed_dir}/neo_X_train.csv")
    y_train = pd.read_csv(f"{processed_dir}/neo_y_train.csv").values.ravel()
    
    print(f"Loaded training data: X_train shape = {X_train.shape}, y_train shape = {y_train.shape}")
    
    # Create models directory
    os.makedirs(models_dir, exist_ok=True)
    
    # Define models
    # We use class_weight='balanced' for all classifiers to handle class imbalance
    # of the hazardous class (which constitutes approx 9-10% of the data).
    models = {
        "Logistic Regression": LogisticRegression(
            class_weight='balanced',
            random_state=42,
            max_iter=1000
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=12,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        ),
        "SVC": SVC(
            class_weight='balanced',
            probability=True,  # Set probability=True to allow ROC AUC computation during evaluation
            kernel='rbf',
            C=1.0,
            random_state=42
        ),
        "Neural Network": MLPClassifier(
            hidden_layer_sizes=(64, 32),
            max_iter=1000,
            early_stopping=True,
            random_state=42
        )
    }
    
    # Train and save each model
    for name, model in models.items():
        print(f"Training {name}...")
        start_time = time.time()
        model.fit(X_train, y_train)
        duration = time.time() - start_time
        print(f"{name} trained in {duration:.4f} seconds.")
        
        # Save model
        filename = name.lower().replace(" ", "_") + ".joblib"
        model_path = os.path.join(models_dir, filename)
        joblib.dump(model, model_path)
        print(f"Saved {name} model to {model_path}")
        
    print("NEO model training completed successfully.")

if __name__ == "__main__":
    train_neo_models()
