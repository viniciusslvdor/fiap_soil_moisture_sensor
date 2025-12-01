import streamlit as st
import pandas as pd
import joblib
from pathlib import Path
import plotly.graph_objects as go

st.set_page_config(page_title="Predições ML", page_icon="🤖", layout="wide")

st.title("🤖 Predições ML - Recomendações de Irrigação")
st.markdown("Sistema inteligente baseado em Machine Learning para otimizar irrigação")
st.markdown("---")

@st.cache_resource
def load_model():
    project_root = Path(__file__).parent.parent.parent.parent
    models_dir = project_root / 'src' / 'models'
    
    model = joblib.load(models_dir / 'irrigation_model.pkl')
    scaler = joblib.load(models_dir / 'scaler.pkl')
    features = joblib.load(models_dir / 'features.pkl')
    
    return model, scaler, features

try:
    model, scaler, feature_cols = load_model()
    st.sidebar.success("✅ Modelo ML carregado com sucesso!")
except Exception as e:
    st.error(f"Erro ao carregar modelo: {e}")
    st.info("Execute o notebook de treinamento primeiro!")
    st.stop()

st.sidebar.markdown("## 📝 Dados do Solo")

crop_type = st.sidebar.selectbox(
    "🌾 Tipo de Cultura",
    ["Soja", "Arroz"]
)

input_mode = st.sidebar.radio(
    "Modo de Entrada",
    ["🎮 Controles Interativos", "📊 Valores Exatos"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🌱 Parâmetros do Solo")

if input_mode == "🎮 Controles Interativos":
    moisture = st.sidebar.slider("💧 Umidade (%)", 0, 100, 50, 5)
    ph = st.sidebar.slider("🧪 pH", 4.0, 9.0, 6.5, 0.1)
    temp = st.sidebar.slider("🌡️ Temperatura (°C)", 10, 40, 25, 1)
    
    st.sidebar.markdown("### 🧬 Nutrientes (mg/kg)")
    n = st.sidebar.slider("Nitrogênio (N)", 0, 100, 40, 5)
    p = st.sidebar.slider("Fósforo (P)", 0, 100, 30, 5)
    k = st.sidebar.slider("Potássio (K)", 0, 100, 50, 5)
    
    st.sidebar.markdown("### 🌧️ Condições Climáticas")
    rainfall = st.sidebar.slider("Chuva Recente (mm)", 0, 50, 0, 1)
    
else:
    col1, col2 = st.sidebar.columns(2)
    with col1:
        moisture = st.number_input("💧 Umidade (%)", 0, 100, 50)
        ph = st.number_input("🧪 pH", 4.0, 9.0, 6.5, 0.1)
        temp = st.number_input("🌡️ Temp (°C)", 10, 40, 25)
    
    with col2:
        n = st.number_input("N (mg/kg)", 0, 100, 40)
        p = st.number_input("P (mg/kg)", 0, 100, 30)
        k = st.number_input("K (mg/kg)", 0, 100, 50)
    
    rainfall = st.sidebar.number_input("🌧️ Chuva (mm)", 0, 50, 0)

predict_button = st.sidebar.button("🚀 Gerar Recomendação", use_container_width=True, type="primary")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📊 Dados de Entrada")
    
    input_col1, input_col2, input_col3, input_col4 = st.columns(4)
    
    with input_col1:
        st.metric("💧 Umidade", f"{moisture}%")
        st.metric("🧪 pH", f"{ph:.1f}")
    
    with input_col2:
        st.metric("🌡️ Temperatura", f"{temp}°C")
        st.metric("🌧️ Chuva", f"{rainfall} mm")
    
    with input_col3:
        st.metric("🧬 Nitrogênio", f"{n} mg/kg")
        st.metric("🧬 Fósforo", f"{p} mg/kg")
    
    with input_col4:
        st.metric("🧬 Potássio", f"{k} mg/kg")
        st.metric("🌾 Cultura", crop_type)

with col2:
    st.markdown("### 🎯 Status Atual")
    
    if moisture < 40:
        st.error("⚠️ Umidade Baixa")
    elif moisture < 60:
        st.warning("⚡ Umidade Moderada")
    else:
        st.success("✅ Umidade Adequada")
    
    if ph < 6.0 or ph > 7.5:
        st.warning("⚡ pH Fora do Ideal")
    else:
        st.success("✅ pH Adequado")
    
    if temp > 35:
        st.error("⚠️ Temperatura Alta")
    elif temp > 30:
        st.warning("⚡ Temperatura Elevada")
    else:
        st.success("✅ Temperatura OK")

st.markdown("---")

if predict_button:
    with st.spinner("🔄 Processando com IA..."):
        crop_encoded = 1 if crop_type == 'Arroz' else 0
        
        X_new = pd.DataFrame([{
            'moisture_level': moisture,
            'ph_level': ph,
            'temperature': temp,
            'n_level': n,
            'p_level': p,
            'k_level': k,
            'rainfall_mm': rainfall,
            'crop_encoded': crop_encoded
        }])
        
        X_scaled = scaler.transform(X_new)
        predicted_volume = model.predict(X_scaled)[0]
        
        if moisture >= 70:
            action = "🚫 NÃO IRRIGAR"
            action_color = "green"
            final_volume = 0
            reason = "Umidade do solo está adequada (≥70%)"
            icon = "✅"
        elif moisture >= 50:
            action = "💧 IRRIGAÇÃO LEVE"
            action_color = "orange"
            final_volume = predicted_volume * 0.5
            reason = "Umidade moderada - irrigação reduzida recomendada"
            icon = "⚡"
        else:
            action = "💦 IRRIGAÇÃO COMPLETA"
            action_color = "red"
            final_volume = predicted_volume
            reason = "Umidade baixa - irrigação necessária"
            icon = "⚠️"
        
        st.markdown("## 🎯 Recomendação de Irrigação")
        
        rec_col1, rec_col2, rec_col3 = st.columns(3)
        
        with rec_col1:
            st.markdown(f"### {icon} Ação")
            if action_color == "green":
                st.success(action)
            elif action_color == "orange":
                st.warning(action)
            else:
                st.error(action)
        
        with rec_col2:
            st.markdown("### 💦 Volume")
            st.info(f"**{final_volume:.0f} ml**")
        
        with rec_col3:
            st.markdown("### 📊 Modelo ML")
            st.info(f"Previu: {predicted_volume:.0f} ml")
        
        st.markdown("### 📝 Explicação")
        st.info(f"**{reason}**")
        
        with st.expander("📋 Ver Detalhes da Análise"):
            st.markdown("#### 🔍 Análise dos Parâmetros")
            
            analysis = []
            
            if moisture < 40:
                analysis.append("❌ **Umidade crítica**: Solo muito seco, pode afetar crescimento")
            elif moisture < 60:
                analysis.append("⚡ **Umidade moderada**: Requer atenção em dias quentes")
            else:
                analysis.append("✅ **Umidade ótima**: Solo em condições ideais")
            
            if ph < 6.0:
                analysis.append("⚡ **pH ácido**: Pode limitar absorção de nutrientes")
            elif ph > 7.5:
                analysis.append("⚡ **pH alcalino**: Pode causar deficiências nutricionais")
            else:
                analysis.append("✅ **pH ideal**: Favorece absorção de nutrientes")
            
            if temp > 35:
                analysis.append("❌ **Temperatura muito alta**: Risco de estresse térmico")
            elif temp > 30:
                analysis.append("⚡ **Temperatura elevada**: Aumenta evapotranspiração")
            else:
                analysis.append("✅ **Temperatura adequada**: Condições favoráveis")
            
            npk_total = n + p + k
            if npk_total < 90:
                analysis.append("⚡ **Nutrientes baixos**: Considere adubação")
            else:
                analysis.append("✅ **Nutrientes adequados**: Boa disponibilidade de NPK")
            
            if rainfall > 10:
                analysis.append("💧 **Chuva recente**: Reduz necessidade de irrigação")
            
            for item in analysis:
                st.markdown(f"- {item}")
        
        st.markdown("---")
        st.markdown("### 📊 Indicadores Visuais")
        
        gauge_col1, gauge_col2, gauge_col3 = st.columns(3)
        
        with gauge_col1:
            fig_moisture = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=moisture,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Umidade (%)"},
                delta={'reference': 70},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 40], 'color': "lightcoral"},
                        {'range': [40, 60], 'color': "lightyellow"},
                        {'range': [60, 100], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 50
                    }
                }
            ))
            fig_moisture.update_layout(height=250)
            st.plotly_chart(fig_moisture, use_container_width=True)
        
        with gauge_col2:
            fig_ph = go.Figure(go.Indicator(
                mode="gauge+number",
                value=ph,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "pH"},
                gauge={
                    'axis': {'range': [4, 9]},
                    'bar': {'color': "darkgreen"},
                    'steps': [
                        {'range': [4, 6], 'color': "lightcoral"},
                        {'range': [6, 7.5], 'color': "lightgreen"},
                        {'range': [7.5, 9], 'color': "lightyellow"}
                    ],
                }
            ))
            fig_ph.update_layout(height=250)
            st.plotly_chart(fig_ph, use_container_width=True)
        
        with gauge_col3:
            fig_temp = go.Figure(go.Indicator(
                mode="gauge+number",
                value=temp,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Temperatura (°C)"},
                gauge={
                    'axis': {'range': [10, 40]},
                    'bar': {'color': "darkred"},
                    'steps': [
                        {'range': [10, 20], 'color': "lightblue"},
                        {'range': [20, 30], 'color': "lightgreen"},
                        {'range': [30, 40], 'color': "lightcoral"}
                    ],
                }
            ))
            fig_temp.update_layout(height=250)
            st.plotly_chart(fig_temp, use_container_width=True)
        
        if 'recommendations_history' not in st.session_state:
            st.session_state.recommendations_history = []
        
        st.session_state.recommendations_history.append({
            'timestamp': pd.Timestamp.now(),
            'crop': crop_type,
            'moisture': moisture,
            'action': action,
            'volume': final_volume
        })

else:
    st.info("👈 Configure os parâmetros na barra lateral e clique em **'Gerar Recomendação'** para obter a análise completa!")

if 'recommendations_history' in st.session_state and len(st.session_state.recommendations_history) > 0:
    st.markdown("---")
    st.markdown("### 📜 Histórico de Recomendações")
    
    history_df = pd.DataFrame(st.session_state.recommendations_history)
    history_df['timestamp'] = pd.to_datetime(history_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    st.dataframe(
        history_df[['timestamp', 'crop', 'moisture', 'action', 'volume']],
        use_container_width=True,
        hide_index=True
    )
    
    if st.button("🗑️ Limpar Histórico"):
        st.session_state.recommendations_history = []
        st.rerun()