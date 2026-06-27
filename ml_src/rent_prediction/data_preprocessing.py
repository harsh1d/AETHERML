import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer

def preprocess_rent_data(raw_path="data/raw/house_rent_raw.csv", processed_dir="data/processed"):
    """
    Load raw Rent dataset, perform cleaning, encode categorical features,
    scale numerical features using a ColumnTransformer, split data,
    and save processed sets and transformer.
    """
    print(f"\n--- Starting Preprocessing for House Rent Prediction ---")
    print(f"Loading raw data from: {raw_path}")
    
    # 1. Load data
    df = pd.read_csv(raw_path)
    
    # 2. Basic Cleaning
    # Check for missing values
    null_counts = df.isnull().sum().sum()
    if null_counts > 0:
        print(f"Found {null_counts} null values. Dropping rows with nulls...")
        df = df.dropna()
        
    # Drop duplicates
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        print(f"Found {duplicate_count} duplicates. Removing...")
        df = df.drop_duplicates()
        
    # Drop uninformative features
    # 'property_id' is just an identifier and should not be used as a predictor
    X = df.drop(columns=['property_id', 'rent_price'])
    y = df['rent_price']
    
    print(f"Dataset shape: Features={X.shape}, Target={y.shape}")
    
    # 3. Define Categorical and Numerical Columns
    categorical_cols = ['location']
    numerical_cols = ['size_sqft', 'bedrooms', 'bathrooms', 'amenities_count', 'distance_to_center_miles', 'age_years']
    
    # 4. Train-Test Split (80/20 split)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    print(f"Train set shape: {X_train.shape}, Test set shape: {X_test.shape}")
    
    # 5. Define Pipeline for encoding and scaling
    # Use OneHotEncoder for categorical values and StandardScaler for numerical ones.
    # We fit the transformers only on the training set to prevent data leakage.
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_cols),
            ('num', StandardScaler(), numerical_cols)
        ]
    )
    
    # Fit on training data and transform both train and test
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)
    
    # Get feature names after transformation for readability
    cat_encoder = preprocessor.named_transformers_['cat']
    encoded_cat_names = cat_encoder.get_feature_names_out(categorical_cols).tolist()
    feature_names = encoded_cat_names + numerical_cols
    
    # Re-convert to DataFrame with names
    X_train_processed_df = pd.DataFrame(X_train_processed, columns=feature_names)
    X_test_processed_df = pd.DataFrame(X_test_processed, columns=feature_names)
    
    # 6. Save the ColumnTransformer for future predictions
    preprocessor_path = "models/rent/preprocessor.joblib"
    os.makedirs(os.path.dirname(preprocessor_path), exist_ok=True)
    joblib.dump(preprocessor, preprocessor_path)
    print(f"Saved fitted ColumnTransformer to {preprocessor_path}")
    print(f"Processed features: {feature_names}")
    
    # 7. Save preprocessed datasets
    os.makedirs(processed_dir, exist_ok=True)
    
    X_train_processed_df.to_csv(f"{processed_dir}/rent_X_train.csv", index=False)
    X_test_processed_df.to_csv(f"{processed_dir}/rent_X_test.csv", index=False)
    y_train.to_csv(f"{processed_dir}/rent_y_train.csv", index=False)
    y_test.to_csv(f"{processed_dir}/rent_y_test.csv", index=False)
    
    print("Preprocessing completed. Preprocessed files saved under data/processed/")
    
    return X_train_processed_df, X_test_processed_df, y_train, y_test

if __name__ == "__main__":
    preprocess_rent_data()
