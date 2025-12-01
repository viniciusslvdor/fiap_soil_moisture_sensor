import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
from datetime import timedelta

st.set_page_config(page_title="Análises", page_icon="📈", layout="wide")

st.title("Análises Avançadas")
st.markdown("Explore padrões, tendências e correlações nos seus dados agrícolas")
st.markdown("---")

@st.cache_data(ttl=300)
def load_data(limit=5000):
    """Carrega dados com limite para melhor performance"""
    project_root = Path(__file__).parent.parent.parent.parent
    db_path = project_root / 'data' / 'farmtech.db'
    
    conn = sqlite3.connect(db_path)
    
    total_count = pd.read_sql_query("SELECT COUNT(*) as count FROM sensor_readings", conn).iloc[0]['count']
    
    query = f"SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT {limit}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.day_name()
    
    numeric_cols = [
        'moisture_level', 'ph_level', 'temperature',
        'n_level', 'p_level', 'k_level',
        'rainfall_mm', 'water_volume_ml', 'irrigation_applied'
    ]
    
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    df = df.dropna(subset=numeric_cols)
    
    return df, total_count

with st.spinner("🔄 Carregando dados..."):
    df, total_records = load_data(limit=5000)

if len(df) == 0:
    st.error("❌ Nenhum dado encontrado no banco de dados!")
    st.stop()

st.sidebar.info(f"📊 **{len(df):,}** de **{total_records:,}** registros carregados")

st.sidebar.markdown("## 🔍 Filtros de Análise")

st.sidebar.markdown("### 📅 Período")
date_range = st.sidebar.radio(
    "Selecione o período",
    ["Últimas 24 horas", "Última semana", "Último mês", "Tudo"]
)

now = df['timestamp'].max()
if date_range == "Últimas 24 horas":
    df = df[df['timestamp'] >= now - timedelta(days=1)]
elif date_range == "Última semana":
    df = df[df['timestamp'] >= now - timedelta(weeks=1)]
elif date_range == "Último mês":
    df = df[df['timestamp'] >= now - timedelta(days=30)]

st.sidebar.success(f"✅ {len(df):,} registros após filtro de data")

analysis_type = st.sidebar.selectbox(
    "Tipo de Análise",
    ["📊 Visão Geral", "🔥 Heatmaps", "📉 Correlações", "⏰ Padrões Temporais", "🌾 Comparação de Culturas"]
)

crop_filter = st.sidebar.multiselect(
    "Filtrar Culturas",
    options=df['crop_type'].unique().tolist(),
    default=df['crop_type'].unique().tolist()
)

df_filtered = df[df['crop_type'].isin(crop_filter)]

if len(df_filtered) == 0:
    st.warning("⚠️ Nenhum dado encontrado com os filtros selecionados!")
    st.stop()

st.sidebar.markdown(f"**{len(df_filtered):,}** registros selecionados")

if analysis_type == "📊 Visão Geral":
    st.markdown("### 📊 Visão Geral Estatística")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📈 Estatísticas Gerais")
        stats = df_filtered[['moisture_level', 'ph_level', 'temperature', 'n_level', 'p_level', 'k_level']].describe()
        st.dataframe(stats, use_container_width=True)
    
    with col2:
        st.markdown("#### 💧 Resumo de Irrigação")
        
        total_irrigations = int(df_filtered['irrigation_applied'].sum())
        total_volume_ml = float(df_filtered['water_volume_ml'].sum())
        
        irrigations_df = df_filtered[df_filtered['irrigation_applied'] == 1]
        avg_volume = float(irrigations_df['water_volume_ml'].mean()) if len(irrigations_df) > 0 else 0
        
        irrigation_rate = (total_irrigations / len(df_filtered)) * 100 if len(df_filtered) > 0 else 0
        
        irrigation_stats = pd.DataFrame({
            'Métrica': [
                'Total de Irrigações',
                'Volume Total (L)',
                'Volume Médio por Irrigação (ml)',
                'Taxa de Irrigação (%)'
            ],
            'Valor': [
                total_irrigations,
                round(total_volume_ml / 1000, 2),
                round(avg_volume, 2),
                round(irrigation_rate, 2)
            ]
        })
        st.dataframe(irrigation_stats, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    st.markdown("### 📦 Distribuições")
    
    df_sample = df_filtered.sample(n=min(1000, len(df_filtered)), random_state=42)
    
    box_col1, box_col2 = st.columns(2)
    
    with box_col1:
        with st.spinner("Gerando gráfico..."):
            fig_box1 = px.box(
                df_sample, 
                y=['moisture_level', 'ph_level', 'temperature'],
                title=f"Distribuição de Umidade, pH e Temperatura (n={len(df_sample)})"
            )
            fig_box1.update_layout(height=400)
            st.plotly_chart(fig_box1, use_container_width=True)
    
    with box_col2:
        with st.spinner("Gerando gráfico..."):
            fig_box2 = px.box(
                df_sample, 
                y=['n_level', 'p_level', 'k_level'],
                title=f"Distribuição de Nutrientes NPK (n={len(df_sample)})"
            )
            fig_box2.update_layout(height=400)
            st.plotly_chart(fig_box2, use_container_width=True)

elif analysis_type == "🔥 Heatmaps":
    st.markdown("### 🔥 Mapas de Calor")
    
    with st.spinner("Gerando heatmaps..."):
        st.markdown("#### ⏰ Padrões por Hora do Dia")
        
        hourly_avg = df_filtered.groupby('hour').agg({
            'moisture_level': 'mean',
            'temperature': 'mean',
            'irrigation_applied': 'sum'
        }).round(2)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            moisture_data = hourly_avg['moisture_level'].tolist()
            hours = hourly_avg.index.tolist()
            
            fig1 = go.Figure(data=go.Heatmap(
                z=[moisture_data],
                x=hours,
                y=['Umidade'],
                colorscale='Blues',
                hovertemplate='Hora: %{x}<br>Umidade: %{z:.1f}%<extra></extra>'
            ))
            fig1.update_layout(
                title='Umidade Média (%)',
                height=200,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            temp_data = hourly_avg['temperature'].tolist()
            
            fig2 = go.Figure(data=go.Heatmap(
                z=[temp_data],
                x=hours,
                y=['Temperatura'],
                colorscale='Reds',
                hovertemplate='Hora: %{x}<br>Temp: %{z:.1f}°C<extra></extra>'
            ))
            fig2.update_layout(
                title='Temperatura Média (°C)',
                height=200,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        with col3:
            irrig_data = hourly_avg['irrigation_applied'].tolist()
            
            fig3 = go.Figure(data=go.Heatmap(
                z=[irrig_data],
                x=hours,
                y=['Irrigações'],
                colorscale='Greens',
                hovertemplate='Hora: %{x}<br>Irrigações: %{z:.0f}<extra></extra>'
            ))
            fig3.update_layout(
                title='Total de Irrigações',
                height=200,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig3, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 🔗 Matriz de Correlação")
    
    with st.spinner("Calculando correlações..."):
        corr_cols = ['moisture_level', 'ph_level', 'temperature', 'n_level', 'p_level', 'k_level', 'rainfall_mm']
        
        df_corr = df_filtered[corr_cols].sample(n=min(2000, len(df_filtered)), random_state=42)
        corr_matrix = df_corr.corr()
        
        fig_corr = px.imshow(
            corr_matrix, 
            text_auto='.2f',
            aspect="auto",
            color_continuous_scale='RdBu_r',
            title=f"Correlação entre Variáveis (n={len(df_corr)})"
        )
        fig_corr.update_layout(height=500)
        
        st.plotly_chart(fig_corr, use_container_width=True)

elif analysis_type == "📉 Correlações":
    st.markdown("### 📉 Análise de Correlações")
    
    sample_size = min(500, len(df_filtered))
    df_sample = df_filtered.sample(n=sample_size, random_state=42)
    
    st.info(f"📊 Mostrando amostra de **{sample_size}** pontos para melhor performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 💧 Umidade vs Temperatura")
        with st.spinner("Gerando gráfico..."):
            fig1 = px.scatter(
                df_sample, 
                x='temperature', 
                y='moisture_level',
                color='crop_type', 
                trendline="ols",
                labels={'temperature': 'Temperatura (°C)', 'moisture_level': 'Umidade (%)'},
                opacity=0.6
            )
            fig1.update_layout(height=400)
            st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.markdown("#### 🧪 pH vs Nitrogênio")
        with st.spinner("Gerando gráfico..."):
            fig2 = px.scatter(
                df_sample, 
                x='ph_level', 
                y='n_level',
                color='crop_type', 
                trendline="ols",
                labels={'ph_level': 'pH', 'n_level': 'Nitrogênio (mg/kg)'},
                opacity=0.6
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("#### 🧬 Relações entre Nutrientes (NPK)")
    
    sample_3d = min(300, len(df_filtered))
    df_sample_3d = df_filtered.sample(n=sample_3d, random_state=42)
    
    with st.spinner("Gerando gráfico 3D..."):
        fig_npk = px.scatter_3d(
            df_sample_3d, 
            x='n_level', 
            y='p_level', 
            z='k_level',
            color='crop_type', 
            size='moisture_level',
            labels={'n_level': 'N', 'p_level': 'P', 'k_level': 'K'},
            opacity=0.7
        )
        fig_npk.update_layout(height=600)
        st.plotly_chart(fig_npk, use_container_width=True)

elif analysis_type == "⏰ Padrões Temporais":
    st.markdown("### ⏰ Análise de Padrões Temporais")
    
    with st.spinner("Agregando dados por dia..."):
        daily_stats = df_filtered.groupby('date').agg({
            'moisture_level': 'mean',
            'temperature': 'mean',
            'irrigation_applied': 'sum',
            'water_volume_ml': 'sum'
        }).reset_index()
        
        st.markdown("#### 📈 Umidade e Temperatura Diária")
        
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=daily_stats['date'], 
            y=daily_stats['moisture_level'],
            name='Umidade (%)', 
            line=dict(color='blue', width=2)
        ))
        fig1.add_trace(go.Scatter(
            x=daily_stats['date'], 
            y=daily_stats['temperature'],
            name='Temperatura (°C)', 
            line=dict(color='red', width=2),
            yaxis='y2'
        ))
        
        fig1.update_layout(
            height=400,
            yaxis=dict(title='Umidade (%)'),
            yaxis2=dict(title='Temperatura (°C)', overlaying='y', side='right'),
            hovermode='x unified'
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        st.markdown("#### 💧 Irrigação Diária")
        
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=daily_stats['date'], 
            y=daily_stats['irrigation_applied'],
            name='Irrigações', 
            marker_color='green'
        ))
        fig2.add_trace(go.Scatter(
            x=daily_stats['date'], 
            y=daily_stats['water_volume_ml'],
            name='Volume (ml)', 
            line=dict(color='cyan', width=2),
            yaxis='y2'
        ))
        
        fig2.update_layout(
            height=400,
            yaxis=dict(title='Número de Irrigações'),
            yaxis2=dict(title='Volume (ml)', overlaying='y', side='right'),
            hovermode='x unified'
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 📅 Padrão Semanal")
    
    with st.spinner("Calculando padrão semanal..."):
        weekly = df_filtered.groupby('day_of_week').agg({
            'irrigation_applied': 'sum',
            'moisture_level': 'mean'
        }).reindex(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])
        
        fig_weekly = go.Figure()
        fig_weekly.add_trace(go.Bar(
            x=weekly.index, 
            y=weekly['irrigation_applied'],
            name='Total Irrigações', 
            marker_color='lightblue'
        ))
        fig_weekly.update_layout(height=400)
        
        st.plotly_chart(fig_weekly, use_container_width=True)

else:
    st.markdown("### 🌾 Comparação entre Culturas")
    
    if len(crop_filter) < 2:
        st.warning("⚠️ Selecione pelo menos 2 culturas para comparação")
    else:
        with st.spinner("Calculando comparações..."):
            st.markdown("#### 📊 Médias Comparativas")
            
            crop_comparison = df_filtered.groupby('crop_type').agg({
                'moisture_level': 'mean',
                'ph_level': 'mean',
                'temperature': 'mean',
                'n_level': 'mean',
                'p_level': 'mean',
                'k_level': 'mean',
                'irrigation_applied': 'sum',
                'water_volume_ml': 'sum'
            }).round(2)
            
            st.dataframe(crop_comparison, use_container_width=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig_comp1 = px.bar(
                    crop_comparison.reset_index(), 
                    x='crop_type', 
                    y=['moisture_level', 'ph_level', 'temperature'],
                    barmode='group',
                    title="Comparação de Condições do Solo"
                )
                fig_comp1.update_layout(height=400)
                st.plotly_chart(fig_comp1, use_container_width=True)
            
            with col2:
                fig_comp2 = px.bar(
                    crop_comparison.reset_index(), 
                    x='crop_type', 
                    y=['n_level', 'p_level', 'k_level'],
                    barmode='group',
                    title="Comparação de Nutrientes (NPK)"
                )
                fig_comp2.update_layout(height=400)
                st.plotly_chart(fig_comp2, use_container_width=True)
            
            st.markdown("#### 💧 Consumo de Água por Cultura")
            
            fig_water = px.pie(
                crop_comparison.reset_index(), 
                values='water_volume_ml', 
                names='crop_type',
                title="Distribuição do Consumo de Água"
            )
            fig_water.update_layout(height=400)
            st.plotly_chart(fig_water, use_container_width=True)

st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🔄 Atualizar Dados", use_container_width=True):
        st.cache_data.clear()
        st.rerun()