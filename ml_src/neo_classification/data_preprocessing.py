import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

def preprocess_neo_data(raw_path="data/raw/neo_raw.csv", processed_dir="data/processed"):
    """
    Load raw NEO dataset, clean it, perform feature selection,
    scale numerical features, split into train/test, and save outputs.
    """
    print(f"\n--- Starting Preprocessing for NEO Classification ---")
    print(f"Loading raw data from: {raw_path}")
    
    # 1. Load data
    df = pd.read_csv(raw_path)
    
    # 2. Basic Cleaning
    # Check for missing values
    null_counts = df.isnull().sum().sum()
    if null_counts > 0:
        print(f"Found {null_counts} null values. Dropping rows with nulls...")
        df = df.dropna()
    else:
        print("No missing values found.")
        
    # Drop duplicates
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        print(f"Found {duplicate_count} duplicates. Removing...")
        df = df.drop_duplicates()
        
    # 3. Feature Selection
    # Drop non-predictive/constant fields
    # 'id' and 'name' are identifiers.
    # 'orbiting_body' is constant ('Earth').
    # 'sentry_object' has extremely low variance (99.8% False).
    uninformative_cols = ['id', 'name', 'orbiting_body', 'sentry_object']
    features_to_use = [col for col in df.columns if col not in uninformative_cols and col != 'hazardous']
    
    print(f"Features selected for classification: {features_to_use}")
    
    X = df[features_to_use]
    y = df['hazardous'].astype(int) # Convert boolean target to 0/1
    
    print(f"Dataset shape: {X.shape}, Class distribution (hazardous): {y.value_counts(normalize=True).to_dict()}")
    
    # 4. Train-Test Split (80/20 split, stratifying by target due to class imbalance)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Train set shape: {X_train.shape}, Test set shape: {X_test.shape}")
    
    # 5. Feature Scaling
    # Logistic Regression and SVMs are highly sensitive to variable scales.
    # Standardizing features ensures faster and stable convergence.
    scaler = StandardScaler()
    
    # Fit on train, transform both train and test
    X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), columns=X_train.columns)
    X_test_scaled = pd.DataFrame(scaler.transform(X_test), columns=X_test.columns)
    
    # Save the scaler for inference deployment
    scaler_path = "models/neo/scaler.joblib"
    os.makedirs(os.path.dirname(scaler_path), exist_ok=True)
    joblib.dump(scaler, scaler_path)
    print(f"Saved fitted StandardScaler to {scaler_path}")
    
    # 6. Save preprocessed datasets
    os.makedirs(processed_dir, exist_ok=True)
    
    X_train_scaled.to_csv(f"{processed_dir}/neo_X_train.csv", index=False)
    X_test_scaled.to_csv(f"{processed_dir}/neo_X_test.csv", index=False)
    y_train.to_csv(f"{processed_dir}/neo_y_train.csv", index=False)
    y_test.to_csv(f"{processed_dir}/neo_y_test.csv", index=False)
    
    print("Preprocessing completed. Preprocessed files saved under data/processed/")
    
    return X_train_scaled, X_test_scaled, y_train, y_test

if __name__ == "__main__":
    preprocess_neo_data()
