import pandas as pd
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from scipy.stats import gaussian_kde
import contextily as ctx

def generate_synthetic_data(num_regions=20):
    """Generates synthetic epidemiological data for demonstration."""
    np.random.seed(42)
    data = {
        'region_id': range(num_regions),
        'latitude': np.random.uniform(30, 50, num_regions),
        'longitude': np.random.uniform(-120, -70, num_regions),
        'cases': np.random.randint(0, 100, num_regions),
        'population': np.random.randint(1000, 10000, num_regions)
    }
    return pd.DataFrame(data)

def calculate_incidence_rate(df):
    """Calculates the incidence rate per 1000 population."""
    df['incidence_rate'] = (df['cases'] / df['population']) * 1000
    return df

def detect_clusters_dbscan(df, eps=0.5, min_samples=5):
    """Detects spatial clusters using DBSCAN."""
    coords = df[['latitude', 'longitude']].values
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    clusters = dbscan.fit_predict(coords)
    df['cluster'] = clusters
    return df

def visualize_clusters(gdf):
    """Visualizes the detected clusters on a map."""
    fig, ax = plt.subplots(figsize=(10, 10))
    gdf.plot(column='cluster', legend=True, ax=ax, cmap='viridis')
    ctx.add_basemap(ax, crs=gdf.crs, source=ctx.providers.OpenStreetMap.Mapnik)
    ax.set_title('Disease Outbreak Clusters')
    ax.set_xlabel('Longitude')
    ax.set_ylabel('Latitude')
    plt.show()

def predict_hotspots(df, bandwidth=0.5):
    """Predicts potential hotspots using Kernel Density Estimation."""
    x = df['longitude']
    y = df['latitude']
    kde = gaussian_kde([x, y], bw_method=bandwidth)

    # Create a grid of points for prediction
    xmin, xmax = x.min() - 1, x.max() + 1
    ymin, ymax = y.min() - 1, y.max() + 1
    xx, yy = np.mgrid[xmin:xmax:100j, ymin:ymax:100j]
    positions = np.vstack([xx.ravel(), yy.ravel()])
    f = np.reshape(kde(positions).T, xx.shape)

    # Plot the results
    fig, ax = plt.subplots(figsize=(10, 10))
    contour = ax.contourf(xx, yy, f, cmap='viridis')
    ax.plot(x, y, 'k.', markersize=5)
    ax.set_xlim([xmin, xmax])
    ax.set_ylim([ymin, ymax])
    ax.set_xlabel('Longitude')
    ax.set_ylabel('Latitude')
    ax.set_title('Predicted Disease Outbreak Hotspots (KDE)')
    fig.colorbar(contour, ax=ax)
    plt.show()

def main():
    """Main function to execute the analysis."""
    # Generate synthetic data
    data = generate_synthetic_data()

    # Calculate incidence rate
    data = calculate_incidence_rate(data)

    # Convert to GeoDataFrame
    gdf = gpd.GeoDataFrame(data, geometry=gpd.points_from_xy(data.longitude, data.latitude), crs="EPSG:4326")

    # Detect spatial clusters
    gdf = detect_clusters_dbscan(gdf)

    # Visualize clusters
    visualize_clusters(gdf.to_crs(epsg=3857)) # Convert to Web Mercator for basemap compatibility

    # Predict hotspots
    predict_hotspots(data)

if __name__ == "__main__":
    main()