import sqlite3
from pathlib import Path
import pandas as pd

def view_data():
    db_path = Path(__file__).parent.parent.parent / "data" / "farmtech.db"
    
    if not db_path.exists():
        return
    
    with sqlite3.connect(db_path) as conn:
        df_readings = pd.read_sql_query("""
            SELECT 
                timestamp,
                crop_type as cultura,
                ROUND(moisture_level, 1) as umidade,
                ROUND(ph_level, 2) as pH,
                ROUND(temperature, 1) as temp,
                ROUND(n_level, 1) as N,
                ROUND(p_level, 1) as P,
                ROUND(k_level, 1) as K,
                irrigation_applied as irrigou
            FROM sensor_readings 
            ORDER BY timestamp DESC 
            LIMIT 10
        """, conn)
        
        print(df_readings.to_string(index=False))
        
        print("\n" + "="*80)
        print("Rendimento por Cultura")
        print("="*80 + "\n")
        
        df_yield = pd.read_sql_query("""
            SELECT 
                date as data,
                crop_type as cultura,
                ROUND(yield_kg_per_ha, 0) as 'rend_kg/ha',
                ROUND(total_water_used, 1) as 'água_L',
                ROUND(avg_moisture, 1) as 'umid_média',
                ROUND(avg_ph, 2) as 'pH_médio'
            FROM crop_yield 
            ORDER BY date DESC 
            LIMIT 7
        """, conn)
        
        print(df_yield.to_string(index=False))
        
        print("\n" + "="*80)
        print("📈 CORRELAÇÕES (Pearson)")
        print("="*80 + "\n")
        
        df_corr = pd.read_sql_query("""
            SELECT 
                moisture_level, ph_level, temperature,
                n_level, p_level, k_level
            FROM sensor_readings
        """, conn)
        
        print(df_corr.corr().round(3))

if __name__ == "__main__":
    view_data()