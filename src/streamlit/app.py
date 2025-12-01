import streamlit as st
import sys
from pathlib import Path

st.set_page_config(
    page_title="FarmTech Solutions",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / 'src'))

st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #2E7D32;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #558B2F;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #F1F8E9;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4CAF50;
    }
    .stMetric {
        background-color: #E8F5E9;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🌾 FarmTech Solutions</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Sistema Inteligente de Monitoramento e Otimização Agrícola</p>', unsafe_allow_html=True)

st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 1. Dashboard")
    st.write("Visualize dados em tempo real dos sensores de solo")
    
with col2:
    st.markdown("### 2. Predições ML")
    st.write("Recomendações inteligentes de irrigação baseadas em IA")
    
with col3:
    st.markdown("### 3. Análises")
    st.write("Gráficos e insights sobre suas culturas")

st.markdown("---")

st.markdown("### Funcionalidades Principais")

features = {
    "🌡️ Monitoramento em Tempo Real": "Acompanhe temperatura, umidade, pH e nutrientes do solo",
    "💧 Recomendações de Irrigação": "Sistema ML que sugere volume ideal de água",
    "🌾 Previsão de Rendimento": "Estime a produtividade da sua cultura",
    "📊 Análise Histórica": "Visualize tendências e padrões ao longo do tempo",
    "⚡ Alertas Inteligentes": "Notificações quando parâmetros estão fora do ideal"
}

cols = st.columns(2)
for idx, (feature, description) in enumerate(features.items()):
    with cols[idx % 2]:
        st.info(f"**{feature}**\n\n{description}")

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #777;'>
    <p>Desenvolvido com dados ficticios</p>
</div>
""", unsafe_allow_html=True)