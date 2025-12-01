CREATE TABLE IF NOT EXISTS sensor_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    moisture_level REAL NOT NULL,        
    ph_level REAL NOT NULL,              
    temperature REAL NOT NULL,           
    n_level REAL NOT NULL,               
    p_level REAL NOT NULL,               
    k_level REAL NOT NULL,               
    rainfall_mm REAL DEFAULT 0,          
    crop_type VARCHAR(50) NOT NULL,      
    irrigation_applied BOOLEAN DEFAULT 0,
    water_volume_ml REAL DEFAULT 0       
);

CREATE TABLE IF NOT EXISTS crop_yield (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL,
    crop_type VARCHAR(50) NOT NULL,
    yield_kg_per_ha REAL NOT NULL,
    total_water_used REAL,        
    avg_moisture REAL,            
    avg_ph REAL,                  
    avg_temperature REAL,         
    avg_n REAL,                  
    avg_p REAL,                  
    avg_k REAL,                  
    total_rainfall REAL
);

CREATE INDEX IF NOT EXISTS idx_sensor_timestamp ON sensor_readings(timestamp);
CREATE INDEX IF NOT EXISTS idx_sensor_crop ON sensor_readings(crop_type);
CREATE INDEX IF NOT EXISTS idx_yield_date ON crop_yield(date);
CREATE INDEX IF NOT EXISTS idx_yield_crop ON crop_yield(crop_type);