-- Delhi Flood Monitoring Database Schema
-- PostgreSQL + PostGIS

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- ============================================
-- TABLE: wards
-- Stores Delhi ward/zone geographic data
-- ============================================
CREATE TABLE IF NOT EXISTS wards (
    ward_id SERIAL PRIMARY KEY,
    ward_name VARCHAR(100) NOT NULL,
    zone_name VARCHAR(100),
    geom GEOMETRY(POLYGON, 4326),  -- WGS84 coordinate system
    elevation FLOAT,  -- meters above sea level
    population INTEGER,
    area_sq_km FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_wards_geom ON wards USING GIST(geom);
CREATE INDEX idx_wards_name ON wards(ward_name);

-- ============================================
-- TABLE: rainfall_data
-- Daily rainfall measurements per ward
-- ============================================
CREATE TABLE IF NOT EXISTS rainfall_data (
    id SERIAL PRIMARY KEY,
    ward_id INT NOT NULL REFERENCES wards(ward_id) ON DELETE CASCADE,
    date DATE NOT NULL,
    rainfall_mm FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ward_id, date)
);

CREATE INDEX idx_rainfall_ward_date ON rainfall_data(ward_id, date DESC);

-- ============================================
-- TABLE: drainage_info
-- Drainage infrastructure per ward
-- ============================================
CREATE TABLE IF NOT EXISTS drainage_info (
    ward_id INT PRIMARY KEY REFERENCES wards(ward_id) ON DELETE CASCADE,
    drain_length_km FLOAT,
    drain_condition_score INT CHECK (drain_condition_score BETWEEN 1 AND 5),
    -- 1: Very Poor, 2: Poor, 3: Fair, 4: Good, 5: Excellent
    last_cleaned_date DATE,
    total_drains INT,
    blocked_drains INT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLE: flood_events
-- Historical flood incidents
-- ============================================
CREATE TABLE IF NOT EXISTS flood_events (
    id SERIAL PRIMARY KEY,
    ward_id INT NOT NULL REFERENCES wards(ward_id) ON DELETE CASCADE,
    event_date DATE NOT NULL,
    severity INT CHECK (severity BETWEEN 1 AND 5),
    -- 1: Minor, 2: Low, 3: Moderate, 4: High, 5: Severe
    water_depth_cm FLOAT,
    duration_hours FLOAT,
    affected_area_sq_km FLOAT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_flood_ward_date ON flood_events(ward_id, event_date DESC);

-- ============================================
-- TABLE: risk_scores
-- Current risk assessment per ward
-- ============================================
CREATE TABLE IF NOT EXISTS risk_scores (
    ward_id INT PRIMARY KEY REFERENCES wards(ward_id) ON DELETE CASCADE,
    risk_score FLOAT NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level VARCHAR(10) CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH')),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_risk_level ON risk_scores(risk_level);

-- ============================================
-- TABLE: predictions
-- ML-based flood predictions
-- ============================================
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    ward_id INT NOT NULL REFERENCES wards(ward_id) ON DELETE CASCADE,
    prediction_date DATE NOT NULL,
    probability FLOAT CHECK (probability BETWEEN 0 AND 1),
    predicted_risk VARCHAR(10) CHECK (predicted_risk IN ('LOW', 'MEDIUM', 'HIGH')),
    confidence_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ward_id, prediction_date)
);

CREATE INDEX idx_pred_ward_date ON predictions(ward_id, prediction_date DESC);

-- ============================================
-- TABLE: complaints (Optional - for real-time data)
-- Citizen-reported water-logging complaints
-- ============================================
CREATE TABLE IF NOT EXISTS complaints (
    id SERIAL PRIMARY KEY,
    ward_id INT REFERENCES wards(ward_id),
    location GEOMETRY(POINT, 4326),
    complaint_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    severity VARCHAR(20),
    description TEXT,
    status VARCHAR(20) DEFAULT 'OPEN',
    resolved_date TIMESTAMP
);

CREATE INDEX idx_complaints_location ON complaints USING GIST(location);
CREATE INDEX idx_complaints_date ON complaints(complaint_date DESC);

-- ============================================
-- VIEWS: Useful aggregated data
-- ============================================

-- View: Ward Risk Summary
CREATE OR REPLACE VIEW ward_risk_summary AS
SELECT 
    w.ward_id,
    w.ward_name,
    w.zone_name,
    r.risk_score,
    r.risk_level,
    d.drain_condition_score,
    COUNT(DISTINCT f.id) as total_flood_events,
    AVG(rain.rainfall_mm) as avg_rainfall_30d
FROM wards w
LEFT JOIN risk_scores r ON w.ward_id = r.ward_id
LEFT JOIN drainage_info d ON w.ward_id = d.ward_id
LEFT JOIN flood_events f ON w.ward_id = f.ward_id 
    AND f.event_date >= CURRENT_DATE - INTERVAL '365 days'
LEFT JOIN rainfall_data rain ON w.ward_id = rain.ward_id
    AND rain.date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY w.ward_id, w.ward_name, w.zone_name, r.risk_score, r.risk_level, d.drain_condition_score;

-- ============================================
-- FUNCTIONS: Helper functions
-- ============================================

-- Function: Get recent rainfall for a ward
CREATE OR REPLACE FUNCTION get_recent_rainfall(
    p_ward_id INT,
    p_days INT DEFAULT 7
)
RETURNS FLOAT AS $$
DECLARE
    total_rainfall FLOAT;
BEGIN
    SELECT COALESCE(SUM(rainfall_mm), 0)
    INTO total_rainfall
    FROM rainfall_data
    WHERE ward_id = p_ward_id
    AND date >= CURRENT_DATE - p_days;
    
    RETURN total_rainfall;
END;
$$ LANGUAGE plpgsql;

-- Function: Update risk score
CREATE OR REPLACE FUNCTION update_risk_score(p_ward_id INT)
RETURNS VOID AS $$
DECLARE
    v_risk_score FLOAT;
    v_risk_level VARCHAR(10);
BEGIN
    WITH metrics AS (
        SELECT 
            COALESCE(AVG(rainfall_mm), 0) as avg_rain,
            COUNT(DISTINCT fe.id) as flood_count
        FROM rainfall_data rd
        LEFT JOIN flood_events fe ON fe.ward_id = rd.ward_id
        WHERE rd.ward_id = p_ward_id
        AND rd.date >= CURRENT_DATE - INTERVAL '30 days'
    )
    SELECT 
        (m.avg_rain * 0.4) + (m.flood_count * 0.3 * 10)
    INTO v_risk_score
    FROM metrics m;
    
    IF v_risk_score > 60 THEN
        v_risk_level := 'HIGH';
    ELSIF v_risk_score > 30 THEN
        v_risk_level := 'MEDIUM';
    ELSE
        v_risk_level := 'LOW';
    END IF;
    
    INSERT INTO risk_scores (ward_id, risk_score, risk_level, updated_at)
    VALUES (p_ward_id, v_risk_score, v_risk_level, CURRENT_TIMESTAMP)
    ON CONFLICT (ward_id) 
    DO UPDATE SET 
        risk_score = EXCLUDED.risk_score,
        risk_level = EXCLUDED.risk_level,
        updated_at = EXCLUDED.updated_at;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- TRIGGERS
-- ============================================

-- Trigger: Auto-update risk score when new data is added
CREATE OR REPLACE FUNCTION trigger_update_risk()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM update_risk_score(NEW.ward_id);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER after_rainfall_insert
    AFTER INSERT OR UPDATE ON rainfall_data
    FOR EACH ROW
    EXECUTE FUNCTION trigger_update_risk();

CREATE TRIGGER after_flood_event_insert
    AFTER INSERT ON flood_events
    FOR EACH ROW
    EXECUTE FUNCTION trigger_update_risk();

-- ============================================
-- Comments for documentation
-- ============================================
COMMENT ON TABLE wards IS 'Geographic and administrative boundaries of Delhi wards';
COMMENT ON TABLE rainfall_data IS 'Daily rainfall measurements per ward';
COMMENT ON TABLE drainage_info IS 'Drainage infrastructure condition and capacity';
COMMENT ON TABLE flood_events IS 'Historical water-logging incidents';
COMMENT ON TABLE risk_scores IS 'Current flood risk assessment scores';
COMMENT ON TABLE predictions IS 'ML-based flood predictions for future dates';
COMMENT ON COLUMN wards.geom IS 'Ward boundary polygon in WGS84 (EPSG:4326)';
COMMENT ON COLUMN drainage_info.drain_condition_score IS '1=Very Poor, 5=Excellent';
COMMENT ON COLUMN flood_events.severity IS '1=Minor, 5=Severe';
