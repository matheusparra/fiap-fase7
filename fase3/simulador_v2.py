import sqlite3
import time
import random
import uuid
from datetime import datetime
from pathlib import Path

# Caminho do banco de dados (raiz do projeto)
DB_PATH = Path(__file__).parent.parent / "farm.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def ensure_sensors(cursor, sector_id):
    """Garante que existem sensores de pH e Nutrientes para o setor."""
    sensors = {
        "ph": {"name": "Sensor pH", "unit": "pH"},
        "nutrients": {"name": "Sensor NPK", "unit": "idx"},
        "soil_moisture": {"name": "Umidade Solo", "unit": "%"}
    }
    
    sensor_ids = {}
    
    for s_type, info in sensors.items():
        # Verifica se já existe
        cursor.execute("SELECT id FROM sensors WHERE sector_id = ? AND type = ?", (sector_id, s_type))
        row = cursor.fetchone()
        
        if row:
            sensor_ids[s_type] = row[0]
        else:
            # Cria novo
            new_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT INTO sensors (id, sector_id, name, type, unit)
                VALUES (?, ?, ?, ?, ?)
            """, (new_id, sector_id, info['name'], s_type, info['unit']))
            sensor_ids[s_type] = new_id
            print(f"Criado sensor {info['name']} ({s_type})")
            
    return sensor_ids

def simulate_iot():
    if not DB_PATH.exists():
        print(f"Erro: Banco de dados não encontrado em {DB_PATH}")
        return

    conn = get_conn()
    cursor = conn.cursor()
    
    # 1. Pegar um setor de lavoura (Soja) para monitorar
    cursor.execute("SELECT id, name FROM sectors WHERE crop_type = 'Soja' LIMIT 1")
    sector = cursor.fetchone()
    
    if not sector:
        print("Nenhum setor de Soja encontrado. Rode 'python fase2/populate_agro_data.py' primeiro.")
        return
        
    sector_id, sector_name = sector
    print(f"Iniciando simulação IoT para: {sector_name}")
    
    # 2. Garantir sensores
    sensor_ids = ensure_sensors(cursor, sector_id)
    conn.commit()
    
    print("Pressione Ctrl+C para parar.")
    try:
        while True:
            timestamp = datetime.now().isoformat()
            
            # Gerar valores
            val_moisture = random.uniform(30, 60) # %
            val_ph = random.uniform(5.5, 7.0)
            val_nutrients = random.uniform(0.8, 1.2) # Índice ideal ~1.0
            
            # Inserir leituras
            cursor.execute("INSERT INTO sensor_readings (sensor_id, value, recorded_at) VALUES (?, ?, ?)",
                          (sensor_ids['soil_moisture'], val_moisture, timestamp))
            
            cursor.execute("INSERT INTO sensor_readings (sensor_id, value, recorded_at) VALUES (?, ?, ?)",
                          (sensor_ids['ph'], val_ph, timestamp))
            
            cursor.execute("INSERT INTO sensor_readings (sensor_id, value, recorded_at) VALUES (?, ?, ?)",
                          (sensor_ids['nutrients'], val_nutrients, timestamp))
            
            conn.commit()
            print(f"[{timestamp}] Umidade: {val_moisture:.1f}% | pH: {val_ph:.1f} | NPK: {val_nutrients:.2f}")
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\nSimulação parada.")
    finally:
        conn.close()

if __name__ == "__main__":
    simulate_iot()
