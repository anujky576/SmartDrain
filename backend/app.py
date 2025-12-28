from flask import Flask, jsonify, request
from flask_cors import CORS
from db import get_db_connection
from psycopg.rows import dict_row
import json
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# ====================
# WARDS ENDPOINTS
# ====================

@app.route('/api/wards', methods=['GET'])
def get_wards():
    """Get all wards with GeoJSON geometry"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(row_factory=dict_row)
        
        cur.execute("""
            SELECT 
                w.ward_id, 
                w.ward_name, 
                w.zone_name,
                w.elevation,
                ST_AsGeoJSON(w.geom) as geometry,
                COALESCE(r.risk_score, 0) as risk_score,
                COALESCE(r.risk_level, 'LOW') as risk_level
            FROM wards w
            LEFT JOIN risk_scores r ON w.ward_id = r.ward_id
            ORDER BY w.ward_name;
        """)
        
        wards = cur.fetchall()
        
        # Convert to GeoJSON format
        features = []
        for ward in wards:
            feature = {
                "type": "Feature",
                "id": ward['ward_id'],
                "properties": {
                    "ward_id": ward['ward_id'],
                    "ward_name": ward['ward_name'],
                    "zone_name": ward['zone_name'],
                    "elevation": ward['elevation'],
                    "risk_score": float(ward['risk_score']),
                    "risk_level": ward['risk_level']
                },
                "geometry": json.loads(ward['geometry'])
            }
            features.append(feature)
        
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        cur.close()
        conn.close()
        
        return jsonify(geojson)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/ward/<int:ward_id>', methods=['GET'])
def get_ward_details(ward_id):
    """Get detailed information for a specific ward"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(row_factory=dict_row)
        
        # Get ward basic info
        cur.execute("""
            SELECT w.*, r.risk_score, r.risk_level, r.updated_at,
                   d.drain_length_km, d.drain_condition_score
            FROM wards w
            LEFT JOIN risk_scores r ON w.ward_id = r.ward_id
            LEFT JOIN drainage_info d ON w.ward_id = d.ward_id
            WHERE w.ward_id = %s;
        """, (ward_id,))
        
        ward = cur.fetchone()
        if not ward:
            return jsonify({"error": "Ward not found"}), 404
        
        # Get recent rainfall data (last 30 days)
        cur.execute("""
            SELECT date, rainfall_mm
            FROM rainfall_data
            WHERE ward_id = %s AND date >= NOW() - INTERVAL '30 days'
            ORDER BY date DESC;
        """, (ward_id,))
        
        rainfall = cur.fetchall()
        
        # Get flood events
        cur.execute("""
            SELECT event_date, severity
            FROM flood_events
            WHERE ward_id = %s
            ORDER BY event_date DESC
            LIMIT 10;
        """, (ward_id,))
        
        flood_events = cur.fetchall()
        
        # Get predictions
        cur.execute("""
            SELECT prediction_date, probability, predicted_risk
            FROM predictions
            WHERE ward_id = %s
            ORDER BY prediction_date DESC
            LIMIT 7;
        """, (ward_id,))
        
        predictions = cur.fetchall()
        
        cur.close()
        conn.close()
        
        result = {
            "ward": dict(ward),
            "rainfall": [dict(r) for r in rainfall],
            "flood_events": [dict(f) for f in flood_events],
            "predictions": [dict(p) for p in predictions]
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ====================
# RISK ENDPOINTS
# ====================

@app.route('/api/risk', methods=['GET'])
def get_risk_scores():
    """Get risk scores for all wards"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(row_factory=dict_row)
        
        cur.execute("""
            SELECT 
                w.ward_id,
                w.ward_name, 
                w.zone_name,
                COALESCE(r.risk_score, 0) as risk_score, 
                COALESCE(r.risk_level, 'LOW') as risk_level,
                r.updated_at
            FROM wards w
            LEFT JOIN risk_scores r ON w.ward_id = r.ward_id
            ORDER BY r.risk_score DESC NULLS LAST;
        """)
        
        risks = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify([dict(r) for r in risks])
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/risk/high', methods=['GET'])
def get_high_risk_wards():
    """Get wards with HIGH risk level"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(row_factory=dict_row)
        
        cur.execute("""
            SELECT 
                w.ward_id,
                w.ward_name, 
                w.zone_name,
                r.risk_score, 
                r.risk_level,
                d.drain_condition_score
            FROM wards w
            JOIN risk_scores r ON w.ward_id = r.ward_id
            LEFT JOIN drainage_info d ON w.ward_id = d.ward_id
            WHERE r.risk_level = 'HIGH'
            ORDER BY r.risk_score DESC;
        """)
        
        high_risk = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify([dict(r) for r in high_risk])
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ====================
# PREDICTION ENDPOINTS
# ====================

@app.route('/api/predict', methods=['POST'])
def run_predictions():
    """Trigger ML predictions for all wards"""
    try:
        from ml.model import predict_all_wards
        
        results = predict_all_wards()
        
        return jsonify({
            "message": "Predictions updated successfully",
            "wards_processed": results['count'],
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    """Get latest predictions for all wards"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(row_factory=dict_row)
        
        cur.execute("""
            SELECT DISTINCT ON (p.ward_id)
                w.ward_name,
                w.zone_name,
                p.prediction_date,
                p.probability,
                p.predicted_risk
            FROM predictions p
            JOIN wards w ON p.ward_id = w.ward_id
            ORDER BY p.ward_id, p.prediction_date DESC;
        """)
        
        predictions = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify([dict(p) for p in predictions])
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ====================
# STATISTICS ENDPOINTS
# ====================

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get overall statistics for dashboard"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(row_factory=dict_row)
        
        # Count wards by risk level
        cur.execute("""
            SELECT 
                COALESCE(risk_level, 'LOW') as risk_level,
                COUNT(*) as count
            FROM wards w
            LEFT JOIN risk_scores r ON w.ward_id = r.ward_id
            GROUP BY risk_level;
        """)
        
        risk_distribution = cur.fetchall()
        
        # Total flood events this year
        cur.execute("""
            SELECT COUNT(*) as total_events
            FROM flood_events
            WHERE event_date >= DATE_TRUNC('year', CURRENT_DATE);
        """)
        
        events = cur.fetchone()
        
        # Average rainfall last 7 days
        cur.execute("""
            SELECT AVG(rainfall_mm) as avg_rainfall
            FROM rainfall_data
            WHERE date >= CURRENT_DATE - INTERVAL '7 days';
        """)
        
        rainfall = cur.fetchone()
        
        cur.close()
        conn.close()
        
        return jsonify({
            "risk_distribution": [dict(r) for r in risk_distribution],
            "total_events_this_year": events['total_events'] if events else 0,
            "avg_rainfall_7days": float(rainfall['avg_rainfall']) if rainfall['avg_rainfall'] else 0
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ====================
# HEALTH CHECK
# ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    })


if __name__ == '__main__':
    app.run(debug=True, port=5001, host='127.0.0.1')
