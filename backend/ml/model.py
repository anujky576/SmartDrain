import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from datetime import datetime, timedelta
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_db_connection

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'flood_model.pkl')

def prepare_training_data():
    """
    Prepare training data from database
    Features: rain_3d, rain_7d, drain_score, past_floods, elevation
    Target: flooded (0 or 1)
    """
    conn = get_db_connection()
    
    # Query to prepare features
    query = """
    WITH ward_features AS (
        SELECT 
            w.ward_id,
            w.ward_name,
            w.elevation,
            COALESCE(d.drain_condition_score, 3) as drain_score,
            COALESCE(d.drain_length_km, 5) as drain_length
        FROM wards w
        LEFT JOIN drainage_info d ON w.ward_id = d.ward_id
    ),
    flood_counts AS (
        SELECT 
            ward_id,
            COUNT(*) as past_floods,
            MAX(event_date) as last_flood
        FROM flood_events
        GROUP BY ward_id
    )
    SELECT 
        wf.ward_id,
        wf.ward_name,
        wf.elevation,
        wf.drain_score,
        wf.drain_length,
        COALESCE(fc.past_floods, 0) as past_floods,
        CASE 
            WHEN fc.last_flood IS NOT NULL AND fc.last_flood >= CURRENT_DATE - INTERVAL '365 days' 
            THEN 1 
            ELSE 0 
        END as flooded
    FROM ward_features wf
    LEFT JOIN flood_counts fc ON wf.ward_id = fc.ward_id;
    """
    
    df = pd.read_sql_query(query, conn)
    
    # Add rainfall features (simulated for now - you'll replace with actual data)
    # In production, calculate actual 3-day and 7-day rainfall
    np.random.seed(42)
    df['rain_3d'] = np.random.uniform(50, 200, len(df))
    df['rain_7d'] = np.random.uniform(100, 400, len(df))
    
    conn.close()
    
    return df

def train_model(df=None):
    """
    Train Random Forest model for flood prediction
    """
    if df is None:
        print("📊 Preparing training data...")
        df = prepare_training_data()
    
    print(f"Dataset size: {len(df)} wards")
    print(f"Flooded wards: {df['flooded'].sum()}")
    
    # Features
    feature_columns = ['rain_3d', 'rain_7d', 'drain_score', 'past_floods', 'elevation', 'drain_length']
    X = df[feature_columns]
    y = df['flooded']
    
    # Handle missing values
    X = X.fillna(X.mean())
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y if y.sum() > 1 else None
    )
    
    # Train model
    print("🤖 Training Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight='balanced'  # Handle imbalanced data
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Model Training Complete!")
    print(f"Accuracy: {accuracy:.2%}")
    print("\n📈 Classification Report:")
    
    # Handle case where test set might have only one class
    try:
        unique_classes = sorted(np.unique(np.concatenate([y_test, y_pred])))
        if len(unique_classes) == 2:
            print(classification_report(y_test, y_pred, target_names=['No Flood', 'Flood']))
        else:
            print(classification_report(y_test, y_pred, labels=[0, 1], target_names=['No Flood', 'Flood'], zero_division=0))
    except Exception as e:
        print(f"Note: Classification report skipped due to small dataset size")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n🔍 Feature Importance:")
    print(feature_importance.to_string(index=False))
    
    # Save model
    joblib.dump(model, MODEL_PATH)
    print(f"\n💾 Model saved to: {MODEL_PATH}")
    
    return model

def predict_ward_risk(ward_data):
    """
    Predict flood risk for a single ward
    
    Args:
        ward_data: dict with keys [rain_3d, rain_7d, drain_score, past_floods, elevation, drain_length]
    
    Returns:
        tuple: (probability, risk_level)
    """
    if not os.path.exists(MODEL_PATH):
        print("⚠️  Model not found. Training new model...")
        train_model()
    
    model = joblib.load(MODEL_PATH)
    
    # Prepare features in correct order
    features = [[
        ward_data['rain_3d'],
        ward_data['rain_7d'],
        ward_data['drain_score'],
        ward_data['past_floods'],
        ward_data['elevation'],
        ward_data['drain_length']
    ]]
    
    # Predict probability
    proba = model.predict_proba(features)[0]
    
    # Handle case where model only has one class
    if len(proba) == 1:
        # If model only knows one class, use that probability
        probability = proba[0] if model.classes_[0] == 1 else 1 - proba[0]
    else:
        # Normal case with two classes
        probability = proba[1]  # Probability of flood
    
    # Determine risk level
    if probability > 0.6:
        risk_level = "HIGH"
    elif probability > 0.3:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"
    
    return probability, risk_level

def predict_all_wards():
    """
    Run predictions for all wards and update database
    """
    print("🔮 Running predictions for all wards...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Fetch ward data
    query = """
    SELECT 
        w.ward_id,
        w.elevation,
        COALESCE(d.drain_condition_score, 3) as drain_score,
        COALESCE(d.drain_length_km, 5) as drain_length,
        COALESCE(
            (SELECT COUNT(*) FROM flood_events WHERE ward_id = w.ward_id),
            0
        ) as past_floods
    FROM wards w
    LEFT JOIN drainage_info d ON w.ward_id = d.ward_id;
    """
    
    df = pd.read_sql_query(query, conn)
    
    # Add rainfall features (replace with actual rainfall calculations)
    np.random.seed(int(datetime.now().timestamp()))
    df['rain_3d'] = np.random.uniform(50, 200, len(df))
    df['rain_7d'] = np.random.uniform(100, 400, len(df))
    
    prediction_date = datetime.now().date()
    predictions_made = 0
    
    for _, row in df.iterrows():
        ward_data = {
            'rain_3d': row['rain_3d'],
            'rain_7d': row['rain_7d'],
            'drain_score': row['drain_score'],
            'past_floods': row['past_floods'],
            'elevation': row['elevation'],
            'drain_length': row['drain_length']
        }
        
        probability, risk_level = predict_ward_risk(ward_data)
        
        # Insert prediction
        cur.execute("""
            INSERT INTO predictions (ward_id, prediction_date, probability, predicted_risk)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT DO NOTHING;
        """, (row['ward_id'], prediction_date, float(probability), risk_level))
        
        predictions_made += 1
    
    conn.commit()
    cur.close()
    conn.close()
    
    print(f"✅ Predictions completed for {predictions_made} wards")
    
    return {'count': predictions_made, 'date': prediction_date.isoformat()}

def calculate_risk_scores():
    """
    Calculate and update risk scores for all wards based on multiple factors
    """
    print("📊 Calculating risk scores...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Calculate risk score using the formula
    cur.execute("""
        WITH ward_metrics AS (
            SELECT 
                w.ward_id,
                -- Rainfall intensity (last 7 days average)
                COALESCE(
                    (SELECT AVG(rainfall_mm) 
                     FROM rainfall_data 
                     WHERE ward_id = w.ward_id 
                     AND date >= CURRENT_DATE - INTERVAL '7 days'),
                    50
                ) as avg_rainfall,
                -- Past flood events (last 2 years)
                COALESCE(
                    (SELECT COUNT(*) 
                     FROM flood_events 
                     WHERE ward_id = w.ward_id 
                     AND event_date >= CURRENT_DATE - INTERVAL '730 days'),
                    0
                ) as flood_count,
                -- Drainage density
                COALESCE(d.drain_condition_score, 3) as drain_score,
                -- Elevation (normalized)
                COALESCE(w.elevation, 250) as elevation
            FROM wards w
            LEFT JOIN drainage_info d ON w.ward_id = d.ward_id
        )
        INSERT INTO risk_scores (ward_id, risk_score, risk_level, updated_at)
        SELECT 
            ward_id,
            -- Risk Score Formula (weighted sum to 100)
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
    
    rows_updated = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    
    print(f"✅ Risk scores updated for {rows_updated} wards")
    return rows_updated

if __name__ == '__main__':
    print("🚀 Delhi Flood Prediction ML Module\n")
    
    # Train model
    train_model()
    
    # Calculate risk scores
    calculate_risk_scores()
    
    # Run predictions
    predict_all_wards()
