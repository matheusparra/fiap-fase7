import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import time
import os
import sys
from pathlib import Path

# --- Configuração Inicial ---
st.set_page_config(page_title="FarmTech - Sistema Integrado", page_icon="🌾", layout="wide")

# Adiciona o diretório raiz ao path para importações
sys.path.append(str(Path(__file__).parent))

# Tenta importar módulos das fases
try:
    from fase6 import inferencia
except ImportError:
    inferencia = None

try:
    from aws_alerts import send_alert
except ImportError:
    send_alert = None

# --- Funções Auxiliares ---
def get_db_connection():
    return sqlite3.connect("farm.db")

def get_data(query):
    try:
        conn = get_db_connection()
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Erro ao acessar banco de dados: {e}")
        return pd.DataFrame()

# --- Sidebar ---
st.sidebar.title("🌾 FarmTech Integrado")
st.sidebar.markdown("Consolidação Fases 1-7")

menu = st.sidebar.radio(
    "Navegação",
    [
        "🏠 Home",
        "☁️ Fase 1: Dados & Clima",
        "🗄️ Fase 2: Banco de Dados",
        "🚜 Fase 3: IoT & Automação",
        "📊 Fase 4: Analytics (Capataz)",
        "👁️ Fase 6: Visão Computacional",
        "🚨 Fase 7: AWS Alerts"
    ]
)

# --- PÁGINAS ---

if menu == "🏠 Home":
    st.title("🌾 FarmTech - Sistema de Gestão Agrícola")
    st.markdown("""
    ### Bem-vindo ao Sistema Integrado FarmTech
    
    Este dashboard consolida todas as etapas de desenvolvimento do projeto (Fases 1 a 7), oferecendo uma visão holística da gestão da fazenda.
    
    #### 📋 Resumo das Fases:
    - **Fase 1**: Base de dados inicial e meteorologia.
    - **Fase 2**: Estruturação do Banco de Dados Relacional.
    - **Fase 3**: IoT e Automação de Irrigação.
    - **Fase 4**: Dashboard Interativo e Data Science (Agente Capataz).
    - **Fase 5**: Infraestrutura Cloud AWS (Backend).
    - **Fase 6**: Visão Computacional (Detecção de Pragas/Doenças).
    - **Fase 7**: Integração Final e Sistema de Alertas.
    
    Utilize o menu lateral para navegar entre os módulos.
    """)
    
    st.image("https://images.unsplash.com/photo-1625246333195-f8196812c850?q=80&w=2069&auto=format&fit=crop", caption="Fazenda Inteligente", use_column_width=True)

elif menu == "☁️ Fase 1: Dados & Clima":
    st.header("☁️ Fase 1: Dados Iniciais e Meteorologia")
    st.markdown("Visualização dos dados base de insumos e integração meteorológica.")
    
    # Tenta ler insumos.csv da fase 1
    csv_path = Path("fase1/insumos.csv")
    if csv_path.exists():
        st.subheader("📦 Base de Insumos")
        try:
            df_insumos = pd.read_csv(csv_path)
            st.dataframe(df_insumos)
        except Exception as e:
            st.error(f"Erro ao ler CSV: {e}")
    else:
        st.warning("Arquivo 'fase1/insumos.csv' não encontrado.")
        
    st.divider()
    st.subheader("🌦️ Dados Meteorológicos (Simulado)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Temperatura", "28°C", "+2°C")
    col2.metric("Umidade", "65%", "-5%")
    col3.metric("Previsão", "Chuva Leve", "15mm")

    st.divider()
    st.subheader("🧮 Calculadora de Insumos (Fase 1)")
    
    try:
        from fase1.calculator import calcular_area, calcular_insumos, INSUMOS
        
        c1, c2, c3 = st.columns(3)
        with c1:
            cultura_sel = st.selectbox("Cultura", list(INSUMOS.keys()))
        with c2:
            largura = st.number_input("Largura (m)", value=50.0)
        with c3:
            comprimento = st.number_input("Comprimento (m)", value=100.0)
            
        if st.button("Calcular Insumos"):
            area = calcular_area(comprimento, largura)
            res = calcular_insumos(cultura_sel, area)
            
            st.info(f"Área Total: **{area:,.2f} m²**")
            st.json(res)
            
    except ImportError:
        st.warning("Módulo 'fase1.calculator' não encontrado.")

elif menu == "🗄️ Fase 2: Banco de Dados":
    st.header("🗄️ Fase 2: Banco de Dados Relacional")
    st.markdown("Status da conexão e visualização das tabelas principais.")
    
    if os.path.exists("farm.db"):
        st.success("✅ Banco de Dados 'farm.db' conectado.")
        
        # Listar tabelas
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            conn.close()
            
            st.write("### Tabelas Existentes:")
            table_names = [t[0] for t in tables]
            selected_table = st.selectbox("Selecione uma tabela para visualizar:", table_names)
            
            if selected_table:
                df_table = get_data(f"SELECT * FROM {selected_table} LIMIT 50")
                st.dataframe(df_table)
                st.caption(f"Mostrando primeiros 50 registros de '{selected_table}'")
                
        except Exception as e:
            st.error(f"Erro ao consultar banco: {e}")
    else:
        st.error("❌ Arquivo 'farm.db' não encontrado na raiz.")

elif menu == "🚜 Fase 3: IoT & Automação":
    st.header("🚜 Fase 3: IoT e Automação Inteligente")
    st.markdown("Monitoramento de sensores e controle de atuadores (Simulação).")
    
    col1, col2 = st.columns(2)
    

    with col1:
        st.subheader("📡 Sensores em Tempo Real")
        
        # Busca dados reais do banco
        df_iot = get_data("""
            SELECT s.type, r.value, r.recorded_at
            FROM sensor_readings r
            JOIN sensors s ON r.sensor_id = s.id
            WHERE s.type IN ('soil_moisture', 'ph', 'nutrients')
            ORDER BY r.recorded_at DESC
            LIMIT 20
        """)
        
        # Valores default
        val_moist = 0
        val_ph = 0
        val_nut = 0
        
        if not df_iot.empty:
            # Pega o último de cada tipo
            for _, row in df_iot.iterrows():
                if row['type'] == 'soil_moisture' and val_moist == 0: val_moist = row['value']
                if row['type'] == 'ph' and val_ph == 0: val_ph = row['value']
                if row['type'] == 'nutrients' and val_nut == 0: val_nut = row['value']
        
        st.metric("Umidade do Solo", f"{val_moist:.1f}%", "Ideal" if val_moist > 40 else "Baixa")
        st.metric("Nível pH", f"{val_ph:.1f}", "Neutro" if 6 <= val_ph <= 7 else "Atenção")
        st.metric("Nutrientes (NPK)", f"{val_nut:.2f}", "Estável")
        
        if df_iot.empty:
            st.warning("Sem dados recentes. Execute 'python fase3/simulador_v2.py' para gerar telemetria.")
        
    with col2:
        st.subheader("⚙️ Controle de Irrigação")
        st.write("Status da Bomba: **DESLIGADA**")
        if st.button("Ativar Irrigação (Manual)"):
            with st.spinner("Ativando bomba..."):
                time.sleep(2)
            st.success("Bomba ativada com sucesso!")
            
    st.info("Os dados dos sensores são persistidos no banco de dados e alimentam a Fase 4.")

elif menu == "📊 Fase 4: Analytics (Capataz)":
    # Aqui integramos a lógica do dashboard da Fase 4
    # Para simplificar, vou replicar a parte principal de visualização
    
    st.header("📊 Fase 4: Dashboard Analítico (Capataz)")
    
    # Abas internas da Fase 4
    tab1, tab2, tab3 = st.tabs(["Visão Geral", "Análise Soja", "Gestão Carbono"])
    
    with tab1:
        st.subheader("Visão Geral da Fazenda")
        # KPIs Globais
        df_co2 = get_data("SELECT SUM(value) as total FROM sensor_readings r JOIN sensors s ON r.sensor_id = s.id WHERE s.type='co2_emission'")
        total_co2 = df_co2['total'].iloc[0] if not df_co2.empty and df_co2['total'].iloc[0] else 0
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Emissão CO2 Total", f"{total_co2:,.0f} kg")
        c2.metric("Área Monitorada", "135.000 ha")
        c3.metric("Sensores Ativos", "42")
        
        st.markdown("#### Mapa de Calor de Emissões")
        df_sector_co2 = get_data("""
            SELECT sec.name, sec.crop_type, AVG(r.value) as avg_co2
            FROM sensor_readings r
            JOIN sensors s ON r.sensor_id = s.id
            JOIN sectors sec ON s.sector_id = sec.id
            WHERE s.type = 'co2_emission'
            GROUP BY sec.name
        """)
        if not df_sector_co2.empty:
            fig = px.bar(df_sector_co2, x="name", y="avg_co2", color="crop_type", title="Emissões por Setor")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sem dados de emissões para exibir.")

    with tab2:
        st.subheader("Monitoramento de Soja (NDVI)")
        df_soy = get_data("""
            SELECT r.value, r.recorded_at
            FROM sensor_readings r
            JOIN sensors s ON r.sensor_id = s.id
            JOIN sectors sec ON s.sector_id = sec.id
            WHERE sec.crop_type = 'Soja' AND s.type = 'ndvi'
            ORDER BY r.recorded_at
        """)
        if not df_soy.empty:
            fig_soy = px.line(df_soy, x="recorded_at", y="value", title="Evolução NDVI")
            st.plotly_chart(fig_soy, use_container_width=True)
        else:
            st.warning("Dados de NDVI não encontrados.")

    with tab3:
        st.subheader("🌍 Gestão de Carbono & ESG - Fazenda Nova Piratininga")
        st.markdown("**Sistema Completo de Monitoramento de Gases de Efeito Estufa (GEE)**")
        
        # === DADOS DE CARBONO ===
        df_carbon = get_data("""
            SELECT sec.id, sec.name, sec.crop_type, sec.area_hectares,
                   SUM(r.value) as total_co2, 
                   AVG(r.value) as avg_co2_ha
            FROM sensor_readings r
            JOIN sensors s ON r.sensor_id = s.id
            JOIN sectors sec ON s.sector_id = sec.id
            WHERE s.type = 'co2_emission'
            GROUP BY sec.id, sec.name, sec.crop_type, sec.area_hectares
        """)
        
        if not df_carbon.empty:
            # === CÁLCULOS AVANÇADOS ===
            # Emissões positivas (fontes)
            emissions = df_carbon[df_carbon['total_co2'] > 0]['total_co2'].sum()
            # Sequestro (sumidouros - valores negativos)
            sequestration = abs(df_carbon[df_carbon['total_co2'] < 0]['total_co2'].sum())
            # Balanço líquido
            net_balance = emissions - sequestration
            
            # Área total
            total_area = df_carbon['area_hectares'].sum()
            
            # Intensidade de carbono (kg CO2/ha)
            carbon_intensity = net_balance / total_area if total_area > 0 else 0
            
            # Créditos de carbono potenciais (1 crédito = 1 ton CO2 sequestrado)
            carbon_credits = sequestration / 1000  # convertendo kg para toneladas
            
            # Valor financeiro estimado (R$ 80/tonelada CO2)
            cbio_price_brl = 80
            potential_revenue = carbon_credits * cbio_price_brl
            
            # === ROW 1: KPIS PRINCIPAIS ===
            kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
            
            with kpi1:
                st.metric(
                    "Emissão Bruta", 
                    f"{emissions/1000:,.1f} t",
                    f"{emissions/total_area:,.0f} kg/ha",
                    help="Total de GEE emitidos (Pecuária + Maquinário)"
                )
            
            with kpi2:
                st.metric(
                    "Sequestro (Remoção)", 
                    f"{sequestration/1000:,.1f} t",
                    f"-{sequestration/total_area:,.0f} kg/ha",
                    delta_color="inverse",
                    help="Carbono capturado (Floresta + Solo)"
                )
            
            with kpi3:
                balance_delta = "🟢 Carbono Negativo" if net_balance < 0 else "🔴 Carbono Positivo"
                st.metric(
                    "Balanço Líquido", 
                    f"{net_balance/1000:,.1f} t",
                    balance_delta,
                    delta_color="normal" if net_balance < 0 else "inverse",
                    help="Emissões - Sequestro"
                )
            
            with kpi4:
                st.metric(
                    "Créditos CBIO", 
                    f"{carbon_credits:,.0f} tCO2e",
                    f"R$ {potential_revenue:,.0f}",
                    help="Potencial de créditos de descarbonização"
                )
            
            with kpi5:
                # Eficiência de carbono (% de sequestro vs emissão)
                efficiency = (sequestration / emissions * 100) if emissions > 0 else 0
                st.metric(
                    "Eficiência ESG",
                    f"{efficiency:.0f}%",
                    "Meta: >100%",
                    delta_color="normal",
                    help="Taxa de sequestro sobre emissão"
                )
            
            st.divider()
            
            # === ROW 2: MAPA GEOLOCALIZADO + GRÁFICO ===
            col_map, col_chart = st.columns([1.2, 1])
            
            with col_map:
                st.markdown("### 🗺️ Mapa Setorial - Piratininga/GO")
                
                try:
                    import folium
                    from streamlit_folium import st_folium
                    
                    # Coordenadas da Fazenda Nova Piratininga (São Miguel do Araguaia/GO)
                    center_lat = -13.27
                    center_lon = -50.16
                    
                    # Criar mapa
                    m = folium.Map(
                        location=[center_lat, center_lon], 
                        zoom_start=11,
                        tiles="OpenStreetMap"
                    )
                    
                    # Polígonos dos setores (coordenadas simuladas mas geograficamente plausíveis)
                    sector_polygons = {
                        "Talhão Soja Norte (Piratininga)": {
                            "coords": [
                                [-13.20, -50.25], [-13.20, -50.10], 
                                [-13.28, -50.10], [-13.28, -50.25]
                            ],
                            "center": [-13.24, -50.175]
                        },
                        "Talhão Milho Safrinha": {
                            "coords": [
                                [-13.28, -50.25], [-13.28, -50.15], 
                                [-13.35, -50.15], [-13.35, -50.25]
                            ],
                            "center": [-13.315, -50.20]
                        },
                        "Pasto Rotacionado (Gado)": {
                            "coords": [
                                [-13.20, -50.10], [-13.20, -49.95], 
                                [-13.35, -49.95], [-13.35, -50.10]
                            ],
                            "center": [-13.275, -50.025]
                        },
                        "Reserva Legal Araguaia": {
                            "coords": [
                                [-13.35, -50.25], [-13.35, -50.05], 
                                [-13.45, -50.05], [-13.45, -50.25]
                            ],
                            "center": [-13.40, -50.15]
                        },
                        "Represa Principal": {
                            "coords": [
                                [-13.28, -50.15], [-13.28, -50.10], 
                                [-13.32, -50.10], [-13.32, -50.15]
                            ],
                            "center": [-13.30, -50.125]
                        }
                    }
                    
                    # Adicionar polígonos coloridos por emissão
                    for _, row in df_carbon.iterrows():
                        sector_name = row['name']
                        co2_value = row['avg_co2_ha']
                        area = row['area_hectares']
                        crop = row['crop_type']
                        
                        # Definir cor baseada em emissão
                        if co2_value < -500:  # Forte sequestro
                            color = 'darkgreen'
                        elif co2_value < 0:  # Sequestro moderado
                            color = 'green'
                        elif co2_value < 500:  # Baixa emissão
                            color = 'yellow'
                        elif co2_value < 1000:  # Emissão moderada
                            color = 'orange'
                        else:  # Alta emissão
                            color = 'red'
                        
                        if sector_name in sector_polygons:
                            poly_data = sector_polygons[sector_name]
                            
                            # Polígono
                            folium.Polygon(
                                locations=poly_data['coords'],
                                color=color,
                                fill=True,
                                fillColor=color,
                                fillOpacity=0.4,
                                weight=2,
                                popup=folium.Popup(f"""
                                    <b>{sector_name}</b><br>
                                    Cultura: {crop}<br>
                                    Área: {area:,.0f} ha<br>
                                    CO2: {co2_value:,.0f} kg/ha<br>
                                    Status: {'Sequestro' if co2_value < 0 else 'Emissão'}
                                """, max_width=250)
                            ).add_to(m)
                            
                            # Marcador no centro
                            folium.Marker(
                                location=poly_data['center'],
                                popup=sector_name,
                                icon=folium.Icon(color=color if color != 'yellow' else 'orange', icon='leaf')
                            ).add_to(m)
                    
                    # Legenda
                    legend_html = '''
                    <div style="position: fixed; 
                                bottom: 50px; right: 50px; 
                                background-color: white; 
                                border:2px solid grey; 
                                z-index:9999; 
                                font-size:12px;
                                padding: 10px">
                        <b>Legenda CO2:</b><br>
                        <span style="color: darkgreen;">█</span> Forte Sequestro (&lt;-500)<br>
                        <span style="color: green;">█</span> Sequestro Moderado<br>
                        <span style="color: orange;">█</span> Baixa Emissão<br>
                        <span style="color: red;">█</span> Alta Emissão (&gt;1000)
                    </div>
                    '''
                    m.get_root().html.add_child(folium.Element(legend_html))
                    
                    st_folium(m, width=700, height=500)
                    
                except Exception as e:
                    st.error(f"Erro ao carregar mapa: {e}")
                    st.info("Instale: `pip install folium streamlit-folium`")
            
            with col_chart:
                st.markdown("### 📊 Composição de Carbono")
                
                # Gráfico de barras horizontais
                fig_composition = px.bar(
                    df_carbon.sort_values('total_co2'),
                    y='name',
                    x='total_co2',
                    color='crop_type',
                    title="Emissões/Sequestro por Setor (kg CO2)",
                    labels={'total_co2': 'CO2 (kg)', 'name': 'Setor'},
                    color_discrete_map={
                        'Soja': '#82ca9d',
                        'Milho': '#ffc658',
                        'Pecuária': '#ff8042',
                        'Floresta': '#00C49F',
                        'Recursos Hídricos': '#00bbee'
                    }
                )
                fig_composition.update_layout(height=400)
                st.plotly_chart(fig_composition, use_container_width=True)
                
                # Adicionar tabela de detalhes
                st.markdown("**Detalhes por Setor:**")
                df_display = df_carbon[['name', 'crop_type', 'area_hectares', 'avg_co2_ha']].copy()
                df_display.columns = ['Setor', 'Cultura', 'Área (ha)', 'CO2/ha (kg)']
                st.dataframe(df_display, use_container_width=True, hide_index=True)
            
            st.divider()
            
            # === ROW 3: GRÁFICOS AVANÇADOS ===
            col_waterfall, col_intensity = st.columns(2)
            
            with col_waterfall:
                st.markdown("### 🌊 Cascata de Carbono (Waterfall)")
                
                # Preparar dados para waterfall
                waterfall_data = df_carbon.sort_values('total_co2', ascending=False).copy()
                
                measures = ['relative'] * len(waterfall_data)
                measures.append('total')
                
                x_labels = waterfall_data['name'].tolist() + ['BALANÇO FINAL']
                y_values = waterfall_data['total_co2'].tolist() + [None]
                
                fig_waterfall = go.Figure(go.Waterfall(
                    name="2025",
                    orientation="v",
                    measure=measures,
                    x=x_labels,
                    textposition="outside",
                    text=[f"{v/1000:.1f}t" if v is not None else "" for v in y_values],
                    y=y_values,
                    connector={"line": {"color": "rgb(63, 63, 63)"}},
                    increasing={"marker": {"color": "#ff6b6b"}},
                    decreasing={"marker": {"color": "#51cf66"}},
                    totals={"marker": {"color": "#339af0"}}
                ))
                
                fig_waterfall.update_layout(
                    title="Fluxo de Carbono (Toneladas)",
                    showlegend=False,
                    height=400
                )
                
                st.plotly_chart(fig_waterfall, use_container_width=True)
            
            with col_intensity:
                st.markdown("### 📈 Intensidade de Carbono")
                
                # Gráfico de pizza
                df_abs = df_carbon.copy()
                df_abs['abs_co2'] = df_abs['total_co2'].abs()
                
                fig_pie = px.pie(
                    df_abs,
                    values='abs_co2',
                    names='crop_type',
                    title="Participação Absoluta por Cultura",
                    color='crop_type',
                    color_discrete_map={
                        'Soja': '#82ca9d',
                        'Milho': '#ffc658',
                        'Pecuária': '#ff8042',
                        'Floresta': '#00C49F',
                        'Recursos Hídricos': '#00bbee'
                    }
                )
                fig_pie.update_layout(height=400)
                st.plotly_chart(fig_pie, use_container_width=True)
            
            st.divider()
            
            # === ROW 4: RECOMENDAÇÕES DE IA ===
            st.markdown("### 💡 Plano de Ação ESG (Recomendações Inteligentes)")
            
            col_rec1, col_rec2 = st.columns(2)
            
            with col_rec1:
                if net_balance > 0:
                    st.warning("⚠️ **A fazenda está emitindo mais do que sequestra.**")
                    st.markdown("""
                    **Ações Prioritárias:**
                    1. **Pecuária (Maior emissor)**:
                       - Implementar dieta com aditivos para reduzir metano entérico (-15%)
                       - Adotar sistema de pastejo rotacionado intensivo
                    2. **Solo**:
                       - Expandir Plantio Direto (já praticado na soja)
                       - Aumentar cobertura vegetal nas entressafras
                    3. **ILPF (Integração Lavoura-Pecuária-Floresta)**:
                       - Introduzir 5.000 ha de árvores nas áreas de pastagem
                       - Potencial de sequestro adicional: ~800 t CO2/ano
                    """)
                else:
                    st.success("✅ **Parabéns! A fazenda é um sumidouro de carbono.**")
                    st.markdown("""
                    **Oportunidades Comerciais:**
                    1. **Certificação Ambiental**:
                       - Emitir CBIOs (Créditos de Descarbonização)
                       - Certificação Rainforest Alliance
                    2. **Marketing Verde**:
                       - Rotular produtos como "Carbono Negativo"
                       - Premium de preço: até 20%
                    3. **Mercado de Carbono Voluntário**:
                       - Venda de créditos para corporações
                       - Potencial: R$ {potential_revenue:,.0f}/ano
                    """)
            
            with col_rec2:
                st.markdown("**📊 Metas de Curto Prazo (2026):**")
                st.metric("Meta de Redução", "-20% emissões", "vs 2025")
                st.metric("Meta de Sequestro", "+15% captura", "Expansão florestal")
                st.metric("Meta CBIO", f"{carbon_credits*1.15:,.0f} tCO2e", "+15% créditos")
                
                st.markdown("**🎯 Alinhamento com ODS (ONU):**")
                st.markdown("""
                - 🌱 **ODS 13**: Ação Contra Mudança Climática
                - 🌍 **ODS 15**: Vida Terrestre
                - 🤝 **ODS 12**: Consumo e Produção Sustentáveis
                """)
        
        else:
            st.warning("Dados de carbono insuficientes para análise completa.")
            st.info("Execute `python fase2/populate_agro_data.py` para gerar dados simulados.")

elif menu == "👁️ Fase 6: Visão Computacional":
    st.header("👁️ Fase 6: Visão Computacional")
    st.markdown("Detecção de pragas e doenças em imagens da lavoura.")
    
    uploaded_file = st.file_uploader("Carregar imagem da planta", type=["jpg", "png", "jpeg"])
    
    if uploaded_file is not None:
        st.image(uploaded_file, caption="Imagem Carregada", width=400)
        
        if st.button("Analisar Imagem"):
            if inferencia:
                # Salva temporariamente para passar para a função (se ela exigir path)
                # Mas vamos adaptar a inferencia para aceitar path ou bytes se possível
                # O script original pede Path.
                temp_path = Path(f"temp_{uploaded_file.name}")
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                with st.spinner("Processando com Rede Neural..."):
                    time.sleep(2) # Simulação de processamento
                    resultado = inferencia.classificar_imagem(temp_path)
                
                st.success("Análise Concluída!")
                st.info(f"Resultado: **{resultado}**")
                
                # Integração Fase 7: Disparar alerta se houver doença
                if "Saudável" not in resultado and send_alert:
                    with st.spinner("Detectado risco! Enviando alerta AWS..."):
                        alert_msg = f"ALERTA FITOSSANITÁRIO: {resultado} detectado na imagem {uploaded_file.name}."
                        resp = send_alert.send_sns_alert(alert_msg, subject="FarmTech Vision Alert")
                        if "Mock" in resp:
                            st.warning(f"Alerta enviado (Simulado): {resp}")
                        else:
                            st.success("Alerta enviado para o gestor!")
                
                # Limpeza
                if temp_path.exists():
                    os.remove(temp_path)
            else:
                st.error("Módulo de inferência não carregado.")
    
    st.markdown("---")
    st.markdown("**Nota:** Esta funcionalidade utiliza modelos YOLO/CNN treinados para identificar padrões visuais.")

elif menu == "🚨 Fase 7: AWS Alerts":
    st.header("🚨 Fase 7: Serviço de Alertas AWS")
    st.markdown("Integração com AWS SNS para disparo de notificações críticas.")
    
    st.write("Teste o sistema de alertas enviando uma notificação manual.")
    
    col1, col2 = st.columns(2)
    with col1:
        topic_arn = st.text_input("ARN do Tópico SNS (Opcional)", placeholder="arn:aws:sns:us-east-1:...")
        message = st.text_area("Mensagem do Alerta", "Alerta Crítico: Umidade do solo abaixo de 20% no Setor Norte!")
        
    if st.button("Enviar Alerta AWS"):
        if send_alert:
            with st.spinner("Enviando solicitação para AWS SNS..."):
                # Se não tiver ARN, o script deve usar um default ou mockar
                response = send_alert.send_sns_alert(message, topic_arn if topic_arn else None)
                
            if "Mock" in response:
                st.warning(response)
                st.caption("Para envio real, configure as credenciais AWS no .env e forneça um ARN válido.")
            else:
                st.success(f"Alerta enviado! ID: {response}")
        else:
            st.error("Módulo de alertas não encontrado.")
            
    st.divider()
    st.subheader("Automação de Monitoramento")
    st.markdown("""
    O script `aws_alerts/check_sensors.py` pode ser agendado (cronjob) para verificar periodicamente o banco de dados e disparar alertas automaticamente se os limites forem excedidos.
    """)
