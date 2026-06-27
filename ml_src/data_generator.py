import os
import numpy as np
import pandas as pd

def create_directories():
    """Ensure raw and processed data directories exist."""
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("models/neo", exist_ok=True)
    os.makedirs("models/rent", exist_ok=True)
    os.makedirs("reports/figures", exist_ok=True)
    print("Created directory structure: data/raw, data/processed, models/, reports/figures")

def generate_neo_data(n_records=5000, random_seed=42):
    """
    Generate realistic synthetic Near-Earth Objects (NEO) dataset.
    NASA PHA definition: miss_distance (MOID) < 0.05 AU and absolute_magnitude (H) <= 22.0
    """
    np.random.seed(random_seed)
    print(f"Generating {n_records} Near-Earth Object records...")
    
    neo_ids = np.arange(1000000, 1000000 + n_records)
    names = [f"Asteroid-{np.random.randint(100, 999)} {np.random.choice(['A', 'B', 'C', 'X', 'Y', 'Z'])}{np.random.randint(1000, 9999)}" for _ in range(n_records)]
    
    # Absolute magnitude (H) typically ranges from 10 (huge) to 30 (tiny)
    absolute_magnitude = np.random.uniform(12.0, 28.0, n_records)
    
    # Estimate diameters in km using standard formulas:
    # d_min occurs at highest albedo (0.25), d_max occurs at lowest albedo (0.05)
    est_diameter_min = (10 ** (3.12 - 0.2 * absolute_magnitude)) / 0.5
    est_diameter_max = (10 ** (3.12 - 0.2 * absolute_magnitude)) / np.sqrt(0.05)
    
    # Relative velocity (km/h)
    relative_velocity = np.random.normal(55000, 18000, n_records)
    relative_velocity = np.clip(relative_velocity, 5000, 160000)
    
    # Miss distance in Astronomical Units (AU)
    # 1 AU is approx 150 million km, miss distances are usually between 0.0001 and 0.5 AU
    miss_distance = np.random.uniform(0.0001, 0.5, n_records)
    
    # NASA PHA criteria: MOID < 0.05 AU and Absolute Magnitude H <= 22.0
    # Let's generate the ground truth based on this physical definition
    hazardous = (miss_distance < 0.05) & (absolute_magnitude <= 22.0)
    
    # Add slight realism/noise (1% labels flipped)
    noise_mask = np.random.rand(n_records) < 0.01
    hazardous = np.where(noise_mask, ~hazardous, hazardous)
    
    df_neo = pd.DataFrame({
        'id': neo_ids,
        'name': names,
        'est_diameter_min': est_diameter_min,
        'est_diameter_max': est_diameter_max,
        'relative_velocity': relative_velocity,
        'miss_distance': miss_distance,
        'orbiting_body': 'Earth',
        'sentry_object': np.random.choice([False, True], size=n_records, p=[0.998, 0.002]),
        'absolute_magnitude': absolute_magnitude,
        'hazardous': hazardous
    })
    
    filepath = "data/raw/neo_raw.csv"
    df_neo.to_csv(filepath, index=False)
    print(f"NEO dataset saved to {filepath}. Target class distribution: {df_neo['hazardous'].value_counts(normalize=True).to_dict()}")

def generate_house_rent_data(n_records=2000, random_seed=42):
    """
    Generate realistic synthetic House Rent Prediction dataset.
    Rent is determined by location, size, beds/baths, distance to center, amenities, and age.
    """
    np.random.seed(random_seed)
    print(f"Generating {n_records} House Rent records...")
    
    property_ids = np.arange(10000, 10000 + n_records)
    
    locations = ['Downtown', 'Midtown', 'Uptown', 'Suburbs', 'Rural']
    location_choices = np.random.choice(locations, size=n_records, p=[0.25, 0.25, 0.20, 0.20, 0.10])
    
    size_sqft = np.random.uniform(400, 3200, n_records)
    
    # Bedrooms correlated with size: 1 bed for ~500sqft, 2 beds for ~1000sqft, etc.
    bedrooms = np.zeros(n_records, dtype=int)
    for i, size in enumerate(size_sqft):
        if size < 700:
            bedrooms[i] = 1
        elif size < 1200:
            bedrooms[i] = np.random.choice([1, 2], p=[0.3, 0.7])
        elif size < 1800:
            bedrooms[i] = np.random.choice([2, 3], p=[0.4, 0.6])
        elif size < 2500:
            bedrooms[i] = np.random.choice([3, 4], p=[0.3, 0.7])
        else:
            bedrooms[i] = np.random.choice([4, 5], p=[0.4, 0.6])
            
    # Bathrooms correlated with bedrooms
    bathrooms = np.zeros(n_records, dtype=float)
    for i, beds in enumerate(bedrooms):
        if beds == 1:
            bathrooms[i] = 1.0
        elif beds == 2:
            bathrooms[i] = np.random.choice([1.0, 1.5, 2.0], p=[0.2, 0.3, 0.5])
        elif beds == 3:
            bathrooms[i] = np.random.choice([2.0, 2.5], p=[0.6, 0.4])
        else:
            bathrooms[i] = np.random.choice([2.5, 3.0, 3.5, 4.0], p=[0.2, 0.4, 0.3, 0.1])
            
    amenities_count = np.random.randint(0, 11, n_records)
    
    # Distance to city center (miles) - closer in Downtown, further in Suburbs/Rural
    distance_to_center = np.zeros(n_records)
    for i, loc in enumerate(location_choices):
        if loc == 'Downtown':
            distance_to_center[i] = np.random.exponential(scale=1.5)
        elif loc == 'Midtown':
            distance_to_center[i] = np.random.uniform(1.0, 5.0)
        elif loc == 'Uptown':
            distance_to_center[i] = np.random.uniform(3.0, 8.0)
        elif loc == 'Suburbs':
            distance_to_center[i] = np.random.normal(12.0, 3.0)
        else: # Rural
            distance_to_center[i] = np.random.uniform(15.0, 35.0)
    distance_to_center = np.clip(distance_to_center, 0.1, 45.0)
    
    age_years = np.random.randint(0, 70, n_records)
    
    # Base rent formula parameters
    base_rent = 500
    location_multipliers = {
        'Downtown': 950,
        'Midtown': 600,
        'Uptown': 450,
        'Suburbs': -50,
        'Rural': -350
    }
    
    rent_price = np.zeros(n_records)
    for i in range(n_records):
        loc = location_choices[i]
        loc_mod = location_multipliers[loc]
        size = size_sqft[i]
        beds = bedrooms[i]
        baths = bathrooms[i]
        amenities = amenities_count[i]
        dist = distance_to_center[i]
        age = age_years[i]
        
        # Linear structure
        price = (
            base_rent +
            loc_mod +
            size * 1.15 +
            beds * 180 +
            baths * 120 +
            amenities * 35 -
            dist * 25 -
            age * 4.5
        )
        
        # Add random noise
        price += np.random.normal(0, 120)
        # Ensure minimum reasonable price
        rent_price[i] = max(price, 350)
        
    df_rent = pd.DataFrame({
        'property_id': property_ids,
        'location': location_choices,
        'size_sqft': np.round(size_sqft, 1),
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'amenities_count': amenities_count,
        'distance_to_center_miles': np.round(distance_to_center, 2),
        'age_years': age_years,
        'rent_price': np.round(rent_price, 2)
    })
    
    filepath = "data/raw/house_rent_raw.csv"
    df_rent.to_csv(filepath, index=False)
    print(f"House rent dataset saved to {filepath}. Summary stats of rent_price:\n{df_rent['rent_price'].describe().to_dict()}")

if __name__ == "__main__":
    create_directories()
    generate_neo_data()
    generate_house_rent_data()
