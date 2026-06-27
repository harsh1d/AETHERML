import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def run_rent_eda(raw_path="data/raw/house_rent_raw.csv", reports_dir="reports"):
    """
    Perform Exploratory Data Analysis on House Rent dataset.
    Generate and save descriptive statistics and visualizations.
    """
    print(f"\n--- Starting Exploratory Data Analysis for House Rent Prediction ---")
    print(f"Loading raw data from: {raw_path}")
    
    # 1. Load data
    df = pd.read_csv(raw_path)
    
    # Create directories for reports and figures
    figures_dir = os.path.join(reports_dir, "figures")
    os.makedirs(figures_dir, exist_ok=True)
    
    # 2. Descriptive statistics print
    print("\nDataset Info:")
    print(df.info())
    print("\nDescriptive Statistics for Numeric Features:")
    print(df.describe())
    print("\nDistribution of Categorical Feature 'location':")
    print(df['location'].value_counts())
    
    # Set plotting aesthetics
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({'font.size': 11, 'figure.titlesize': 14})
    
    # 3. Plot 1: Rent Price Distribution
    plt.figure(figsize=(9, 5))
    sns.histplot(df['rent_price'], kde=True, color='teal', bins=30)
    plt.axvline(df['rent_price'].mean(), color='red', linestyle='--', label=f'Mean: ${df["rent_price"].mean():.2f}')
    plt.axvline(df['rent_price'].median(), color='blue', linestyle='-.', label=f'Median: ${df["rent_price"].median():.2f}')
    plt.title("Distribution of House Rent Prices")
    plt.xlabel("Rent Price ($)")
    plt.ylabel("Frequency")
    plt.legend()
    plt.tight_layout()
    dist_plot_path = os.path.join(figures_dir, "eda_rent_price_dist.png")
    plt.savefig(dist_plot_path, dpi=300)
    plt.close()
    print(f"Saved rent price distribution plot to {dist_plot_path}")
    
    # 4. Plot 2: Rent Price by Location
    plt.figure(figsize=(9, 5.5))
    # Order by median price
    location_order = df.groupby('location')['rent_price'].median().sort_values(ascending=False).index
    sns.boxplot(x='location', y='rent_price', data=df, order=location_order, palette='Set2')
    plt.title("Rent Price Distribution by Location")
    plt.xlabel("Location")
    plt.ylabel("Rent Price ($)")
    plt.tight_layout()
    loc_plot_path = os.path.join(figures_dir, "eda_rent_by_location.png")
    plt.savefig(loc_plot_path, dpi=300)
    plt.close()
    print(f"Saved rent price by location boxplot to {loc_plot_path}")
    
    # 5. Plot 3: Scatter Plot Rent vs Size
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='size_sqft', y='rent_price', hue='location', alpha=0.7, data=df, palette='deep')
    plt.title("Rent Price vs. Property Size (sqft)")
    plt.xlabel("Size (sqft)")
    plt.ylabel("Rent Price ($)")
    plt.tight_layout()
    scatter_plot_path = os.path.join(figures_dir, "eda_rent_vs_size.png")
    plt.savefig(scatter_plot_path, dpi=300)
    plt.close()
    print(f"Saved Rent vs Size scatter plot to {scatter_plot_path}")
    
    # 6. Plot 4: Correlation Matrix Heatmap
    plt.figure(figsize=(8, 7))
    # Filter numerical cols
    numerical_cols = df.select_dtypes(include=[np.number]).columns
    # Drop property_id for correlation
    numerical_cols = [col for col in numerical_cols if col != 'property_id']
    corr_matrix = df[numerical_cols].corr()
    
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", vmin=-1.0, vmax=1.0, square=True)
    plt.title("Correlation Matrix of Numerical Features")
    plt.tight_layout()
    corr_plot_path = os.path.join(figures_dir, "eda_rent_correlation.png")
    plt.savefig(corr_plot_path, dpi=300)
    plt.close()
    print(f"Saved correlation matrix heatmap to {corr_plot_path}")
    
    print("EDA completed successfully.")

if __name__ == "__main__":
    run_rent_eda()
