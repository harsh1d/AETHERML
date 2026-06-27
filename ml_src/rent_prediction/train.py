import os
import joblib
import pandas as pd
import time
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor

def train_rent_models(processed_dir="data/processed", models_dir="models/rent"):
    """
    Load preprocessed training data, train Linear Regression,
    Ridge Regression, and Random Forest Regressor models, and save them.
    """
    print(f"\n--- Starting Model Training for House Rent Prediction ---")
    
    # 1. Load training data
    X_train = pd.read_csv(f"{processed_dir}/rent_X_train.csv")
    y_train = pd.read_csv(f"{processed_dir}/rent_y_train.csv").values.ravel()
    
    print(f"Loaded training data: X_train shape = {X_train.shape}, y_train shape = {y_train.shape}")
    
    # Create models directory
    os.makedirs(models_dir, exist_ok=True)
    
    # Define models
    models = {
        "Linear Regression": LinearRegression(),
        "Ridge Regression": Ridge(alpha=1.0, random_state=42),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=150,
            max_depth=10,
            random_state=42,
            n_jobs=-1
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
        
    print("House Rent model training completed successfully.")

if __name__ == "__main__":
    train_rent_models()
