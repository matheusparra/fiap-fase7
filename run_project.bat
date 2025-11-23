@echo off
echo ==========================================
echo      FARMTECH - FASE 7 CONSOLIDATION
echo ==========================================
echo.
echo 1. Configurando Banco de Dados...
python fase2/setup_agro_db.py
python fase2/populate_agro_data.py
echo.
echo 2. Iniciando Simulador IoT (Em segundo plano)...
start "Simulador IoT" python fase3/simulador_v2.py
echo.
echo 3. Iniciando Dashboard...
streamlit run dashboard.py
pause
