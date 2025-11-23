import sqlite3
import os
import sys
from pathlib import Path

# Adiciona diretório pai ao path para importar send_alert
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.append(str(parent_dir))

from aws_alerts.send_alert import send_sns_alert

DB_PATH = parent_dir / "farm.db"

def check_and_alert():
    print(f"Verificando sensores no banco: {DB_PATH}")
    
    if not DB_PATH.exists():
        print("Erro: Banco de dados não encontrado.")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Consulta para pegar a última leitura de cada sensor
        # Ajustado para schema do setup_agro_db.py (usa sectors.name como location)
        query = """
        SELECT s.id, s.type, sec.name as location, r.value, r.recorded_at
        FROM sensors s
        JOIN sectors sec ON s.sector_id = sec.id
        JOIN sensor_readings r ON s.id = r.sensor_id
        WHERE r.recorded_at = (
            SELECT MAX(recorded_at) 
            FROM sensor_readings r2 
            WHERE r2.sensor_id = s.id
        )
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        alerts_sent = 0
        
        for row in rows:
            sensor_id, sensor_type, location, value, recorded_at = row
            
            alert_msg = None
            
            # Regras de Negócio (Thresholds)
            if sensor_type == 'soil_moisture' and value < 30:
                alert_msg = f"ALERTA CRÍTICO: Umidade do solo BAIXA ({value}%) no sensor {sensor_id} ({location})."
            
            elif sensor_type == 'temperature' and value > 35:
                alert_msg = f"ALERTA: Temperatura ALTA ({value}°C) no sensor {sensor_id} ({location})."
                
            elif sensor_type == 'co2_emission' and value > 1200:
                alert_msg = f"ALERTA AMBIENTAL: Emissão de CO2 ALTA ({value}kg) no sensor {sensor_id} ({location})."

            if alert_msg:
                print(f"Disparando: {alert_msg}")
                response = send_sns_alert(alert_msg, subject=f"FarmTech Alert: {sensor_type}")
                print(f"Status AWS: {response}")
                alerts_sent += 1
                
        if alerts_sent == 0:
            print("Nenhum alerta necessário. Todos os sensores dentro da normalidade.")
            
    except Exception as e:
        print(f"Erro ao verificar sensores: {e}")

if __name__ == "__main__":
    check_and_alert()