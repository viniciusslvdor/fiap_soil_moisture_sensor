import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

class DataGenerator:
    def __init__(self, db_path: str = "data/farmtech.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.soja_params = {
            'moisture_ideal': 65,
            'moisture_std': 10,
            'ph_ideal': 6.0,
            'ph_std': 0.5,
            'temp_ideal': 25,
            'temp_std': 4,
            'n_ideal': 40,
            'p_ideal': 30,
            'k_ideal': 50,
            'yield_base': 3000,
        }
        
        self.arroz_params = {
            'moisture_ideal': 75,
            'moisture_std': 8,
            'ph_ideal': 6.5,
            'ph_std': 0.4,
            'temp_ideal': 28,
            'temp_std': 3,
            'n_ideal': 45,
            'p_ideal': 35,
            'k_ideal': 55,
            'yield_base': 4000,
        }
    
    def init_database(self):
        """Inicializa o banco de dados"""
        schema_path = Path(__file__).parent / "schema.sql"
        
        with sqlite3.connect(self.db_path) as conn:
            with open(schema_path, 'r', encoding='utf-8') as f:
                conn.executescript(f.read())
        
        print(f"✓ Banco de dados inicializado: {self.db_path}")
    
    def generate_sensor_readings(self, days: int = 90, readings_per_day: int = 24):
        """
        Gera leituras fictícias de sensores
        
        Args:
            days: Número de dias de dados históricos
            readings_per_day: Leituras por dia (padrão: 24 = 1 por hora)
        """
        start_date = datetime.now() - timedelta(days=days)
        
        readings = []
        
        for day in range(days):
            crop_type = "Soja" if (day // 30) % 2 == 0 else "Arroz"
            params = self.soja_params if crop_type == "Soja" else self.arroz_params
            
            for hour in range(readings_per_day):
                timestamp = start_date + timedelta(days=day, hours=hour)
                
                hour_factor = np.sin((hour / 24) * 2 * np.pi)
                
                moisture = np.clip(
                    params['moisture_ideal'] - (hour_factor * 15) + 
                    random.gauss(0, params['moisture_std']),
                    20, 95
                )
                
                temperature = np.clip(
                    params['temp_ideal'] + (hour_factor * 8) + 
                    random.gauss(0, params['temp_std']),
                    10, 40
                )
                
                ph = np.clip(
                    random.gauss(params['ph_ideal'], params['ph_std']),
                    4.5, 8.0
                )
                
                degradation = day / days
                n_level = max(10, params['n_ideal'] * (1 - degradation * 0.3) + 
                             random.gauss(0, 5))
                p_level = max(10, params['p_ideal'] * (1 - degradation * 0.3) + 
                             random.gauss(0, 4))
                k_level = max(10, params['k_ideal'] * (1 - degradation * 0.3) + 
                             random.gauss(0, 6))
                
                rainfall = 0
                if random.random() < 0.15:
                    rainfall = random.uniform(0, 30)
                
                irrigation_threshold = params['moisture_ideal'] - 20
                irrigation_applied = moisture < irrigation_threshold and rainfall < 5
                
                water_volume = 0
                if irrigation_applied:
                    deficit = irrigation_threshold - moisture
                    water_volume = deficit * 100 + random.uniform(0, 500)
                
                readings.append((
                    timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    round(moisture, 2),
                    round(ph, 2),
                    round(temperature, 2),
                    round(n_level, 2),
                    round(p_level, 2),
                    round(k_level, 2),
                    round(rainfall, 2),
                    crop_type,
                    irrigation_applied,
                    round(water_volume, 2)
                ))
        
        with sqlite3.connect(self.db_path) as conn:
            conn.executemany("""
                INSERT INTO sensor_readings (
                    timestamp, moisture_level, ph_level, temperature,
                    n_level, p_level, k_level, rainfall_mm,
                    crop_type, irrigation_applied, water_volume_ml
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, readings)
        
        print(f"✓ {len(readings)} leituras inseridas com sucesso!")
    
    def generate_crop_yield(self):
        """
        Gera dados de rendimento baseados nas leituras dos sensores
        """
        with sqlite3.connect(self.db_path) as conn:
            query = """
                SELECT 
                    DATE(timestamp) as date,
                    crop_type,
                    AVG(moisture_level) as avg_moisture,
                    AVG(ph_level) as avg_ph,
                    AVG(temperature) as avg_temperature,
                    AVG(n_level) as avg_n,
                    AVG(p_level) as avg_p,
                    AVG(k_level) as avg_k,
                    SUM(water_volume_ml) / 1000.0 as total_water_liters,
                    SUM(rainfall_mm) as total_rainfall
                FROM sensor_readings
                GROUP BY DATE(timestamp), crop_type
            """
            
            cursor = conn.execute(query)
            daily_data = cursor.fetchall()
            
            yields = []
            
            for row in daily_data:
                date, crop_type, avg_moisture, avg_ph, avg_temp, \
                avg_n, avg_p, avg_k, total_water, total_rainfall = row
                
                params = self.soja_params if crop_type == "Soja" else self.arroz_params
                
                yield_base = params['yield_base']
                
                moisture_factor = 1 - abs(avg_moisture - params['moisture_ideal']) / 100
                ph_factor = 1 - abs(avg_ph - params['ph_ideal']) / 5
                temp_factor = 1 - abs(avg_temp - params['temp_ideal']) / 30
                n_factor = min(avg_n / params['n_ideal'], 1.0)
                p_factor = min(avg_p / params['p_ideal'], 1.0)
                k_factor = min(avg_k / params['k_ideal'], 1.0)
                
                yield_kg_ha = yield_base * moisture_factor * ph_factor * temp_factor * \
                              n_factor * p_factor * k_factor * random.uniform(0.9, 1.1)
                
                yields.append((
                    date,
                    crop_type,
                    round(yield_kg_ha, 2),
                    round(total_water, 2),
                    round(avg_moisture, 2),
                    round(avg_ph, 2),
                    round(avg_temp, 2),
                    round(avg_n, 2),
                    round(avg_p, 2),
                    round(avg_k, 2),
                    round(total_rainfall, 2)
                ))
            
            conn.executemany("""
                INSERT INTO crop_yield (
                    date, crop_type, yield_kg_per_ha, total_water_used,
                    avg_moisture, avg_ph, avg_temperature,
                    avg_n, avg_p, avg_k, total_rainfall
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, yields)
        
        print(f"✓ {len(yields)} registros de rendimento inseridos!")
    
    def show_statistics(self):
        """Exibe estatísticas dos dados gerados"""
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT crop_type, COUNT(*) as count
                FROM sensor_readings
                GROUP BY crop_type
            """)
            
            print("\nLeituras por Cultura:")
            for row in cursor.fetchall():
                print(f"  {row[0]}: {row[1]:,} leituras")
            
            cursor = conn.execute("""
                SELECT 
                    crop_type,
                    AVG(yield_kg_per_ha) as avg_yield,
                    MIN(yield_kg_per_ha) as min_yield,
                    MAX(yield_kg_per_ha) as max_yield
                FROM crop_yield
                GROUP BY crop_type
            """)
            
            print("\nRendimento das Culturas:")
            for row in cursor.fetchall():
                print(f"  {row[0]}:")
                print(f"    Média: {row[1]:,.2f}")
                print(f"    Mín:   {row[2]:,.2f}")
                print(f"    Máx:   {row[3]:,.2f}")
            
            cursor = conn.execute("""
                SELECT 
                    crop_type,
                    COUNT(CASE WHEN irrigation_applied = 1 THEN 1 END) as irrigation_count,
                    SUM(water_volume_ml) / 1000.0 as total_water_liters
                FROM sensor_readings
                GROUP BY crop_type
            """)
            
            for row in cursor.fetchall():
                print(f"  {row[0]}:")
                print(f"    Vezes irrigado: {row[1]:,}")
                print(f"    Água total: {row[2]:,.2f} litros")

def main():
    print("="*80)
    print("FARMTECH SOLUTIONS - Gerador de Dados Fictícios")
    print("="*80)
    
    generator = DataGenerator()
    
    generator.init_database()
    
    generator.generate_sensor_readings(days=90, readings_per_day=24)
    
    generator.generate_crop_yield()
    
    generator.show_statistics()
    
    print("Dados fictícios gerados com sucesso!")
    print(f"Banco de dados: data/farmtech.db")

if __name__ == "__main__":
    main()