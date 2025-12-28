# Datasets

Place your data files here:

## Required Files (for production)

1. **delhi_wards.geojson**
   - Delhi ward boundaries with proper geometry
   - Source: Delhi Government Open Data Portal
   - Format: GeoJSON (EPSG:4326)

2. **rainfall_imd.csv**
   - Historical rainfall data from IMD
   - Columns: date, ward_name, rainfall_mm
   - Source: India Meteorological Department

3. **drainage_network.geojson**
   - Delhi drainage network shapefile
   - Source: Delhi Jal Board / PWD

4. **flood_complaints.csv**
   - Historical citizen complaints
   - Columns: date, ward_name, location, severity
   - Source: Delhi MCD

## Data Sources

### Government Portals
- **Delhi Open Data**: https://data.gov.in
- **IMD**: https://mausam.imd.gov.in
- **Delhi GIS**: https://gis.dda.org.in

### Sample Data
For hackathon demo, use the generated data from `populate_db.py` script.

## Data Processing

If you have raw data, process it using:

```python
# Example preprocessing script
import pandas as pd
import geopandas as gpd

# Load and clean rainfall data
df = pd.read_csv('rainfall_imd_raw.csv')
df['date'] = pd.to_datetime(df['date'])
df = df[df['rainfall_mm'] >= 0]  # Remove negative values
df.to_csv('rainfall_imd.csv', index=False)

# Load GeoJSON
gdf = gpd.read_file('delhi_wards_raw.geojson')
gdf = gdf.to_crs('EPSG:4326')  # Convert to WGS84
gdf.to_file('delhi_wards.geojson', driver='GeoJSON')
```

## Notes

- All spatial data should be in EPSG:4326 (WGS84)
- Ensure ward names are consistent across all datasets
- Dates should be in YYYY-MM-DD format
- Keep a copy of original raw data
