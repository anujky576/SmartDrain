import psycopg
import random
from datetime import datetime, timedelta
from db import get_db_connection

# Delhi wards with actual GeoJSON coordinates
DELHI_WARDS = [
    {
        "name": "Rohini", "zone": "North West", "elevation": 216, "population": 650000,
        "coordinates": [[[77.05, 28.74], [77.09, 28.74], [77.09, 28.78], [77.05, 28.78], [77.05, 28.74]]]
    },
    {
        "name": "Dwarka", "zone": "South West", "elevation": 220, "population": 550000,
        "coordinates": [[[77.03, 28.56], [77.08, 28.56], [77.08, 28.61], [77.03, 28.61], [77.03, 28.56]]]
    },
    {
        "name": "Najafgarh", "zone": "South West", "elevation": 214, "population": 450000,
        "coordinates": [[[76.95, 28.58], [77.00, 28.58], [77.00, 28.63], [76.95, 28.63], [76.95, 28.58]]]
    },
    {
        "name": "Model Town", "zone": "North", "elevation": 218, "population": 400000,
        "coordinates": [[[77.18, 28.71], [77.22, 28.71], [77.22, 28.75], [77.18, 28.75], [77.18, 28.71]]]
    },
    {
        "name": "Karol Bagh", "zone": "Central", "elevation": 222, "population": 500000,
        "coordinates": [[[77.18, 28.64], [77.21, 28.64], [77.21, 28.67], [77.18, 28.67], [77.18, 28.64]]]
    },
    {
        "name": "Shahdara", "zone": "North East", "elevation": 215, "population": 700000,
        "coordinates": [[[77.27, 28.67], [77.32, 28.67], [77.32, 28.72], [77.27, 28.72], [77.27, 28.67]]]
    },
    {
        "name": "Patparganj", "zone": "East", "elevation": 213, "population": 600000,
        "coordinates": [[[77.28, 28.61], [77.32, 28.61], [77.32, 28.65], [77.28, 28.65], [77.28, 28.61]]]
    },
    {
        "name": "Narela", "zone": "North", "elevation": 230, "population": 350000,
        "coordinates": [[[77.06, 28.82], [77.10, 28.82], [77.10, 28.86], [77.06, 28.86], [77.06, 28.82]]]
    },
    {
        "name": "Alipur", "zone": "North", "elevation": 222, "population": 420000,
        "coordinates": [[[77.12, 28.78], [77.16, 28.78], [77.16, 28.82], [77.12, 28.82], [77.12, 28.78]]]
    },
    {
        "name": "Civil Lines", "zone": "North", "elevation": 228, "population": 320000,
        "coordinates": [[[77.21, 28.67], [77.24, 28.67], [77.24, 28.70], [77.21, 28.70], [77.21, 28.67]]]
    },
    {
        "name": "Mehrauli", "zone": "South", "elevation": 240, "population": 380000,
        "coordinates": [[[77.16, 28.51], [77.20, 28.51], [77.20, 28.55], [77.16, 28.55], [77.16, 28.51]]]
    },
    {
        "name": "Saket", "zone": "South", "elevation": 235, "population": 450000,
        "coordinates": [[[77.20, 28.52], [77.23, 28.52], [77.23, 28.55], [77.20, 28.55], [77.20, 28.52]]]
    },
    {
        "name": "Vasant Vihar", "zone": "South West", "elevation": 232, "population": 280000,
        "coordinates": [[[77.15, 28.55], [77.18, 28.55], [77.18, 28.58], [77.15, 28.58], [77.15, 28.55]]]
    },
    {
        "name": "Defence Colony", "zone": "South", "elevation": 230, "population": 320000,
        "coordinates": [[[77.23, 28.56], [77.26, 28.56], [77.26, 28.59], [77.23, 28.59], [77.23, 28.56]]]
    },
    {
        "name": "Kalkaji", "zone": "South East", "elevation": 225, "population": 410000,
        "coordinates": [[[77.25, 28.54], [77.28, 28.54], [77.28, 28.57], [77.25, 28.57], [77.25, 28.54]]]
    },
    {
        "name": "Mayur Vihar", "zone": "East", "elevation": 218, "population": 520000,
        "coordinates": [[[77.28, 28.57], [77.32, 28.57], [77.32, 28.61], [77.28, 28.61], [77.28, 28.57]]]
    },
    {
        "name": "Laxmi Nagar", "zone": "East", "elevation": 216, "population": 480000,
        "coordinates": [[[77.27, 28.63], [77.30, 28.63], [77.30, 28.66], [77.27, 28.66], [77.27, 28.63]]]
    },
    {
        "name": "Janakpuri", "zone": "West", "elevation": 224, "population": 440000,
        "coordinates": [[[77.06, 28.61], [77.10, 28.61], [77.10, 28.65], [77.06, 28.65], [77.06, 28.61]]]
    },
    {
        "name": "Rajouri Garden", "zone": "West", "elevation": 223, "population": 390000,
        "coordinates": [[[77.11, 28.63], [77.14, 28.63], [77.14, 28.66], [77.11, 28.66], [77.11, 28.63]]]
    },
    {
        "name": "Pitampura", "zone": "North West", "elevation": 219, "population": 430000,
        "coordinates": [[[77.12, 28.68], [77.15, 28.68], [77.15, 28.71], [77.12, 28.71], [77.12, 28.68]]]
    },
    {
        "name": "Connaught Place", "zone": "Central", "elevation": 226, "population": 250000,
        "coordinates": [[[77.20, 28.62], [77.23, 28.62], [77.23, 28.64], [77.20, 28.64], [77.20, 28.62]]]
    },
    {
        "name": "Yamuna Vihar", "zone": "North East", "elevation": 214, "population": 380000,
        "coordinates": [[[77.26, 28.69], [77.29, 28.69], [77.29, 28.72], [77.26, 28.72], [77.26, 28.69]]]
    },
]

def create_geojson_polygon(coordinates):
    """Convert coordinate array to PostGIS polygon string"""
    coords_str = ", ".join([f"{lon} {lat}" for lon, lat in coordinates[0]])
    return f"SRID=4326;POLYGON(({coords_str}))"

def populate_wards(conn):
    """Insert ward data with actual GeoJSON polygons"""
    print("📍 Populating wards...")
    cur = conn.cursor()
    
    for ward in DELHI_WARDS:
        geom = create_geojson_polygon(ward['coordinates'])
        
        cur.execute("""
            INSERT INTO wards (ward_name, zone_name, geom, elevation, population)
            VALUES (%s, %s, ST_GeomFromEWKT(%s), %s, %s)
            ON CONFLICT DO NOTHING;
        """, (ward['name'], ward['zone'], geom, ward['elevation'], ward['population']))
    
    conn.commit()
    print(f"✅ Inserted {len(DELHI_WARDS)} wards")

def populate_rainfall(conn):
    """Generate sample rainfall data for the last 90 days"""
    print("🌧️  Generating rainfall data...")
    cur = conn.cursor()
    
    cur.execute("SELECT ward_id FROM wards")
    ward_ids = [row[0] for row in cur.fetchall()]
    
    # Generate data for last 90 days
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=90)
    
    inserted = 0
    for ward_id in ward_ids:
        current_date = start_date
        while current_date <= end_date:
            # Monsoon season (June-Sept) has higher rainfall
            if current_date.month in [6, 7, 8, 9]:
                rainfall = random.uniform(10, 150)
            else:
                rainfall = random.uniform(0, 30)
            
            cur.execute("""
                INSERT INTO rainfall_data (ward_id, date, rainfall_mm)
                VALUES (%s, %s, %s)
                ON CONFLICT (ward_id, date) DO NOTHING;
            """, (ward_id, current_date, rainfall))
            
            current_date += timedelta(days=1)
            inserted += 1
    
    conn.commit()
    print(f"✅ Inserted {inserted} rainfall records")

def populate_drainage(conn):
    """Generate drainage infrastructure data"""
    print("🚰 Generating drainage data...")
    cur = conn.cursor()
    
    cur.execute("SELECT ward_id FROM wards")
    ward_ids = [row[0] for row in cur.fetchall()]
    
    for ward_id in ward_ids:
        drain_length = random.uniform(10, 50)
        condition_score = random.randint(2, 5)
        total_drains = random.randint(50, 200)
        blocked_drains = random.randint(0, int(total_drains * 0.3))
        last_cleaned = datetime.now().date() - timedelta(days=random.randint(10, 180))
        
        cur.execute("""
            INSERT INTO drainage_info 
            (ward_id, drain_length_km, drain_condition_score, last_cleaned_date, 
             total_drains, blocked_drains)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (ward_id) DO NOTHING;
        """, (ward_id, drain_length, condition_score, last_cleaned, 
              total_drains, blocked_drains))
    
    conn.commit()
    print(f"✅ Inserted drainage data for {len(ward_ids)} wards")

def populate_flood_events(conn):
    """Generate historical flood events"""
    print("⚠️  Generating flood event history...")
    cur = conn.cursor()
    
    cur.execute("SELECT ward_id FROM wards")
    ward_ids = [row[0] for row in cur.fetchall()]
    
    inserted = 0
    # Generate 3-10 random flood events per ward over last 2 years
    for ward_id in ward_ids:
        num_events = random.randint(3, 10)
        
        for _ in range(num_events):
            # Random date in last 2 years
            days_ago = random.randint(0, 730)
            event_date = datetime.now().date() - timedelta(days=days_ago)
            
            # More severe events during monsoon
            if event_date.month in [7, 8]:
                severity = random.randint(3, 5)
                water_depth = random.uniform(20, 100)
                duration = random.uniform(2, 12)
            else:
                severity = random.randint(1, 3)
                water_depth = random.uniform(5, 40)
                duration = random.uniform(0.5, 4)
            
            affected_area = random.uniform(0.1, 2.5)
            
            try:
                cur.execute("""
                    INSERT INTO flood_events 
                    (ward_id, event_date, severity, water_depth_cm, 
                     duration_hours, affected_area_sq_km)
                    VALUES (%s, %s, %s, %s, %s, %s);
                """, (ward_id, event_date, severity, water_depth, 
                      duration, affected_area))
                inserted += 1
            except:
                pass  # Skip duplicates
    
    conn.commit()
    print(f"✅ Inserted {inserted} flood events")

def calculate_initial_risk_scores(conn):
    """Calculate initial risk scores for all wards"""
    print("📊 Calculating risk scores...")
    cur = conn.cursor()
    
    cur.execute("""
        WITH ward_metrics AS (
            SELECT 
                w.ward_id,
                COALESCE(
                    (SELECT AVG(rainfall_mm) 
                     FROM rainfall_data 
                     WHERE ward_id = w.ward_id 
                     AND date >= CURRENT_DATE - INTERVAL '7 days'),
                    50
                ) as avg_rainfall,
                COALESCE(
                    (SELECT COUNT(*) 
                     FROM flood_events 
                     WHERE ward_id = w.ward_id 
                     AND event_date >= CURRENT_DATE - INTERVAL '730 days'),
                    0
                ) as flood_count,
                COALESCE(d.drain_condition_score, 3) as drain_score,
                COALESCE(w.elevation, 250) as elevation
            FROM wards w
            LEFT JOIN drainage_info d ON w.ward_id = d.ward_id
        )
        INSERT INTO risk_scores (ward_id, risk_score, risk_level, updated_at)
        SELECT 
            ward_id,
            LEAST(100, 
                (LEAST(avg_rainfall, 100) / 100 * 40) +
                (LEAST(flood_count, 10) / 10 * 30) +
                ((6 - drain_score) / 5 * 20) +
                ((300 - LEAST(elevation, 300)) / 300 * 10)
            ) as risk_score,
            CASE 
                WHEN LEAST(100, 
                    (LEAST(avg_rainfall, 100) / 100 * 40) +
                    (LEAST(flood_count, 10) / 10 * 30) +
                    ((6 - drain_score) / 5 * 20) +
                    ((300 - LEAST(elevation, 300)) / 300 * 10)
                ) > 60 THEN 'HIGH'
                WHEN LEAST(100, 
                    (LEAST(avg_rainfall, 100) / 100 * 40) +
                    (LEAST(flood_count, 10) / 10 * 30) +
                    ((6 - drain_score) / 5 * 20) +
                    ((300 - LEAST(elevation, 300)) / 300 * 10)
                ) > 30 THEN 'MEDIUM'
                ELSE 'LOW'
            END as risk_level,
            CURRENT_TIMESTAMP
        FROM ward_metrics
        ON CONFLICT (ward_id) 
        DO UPDATE SET 
            risk_score = EXCLUDED.risk_score,
            risk_level = EXCLUDED.risk_level,
            updated_at = EXCLUDED.updated_at;
    """)
    
    rows = cur.rowcount
    conn.commit()
    print(f"✅ Calculated risk scores for {rows} wards")

def main():
    """Main function to populate all sample data"""
    print("🚀 Starting database population...\n")
    
    try:
        conn = get_db_connection()
        
        # Populate tables in order
        populate_wards(conn)
        populate_rainfall(conn)
        populate_drainage(conn)
        populate_flood_events(conn)
        calculate_initial_risk_scores(conn)
        
        conn.close()
        
        print("\n✅ Database populated successfully!")
        print("\n📈 Summary:")
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*) FROM wards")
        print(f"   Wards: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM rainfall_data")
        print(f"   Rainfall records: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM flood_events")
        print(f"   Flood events: {cur.fetchone()[0]}")
        
        cur.execute("SELECT risk_level, COUNT(*) FROM risk_scores GROUP BY risk_level")
        print("\n   Risk Distribution:")
        for row in cur.fetchall():
            print(f"   - {row[0]}: {row[1]} wards")
        
        conn.close()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise

if __name__ == '__main__':
    main()
