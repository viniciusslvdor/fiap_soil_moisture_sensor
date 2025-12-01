import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from pathlib import Path

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

st.title("📊 Dashboard - Monitoramento em Tempo Real")
st.markdown("---")

@st.cache_data(ttl=60)
def load_data():
    project_root = Path(__file__).parent.parent.parent.parent
    db_path = project_root / 'data' / 'farmtech.db'
    
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 1000", conn)
    conn.close()
    
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

with st.spinner("Carregando dados..."):
    df = load_data()

st.sidebar.markdown("## 🔍 Filtros")

crop_options = ['Todas'] + list(df['crop_type'].unique())
selected_crop = st.sidebar.selectbox("Tipo de Cultura", crop_options)

period = st.sidebar.selectbox(
    "Período",
    ["Última Hora", "Últimas 6 Horas", "Último Dia", "Última Semana", "Tudo"]
)

df_filtered = df.copy()

if selected_crop != 'Todas':
    df_filtered = df_filtered[df_filtered['crop_type'] == selected_crop]

now = df['timestamp'].max()
if period == "Última Hora":
    df_filtered = df_filtered[df_filtered['timestamp'] >= now - timedelta(hours=1)]
elif period == "Últimas 6 Horas":
    df_filtered = df_filtered[df_filtered['timestamp'] >= now - timedelta(hours=6)]
elif period == "Último Dia":
    df_filtered = df_filtered[df_filtered['timestamp'] >= now - timedelta(days=1)]
elif period == "Última Semana":
    df_filtered = df_filtered[df_filtered['timestamp'] >= now - timedelta(weeks=1)]

st.sidebar.markdown(f"**{len(df_filtered)}** registros filtrados")

st.markdown("### 📈 Métricas Atuais")

latest = df_filtered.iloc[0] if len(df_filtered) > 0 else None

if latest is not None:
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "💧 Umidade",
            f"{latest['moisture_level']:.1f}%",
            delta=None
        )
    
    with col2:
        st.metric(
            "🧪 pH",
            f"{latest['ph_level']:.1f}",
            delta=None
        )
    
    with col3:
        st.metric(
            "🌡️ Temperatura",
            f"{latest['temperature']:.1f}°C",
            delta=None
        )
    
    with col4:
        irrigation_count = df_filtered['irrigation_applied'].sum()
        st.metric(
            "💦 Irrigações",
            f"{irrigation_count}",
            delta=None
        )
    
    with col5:
        total_water = df_filtered['water_volume_ml'].sum()
        st.metric(
            "🚿 Água Total",
            f"{total_water:.0f} ml",
            delta=None
        )

st.markdown("---")

st.markdown("### 📊 Gráficos Temporais")

tab1, tab2, tab3, tab4 = st.tabs(["💧 Umidade e Irrigação", "🧪 pH e Temperatura", "🌱 Nutrientes (NPK)", "📋 Tabela de Dados"])

with tab1:
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df_filtered['timestamp'],
        y=df_filtered['moisture_level'],
        name='Umidade (%)',
        line=dict(color='#2196F3', width=2)
    ))
    
    irrigations = df_filtered[df_filtered['irrigation_applied'] == 1]
    fig.add_trace(go.Scatter(
        x=irrigations['timestamp'],
        y=irrigations['moisture_level'],
        mode='markers',
        name='Irrigação',
        marker=dict(color='#4CAF50', size=10, symbol='circle')
    ))
    
    fig.add_hrect(y0=60, y1=80, fillcolor='green', opacity=0.1, line_width=0, annotation_text="Zona Ideal")
    
    fig.update_layout(
        title="Umidade do Solo e Eventos de Irrigação",
        xaxis_title="Data/Hora",
        yaxis_title="Umidade (%)",
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df_filtered['timestamp'],
        y=df_filtered['ph_level'],
        name='pH',
        yaxis='y',
        line=dict(color='#FF9800', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=df_filtered['timestamp'],
        y=df_filtered['temperature'],
        name='Temperatura (°C)',
        yaxis='y2',
        line=dict(color='#F44336', width=2)
    ))
    
    fig.update_layout(
        title="pH e Temperatura do Solo",
        xaxis_title="Data/Hora",
        yaxis=dict(title="pH", side='left'),
        yaxis2=dict(title="Temperatura (°C)", overlaying='y', side='right'),
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df_filtered['timestamp'],
        y=df_filtered['n_level'],
        name='Nitrogênio (N)',
        line=dict(color='#8BC34A', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=df_filtered['timestamp'],
        y=df_filtered['p_level'],
        name='Fósforo (P)',
        line=dict(color='#FF5722', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=df_filtered['timestamp'],
        y=df_filtered['k_level'],
        name='Potássio (K)',
        line=dict(color='#9C27B0', width=2)
    ))
    
    fig.update_layout(
        title="Níveis de Nutrientes NPK",
        xaxis_title="Data/Hora",
        yaxis_title="Concentração (mg/kg)",
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.dataframe(
        df_filtered[[
            'timestamp', 'crop_type', 'moisture_level', 'ph_level', 
            'temperature', 'n_level', 'p_level', 'k_level',
            'irrigation_applied', 'water_volume_ml'
        ]].sort_values('timestamp', ascending=False),
        use_container_width=True,
        height=400
    )
    
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name=f"farmtech_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

st.markdown("---")
st.markdown("### 📊 Estatísticas do Período")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Médias")
    stats_df = pd.DataFrame({
        'Métrica': ['Umidade (%)', 'pH', 'Temperatura (°C)', 'N (mg/kg)', 'P (mg/kg)', 'K (mg/kg)'],
        'Média': [
            df_filtered['moisture_level'].mean(),
            df_filtered['ph_level'].mean(),
            df_filtered['temperature'].mean(),
            df_filtered['n_level'].mean(),
            df_filtered['p_level'].mean(),
            df_filtered['k_level'].mean()
        ]
    })
    st.dataframe(stats_df, use_container_width=True, hide_index=True)

with col2:
    st.markdown("#### Distribuição por Cultura")
    if selected_crop == 'Todas':
        crop_stats = df_filtered.groupby('crop_type').agg({
            'moisture_level': 'mean',
            'irrigation_applied': 'sum',
            'water_volume_ml': 'sum'
        }).round(2)
        crop_stats.columns = ['Umidade Média (%)', 'Total Irrigações', 'Água Total (ml)']
        st.dataframe(crop_stats, use_container_width=True)
    else:
        st.info(f"Mostrando apenas dados de: **{selected_crop}**")

st.markdown("---")
if st.button("🔄 Atualizar Dados", use_container_width=True):
    st.cache_data.clear()
    st.rerun()