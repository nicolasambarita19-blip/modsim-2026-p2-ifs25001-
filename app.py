import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ===============================
# CONFIG & STYLING
# ===============================
st.set_page_config(page_title="Analytics Kuesioner Pro", page_icon="📈", layout="wide")

# Custom CSS untuk mempercantik tampilan
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

# ===============================
# DATA LOADING FUNCTION
# ===============================
def load_data(uploaded_file):
    if uploaded_file is not None:
        return pd.read_excel(uploaded_file)
    return None

# ===============================
# SIDEBAR & UPLOADER
# ===============================
with st.sidebar:
    st.title("📂 Control Panel")
    file = st.file_uploader("Upload File Excel", type=["xlsx"])
    st.divider()
    
    if file:
        df_raw = load_data(file)
        q_cols = [c for c in df_raw.columns if c.startswith("Q")]
        selected_qs = st.multiselect("Filter Pertanyaan", q_cols, default=q_cols)
    else:
        st.info("Silakan upload file untuk memulai.")
        st.stop()

# ===============================
# MAPPING & PROCESSING
# ===============================
mapping = {"SS": 5, "S": 4, "CS": 4, "N": 3, "TS": 2, "STS": 1}
kategori_map = {"SS": "Positif", "S": "Positif", "CS": "Positif", "N": "Netral", "TS": "Negatif", "STS": "Negatif"}

# Dataframes untuk analisis
df_filtered = df_raw[selected_qs]
df_numeric = df_filtered.replace(mapping).apply(pd.to_numeric, errors="coerce")

# ===============================
# HEADER & METRICS
# ===============================
st.title("📈 Analytics Kuesioner Pro")
st.caption(f"Menganalisis {len(selected_qs)} variabel dari {len(df_raw)} responden.")

m1, m2, m3 = st.columns(3)
with m1:
    st.metric("Total Responden", len(df_raw))
with m2:
    avg_score = df_numeric.mean().mean()
    st.metric("Rata-Rata Skor Global", f"{avg_score:.2f} / 5.0")
with m3:
    sentiment_score = ((df_numeric >= 4).sum().sum() / df_numeric.size) * 100
    st.metric("Tingkat Kepuasan (S/SS)", f"{sentiment_score:.1f}%")

st.divider()

# ===============================
# DASHBOARD TABS
# ===============================
tab1, tab2, tab3 = st.tabs(["📊 Distribusi Utama", "🌡️ Analisis Heatmap", "🎯 Detail per Soal"])

# --- TAB 1: OVERVIEW ---
with tab1:
    col1, col2 = st.columns([6, 4])
    
    with col1:
        st.subheader("Distribusi Sentimen")
        flat_sentimen = df_filtered.stack().map(kategori_map).value_counts().reset_index()
        flat_sentimen.columns = ["Kategori", "Jumlah"]
        fig_bar = px.bar(flat_sentimen, x="Kategori", y="Jumlah", color="Kategori",
                         color_discrete_map={"Positif": "#2ecc71", "Netral": "#f1c40f", "Negatif": "#e74c3c"})
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with col2:
        st.subheader("Proporsi Jawaban")
        counts = df_filtered.stack().value_counts().reset_index()
        fig_pie = px.pie(counts, names="index", values=0, hole=0.4, 
                         color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig_pie, use_container_width=True)

# --- TAB 2: HEATMAP ---
with tab2:
    st.subheader("Correlation Heatmap: Pola Jawaban Responden")
    st.write("Warna gelap menunjukkan skor tinggi (Setuju), warna terang menunjukkan skor rendah.")
    
    # Heatmap sederhana menggunakan nilai numerik
    fig_heat = px.imshow(df_numeric.T, 
                         labels=dict(x="Responden (ID)", y="Pertanyaan", color="Skor"),
                         color_continuous_scale="Viridis")
    st.plotly_chart(fig_heat, use_container_width=True)

# --- TAB 3: DETAIL PER SOAL ---
with tab3:
    st.subheader("Analisis Per Pertanyaan")
    
    # Rata-rata per soal dengan garis target
    mean_df = df_numeric.mean().reset_index()
    mean_df.columns = ["Pertanyaan", "Rata-rata"]
    
    fig_mean = go.Figure()
    fig_mean.add_trace(go.Bar(x=mean_df["Pertanyaan"], y=mean_df["Rata-rata"], 
                             marker_color='royalblue', name="Skor"))
    fig_mean.add_shape(type="line", x0=-0.5, x1=len(mean_df)-0.5, y0=3, y1=3,
                      line=dict(color="Red", dash="dash"), name="Batas Netral")
    
    fig_mean.update_layout(yaxis_range=[0, 5], title="Rata-rata Skor per Pertanyaan (Garis Merah = Ambang Netral)")
    st.plotly_chart(fig_mean, use_container_width=True)

    # Radar Chart di bagian bawah tab detail
    if len(selected_qs) >= 3:
        st.divider()
        st.subheader("Profil Radar")
        categories = mean_df["Pertanyaan"].tolist()
        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=mean_df["Rata-rata"].tolist() + [mean_df["Rata-rata"].iloc[0]],
            theta=categories + [categories[0]],
            fill='toself',
            name='Skor Rata-rata'
        ))
        fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 5])))
        st.plotly_chart(fig_radar, use_container_width=True)

# ===============================
# FOOTER
# ===============================
st.sidebar.markdown("---")
st.sidebar.write("Developed with ❤️ by Nicolas")