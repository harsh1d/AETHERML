import os
import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="AetherML Suite API", description="Production API for Asteroid Hazard Classification and Rent Estimation models.")

# Allow CORS for easier testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------
# Load Saved Models & Processors
# ----------------------------------------------------
MODELS_NEO = {}
MODELS_RENT = {}
SCALER_NEO = None
PREPROCESSOR_RENT = None

try:
    # Load NEO components
    SCALER_NEO = joblib.load("models/neo/scaler.joblib")
    MODELS_NEO["logistic_regression"] = joblib.load("models/neo/logistic_regression.joblib")
    MODELS_NEO["random_forest"] = joblib.load("models/neo/random_forest.joblib")
    MODELS_NEO["svc"] = joblib.load("models/neo/svc.joblib")
    MODELS_NEO["neural_network"] = joblib.load("models/neo/neural_network.joblib")
    print("Successfully loaded all NEO classification models and scaler.")
except Exception as e:
    print(f"Error loading NEO models: {e}")

try:
    # Load Rent components
    PREPROCESSOR_RENT = joblib.load("models/rent/preprocessor.joblib")
    MODELS_RENT["linear_regression"] = joblib.load("models/rent/linear_regression.joblib")
    MODELS_RENT["ridge_regression"] = joblib.load("models/rent/ridge_regression.joblib")
    MODELS_RENT["random_forest_regressor"] = joblib.load("models/rent/random_forest_regressor.joblib")
    print("Successfully loaded all Rent regression models and column transformer.")
except Exception as e:
    print(f"Error loading Rent models: {e}")


# ----------------------------------------------------
# Pydantic Schemas for Requests & Responses
# ----------------------------------------------------
class NeoPredictionRequest(BaseModel):
    model_config = {'protected_namespaces': ()}
    est_diameter_min: float = Field(..., ge=0, description="Minimum estimated diameter in km")
    est_diameter_max: float = Field(..., ge=0, description="Maximum estimated diameter in km")
    relative_velocity: float = Field(..., ge=0, description="Relative velocity in km/h")
    miss_distance: float = Field(..., ge=0, description="Miss distance in Astronomical Units (AU)")
    absolute_magnitude: float = Field(..., ge=0, description="Absolute magnitude (brightness) of the object")
    model_type: str = Field("random_forest", description="Model to use: 'logistic_regression', 'random_forest', or 'svc'")

class NeoPredictionResponse(BaseModel):
    model_config = {'protected_namespaces': ()}
    is_hazardous: bool
    probability: float
    model_used: str

class RentPredictionRequest(BaseModel):
    model_config = {'protected_namespaces': ()}
    location: str = Field(..., description="Location of property: 'Downtown', 'Midtown', 'Uptown', 'Suburbs', or 'Rural'")
    size_sqft: float = Field(..., ge=100, description="Property size in square feet")
    bedrooms: int = Field(..., ge=1, description="Number of bedrooms")
    bathrooms: float = Field(..., ge=1, description="Number of bathrooms")
    amenities_count: int = Field(..., ge=0, le=10, description="Number of amenities (0-10)")
    distance_to_center_miles: float = Field(..., ge=0, description="Distance to city center in miles")
    age_years: int = Field(..., ge=0, description="Age of the property in years")
    model_type: str = Field("linear_regression", description="Model to use: 'linear_regression', 'ridge_regression', or 'random_forest_regressor'")

class RentPredictionResponse(BaseModel):
    model_config = {'protected_namespaces': ()}
    estimated_rent: float
    model_used: str


# ----------------------------------------------------
# API Endpoints
# ----------------------------------------------------

@app.post("/api/predict/neo", response_model=NeoPredictionResponse)
def predict_neo(request: NeoPredictionRequest):
    if SCALER_NEO is None:
        raise HTTPException(status_code=500, detail="NEO Scaler is not loaded.")
    
    model_name = request.model_type.lower()
    if model_name not in MODELS_NEO:
        raise HTTPException(status_code=400, detail=f"Model '{request.model_type}' not available. Choose from {list(MODELS_NEO.keys())}")
    
    model = MODELS_NEO[model_name]
    
    # Feature columns order must match:
    # ['est_diameter_min', 'est_diameter_max', 'relative_velocity', 'miss_distance', 'absolute_magnitude']
    input_data = pd.DataFrame([{
        'est_diameter_min': request.est_diameter_min,
        'est_diameter_max': request.est_diameter_max,
        'relative_velocity': request.relative_velocity,
        'miss_distance': request.miss_distance,
        'absolute_magnitude': request.absolute_magnitude
    }])
    
    try:
        # Scale features
        scaled_data = SCALER_NEO.transform(input_data)
        scaled_df = pd.DataFrame(scaled_data, columns=input_data.columns)
        
        # Inference
        prediction = model.predict(scaled_df)[0]
        
        # Class probabilities
        prob = model.predict_proba(scaled_df)[0][1] # Probability of hazardous (class 1)
        
        return NeoPredictionResponse(
            is_hazardous=bool(prediction == 1),
            probability=float(prob),
            model_used=model_name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

@app.post("/api/predict/rent", response_model=RentPredictionResponse)
def predict_rent(request: RentPredictionRequest):
    if PREPROCESSOR_RENT is None:
        raise HTTPException(status_code=500, detail="Rent ColumnTransformer preprocessor is not loaded.")
    
    model_name = request.model_type.lower()
    if model_name not in MODELS_RENT:
        raise HTTPException(status_code=400, detail=f"Model '{request.model_type}' not available. Choose from {list(MODELS_RENT.keys())}")
    
    model = MODELS_RENT[model_name]
    
    # Input DataFrame matches the raw fields (except property_id, rent_price)
    # ['location', 'size_sqft', 'bedrooms', 'bathrooms', 'amenities_count', 'distance_to_center_miles', 'age_years']
    input_data = pd.DataFrame([{
        'location': request.location,
        'size_sqft': request.size_sqft,
        'bedrooms': request.bedrooms,
        'bathrooms': request.bathrooms,
        'amenities_count': request.amenities_count,
        'distance_to_center_miles': request.distance_to_center_miles,
        'age_years': request.age_years
    }])
    
    try:
        # Transform inputs using the preprocessor pipeline
        processed_data = PREPROCESSOR_RENT.transform(input_data)
        
        # We need to ensure we reconstruct feature names since the model was trained on DataFrame
        cat_encoder = PREPROCESSOR_RENT.named_transformers_['cat']
        encoded_cat_names = cat_encoder.get_feature_names_out(['location']).tolist()
        num_cols = ['size_sqft', 'bedrooms', 'bathrooms', 'amenities_count', 'distance_to_center_miles', 'age_years']
        feature_names = encoded_cat_names + num_cols
        
        processed_df = pd.DataFrame(processed_data, columns=feature_names)
        
        # Inference
        prediction = model.predict(processed_df)[0]
        # Rent cannot be negative
        rent_est = max(float(prediction), 300.0)
        
        return RentPredictionResponse(
            estimated_rent=round(rent_est, 2),
            model_used=model_name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

@app.get("/api/metrics")
def get_metrics():
    """Retrieve evaluation summaries of trained models."""
    neo_metrics_path = "reports/neo_metrics_comparison.csv"
    rent_metrics_path = "reports/rent_metrics_comparison.csv"
    
    res = {}
    if os.path.exists(neo_metrics_path):
        res["neo"] = pd.read_csv(neo_metrics_path).to_dict(orient="records")
    else:
        res["neo"] = []
        
    if os.path.exists(rent_metrics_path):
        res["rent"] = pd.read_csv(rent_metrics_path).to_dict(orient="records")
    else:
        res["rent"] = []
        
    return res


# ----------------------------------------------------
# Static Assets Serving & Root Route
# ----------------------------------------------------

# Mount figures directory (serves plots generated by data pipeline)
if os.path.exists("reports/figures"):
    app.mount("/figures", StaticFiles(directory="reports/figures"), name="figures")
else:
    print("Warning: reports/figures folder does not exist yet. Please run run_all.py first.")

# Root Route serves index.html
@app.get("/")
def read_root():
    static_index = "static/index.html"
    if os.path.exists(static_index):
        return FileResponse(static_index)
    else:
        raise HTTPException(status_code=404, detail="static/index.html not found. Place your frontend files in static/ directory.")

# Mount static folder for CSS, JS, Images
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
