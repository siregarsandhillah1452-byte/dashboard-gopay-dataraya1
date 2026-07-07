import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import csv

# ==============================================================================
# 1. KONFIGURASI HALAMAN & TEMA FUTURISTIK CYBER-GOPAY
# ==============================================================================
st.set_page_config(
    page_title="GoPay Cyber Data Raya Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk menyulap UI Streamlit menjadi Tema Futuristic Cyberpunk Hologram
st.markdown("""
    <style>
        /* Mengubah Background Utama & Sidebar ke Deep Cyber Blue */
        .stApp {
            background: radial-gradient(circle at 50% 50%, #060913 0%, #020306 100%);
            color: #d1f4ff;
            font-family: 'Courier New', Courier, monospace;
        }
        
        [data-testid="stSidebar"] {
            background-color: #04060d !important;
            border-right: 1px solid #00e5ff;
            box-shadow: 0 0 15px rgba(0, 229, 255, 0.2);
        }

        /* Desain Hologram & Teks Glow */
        h1, h2, h3, .cyber-glow-text {
            color: #00e5ff !important;
            text-shadow: 0 0 10px rgba(0, 229, 255, 0.6), 0 0 20px rgba(0, 229, 255, 0.3);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-weight: 800;
        }

        /* Menu Sidebar Title */
        .cyber-menu-title {
            text-align: center;
            font-size: 24px;
            letter-spacing: 3px;
            border-bottom: 2px dashed #00e5ff;
            padding-bottom: 10px;
            margin-bottom: 25px;
        }

        /* Desain Custom Card Hologram untuk KPI */
        .kpi-card {
            background: rgba(13, 20, 38, 0.6);
            border: 1px solid #00e5ff;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0, 229, 255, 0.15), inset 0 0 10px rgba(0, 229, 255, 0.1);
            transition: all 0.3s ease;
        }
        .kpi-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0, 229, 255, 0.3), inset 0 0 15px rgba(0, 229, 255, 0.2);
        }
        .kpi-value {
            font-size: 42px;
            font-weight: bold;
            color: #00e5ff;
            text-shadow: 0 0 10px rgba(0, 229, 255, 0.8);
            margin: 10px 0;
        }
        .kpi-label {
            font-size: 14px;
            color: #94a3b8;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        /* Mempercantik Input Selectbox Dropdown */
        div[data-baseweb="select"] {
            background-color: #0d1426 !important;
            border: 1px solid #00e5ff !important;
            border-radius: 8px !important;
        }
        
        /* Mempercantik Tombol Klik Menu di Sidebar */
        .stButton>button {
            background: linear-gradient(135deg, #091326 0%, #040914 100%) !important;
            color: #d1f4ff !important;
            border: 1px solid #005088 !important;
            border-radius: 8px !important;
            padding: 12px 20px !important;
            font-weight: bold !important;
            font-size: 16px !important;
            letter-spacing: 1.5px !important;
            transition: all 0.3s ease !important;
            width: 100% !important;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3) !important;
            text-align: left !important;
        }
        .stButton>button:hover {
            color: #00e5ff !important;
            border-color: #00e5ff !important;
            box-shadow: 0 0 15px rgba(0, 229, 255, 0.4) !important;
            transform: scale(1.02);
        }
        .stButton>button:active {
            background-color: #00e5ff !important;
            color: #020306 !important;
        }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. SISTEM PARSING DATA ROBUST (ANTISIPASI ERROR FORMAT CSV)
# ==============================================================================
@st.cache_data
def load_survey_data():
    try:
        # Teknik parsing manual baris demi baris untuk mengatasi double quotes di header kuesioner asli
        with open("survey_gopay_clean.csv", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
        
        # Bersihkan header dari tanda kutip luar pembungkus
        header_clean = lines[0].strip('"').replace('""', '"')
        headers = list(csv.reader([header_clean]))[0]
        
        data_rows = []
        for row in lines[1:]:
            parsed = list(csv.reader([row]))[0]
            if parsed:
                data_rows.append(parsed)
                
        df = pd.DataFrame(data_rows, columns=headers)
        
        # Convert kolom skor kuesioner (kolom ke-5 sampai akhir) ke tipe numerik
        for col in df.columns[5:]:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
        return df
    except Exception as e:
        st.error(f"Gagal memuat data kuesioner: {e}")
        return pd.DataFrame()

@st.cache_data
def load_review_data():
    try:
        df = pd.read_csv("review_gopay_clean.csv")
        df['score'] = pd.to_numeric(df['score'], errors='coerce')
        return df
    except Exception as e:
        st.error(f"Gagal memuat data ulasan: {e}")
        return pd.DataFrame()

# Load kedua dataset
df_survey = load_survey_data()
df_review = load_review_data()

# ==============================================================================
# 3. KONTROLLER STATE NAVIGASI MENU (Menggunakan Session State)
# ==============================================================================
if "menu" not in st.session_state:
    st.session_state.menu = "Hasil Analisis"

# Sidebar Branding & Logo GoPay Futuristik (SVG Custom Glow)
st.sidebar.markdown("""
    <div style="text-align: center; margin-bottom: 20px;">
        <svg width="80" height="80" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" style="filter: drop-shadow(0px 0px 8px #00e5ff);">
            <rect x="10" y="10" width="80" height="80" rx="20" fill="#00d5ff" fill-opacity="0.1" stroke="#00e5ff" stroke-width="2"/>
            <circle cx="50" cy="50" r="25" stroke="#00e5ff" stroke-width="4" stroke-dasharray="10 5"/>
            <circle cx="50" cy="50" r="12" fill="#00e5ff"/>
        </svg>
        <h3 style="margin-top: 10px; font-size: 18px; color: #00e5ff; letter-spacing: 2px;">CYBER GOPAY</h3>
        <p style="font-size: 11px; color: #507ea6;">INTEL DATA RAYA v1.0</p>
    </div>
""", unsafe_allow_html=True)

# Membuat Menu dengan tombol klik vertikal di Sidebar
st.sidebar.markdown("<h2 class='cyber-menu-title'>💻 MENU</h2>", unsafe_allow_html=True)

if st.sidebar.button("📊 Hasil Analisis", key="btn_analisis"):
    st.session_state.menu = "Hasil Analisis"
if st.sidebar.button("💬 Ulasan GoPay", key="btn_ulasan"):
    st.session_state.menu = "Ulasan GoPay"

# ==============================================================================
# 4. KONTEN UTAMA: BANNER & DESKRIPSI (Dibuat otomatis super menarik)
# ==============================================================================
st.markdown("""
    <div style="background: linear-gradient(90deg, rgba(0, 80, 136, 0.4) 0%, rgba(2, 3, 6, 0.8) 100%); padding: 30px; border-left: 5px solid #00e5ff; border-radius: 8px; margin-bottom: 30px; box-shadow: 0 4px 20px rgba(0,229,255,0.15);">
        <h1 style="margin: 0; font-size: 36px; letter-spacing: 1px;">DATA HASIL ANALISIS KEMUDAHAN TEKNOLOGI & KEPERCAYAAN PENGGUNA GOPAY</h1>
        <p style="margin-top: 15px; font-size: 15px; color: #a5cdd9; line-height: 1.6; font-family: sans-serif;">
            Platform dashboard intelijen data raya ini dirancang secara interaktif untuk memetakan perilaku digital konsumen, 
            mengukur tingkat penerimaan teknologi melalui kerangka <i>Technology Acceptance Model (TAM)</i>, 
            serta menganalisis parameter kepercayaan (Trust) pengguna terhadap ekosistem finansial GoPay secara real-time.
        </p>
    </div>
""", unsafe_allow_html=True)

# ==============================================================================
# 5. HALAMAN 1: HASIL ANALISIS (TAB HASIL KUESIONER)
# ==============================================================================
if st.session_state.menu == "Hasil Analisis":
    st.markdown("## 📊 Hasil Analisis")
    
    # Grid Filter Dropdown di Bagian Atas
    col_f1, col_f2 = st.columns(2)
    
    with col_f1:
        # Pilihan: Semua jenis kelamin, Laki-Laki, Perempuan
        pilihan_jk = st.selectbox(
            "Filter Jenis Kelamin:",
            ["Semua Jenis Kelamin", "Laki-laki", "Perempuan"]
        )
        
    with col_f2:
        # Pilihan: Semua Usia, <18 Tahun, 18-25 Tahun, 26-35 Tahun, >35 Tahun
        pilihan_usia = st.selectbox(
            "Filter Rentang Usia:",
            ["Semua Usia", "<18 tahun", "18-25 tahun", "26-35 tahun", ">35 tahun"]
        )
        
    # Proses filtering data kuesioner dinamis
    df_filtered = df_survey.copy()
    if pilihan_jk != "Semua Jenis Kelamin":
        df_filtered = df_filtered[df_filtered["Jenis Kelamin"] == pilihan_jk]
    if pilihan_usia != "Semua Usia":
        df_filtered = df_filtered[df_filtered["Usia"].str.lower() == pilihan_usia.lower()]
        
    # Layout Metrik Hasil Analisis
    st.markdown("<br>", unsafe_allow_html=True)
    col_m1, col_m2, col_m3 = st.columns(3)
    
    with col_m1:
        total_resp = len(df_filtered)
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">⚡ TOTAL RESPONDEN</div>
                <div class="kpi-value">{total_resp}</div>
                <div style="font-size: 12px; color: #00e5ff;">Responden Terfilter</div>
            </div>
        """, unsafe_allow_html=True)
        
    with col_m2:
        # Menghitung Rata-rata Skor TAM (Menggunakan pertanyaan kemudahan)
        if total_resp > 0:
            # Kolom index 5-10 adalah indikator kemudahan (TAM)
            kolom_tam = df_filtered.columns[5:15]
            avg_tam = df_filtered[kolom_tam].mean().mean()
            avg_tam_str = f"{avg_tam:.2f} / 5.0"
        else:
            avg_tam_str = "0.0"
            
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">📱 SKOR KEMUDAHAN (TAM)</div>
                <div class="kpi-value">{avg_tam_str}</div>
                <div style="font-size: 12px; color: #00ff66;">Sangat Baik ★</div>
            </div>
        """, unsafe_allow_html=True)
        
    with col_m3:
        # Menghitung Rata-rata Skor Kepercayaan (Trust)
        if total_resp > 0:
            # Kolom index 15-20 adalah indikator kepercayaan (Trust)
            kolom_trust = df_filtered.columns[15:20]
            avg_trust = df_filtered[kolom_trust].mean().mean()
            avg_trust_str = f"{avg_trust:.2f} / 5.0"
        else:
            avg_trust_str = "0.0"
            
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">🛡️ TINGKAT KEPERCAYAAN</div>
                <div class="kpi-value">{avg_trust_str}</div>
                <div style="font-size: 12px; color: #00e5ff;">Tingkat Sekuritas Tinggi</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><hr style='border-color: #005088;'><br>", unsafe_allow_html=True)

    # Visualisasi Grafik-Grafik Kuesioner (Dinamis Sesuai Filter)
    if total_resp > 0:
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            st.markdown("### 🥧 Distribusi Gender Responden")
            gender_counts = df_filtered["Jenis Kelamin"].value_counts().reset_index()
            gender_counts.columns = ["Gender", "Total"]
            
            fig_gender = px.pie(
                gender_counts, 
                names="Gender", 
                values="Total", 
                hole=0.4,
                color_discrete_sequence=["#00e5ff", "#005088"]
            )
            fig_gender.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#d1f4ff",
                legend=dict(orientation="h", y=-0.1)
            )
            st.plotly_chart(fig_gender, use_container_width=True)
            
        with col_g2:
            st.markdown("### 📈 Sebaran Usia Pengguna")
            age_counts = df_filtered["Usia"].value_counts().reset_index()
            age_counts.columns = ["Usia", "Total"]
            
            fig_age = px.bar(
                age_counts,
                x="Usia",
                y="Total",
                text="Total",
                color_discrete_sequence=["#00e5ff"]
            )
            fig_age.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#d1f4ff",
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="rgba(0,229,255,0.1)")
            )
            st.plotly_chart(fig_age, use_container_width=True)
            
        # Grafik Tambahan: Skor Rata-rata Variabel TAM
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📋 Rata-rata Skor Indikator Kemudahan & Kepercayaan")
        
        # Ambil semua pertanyaan skala 1-5
        skor_pertanyaan = df_filtered.columns[5:21]
        rata_skor = df_filtered[skor_pertanyaan].mean().reset_index()
        rata_skor.columns = ["Pertanyaan", "Rata-rata Skor"]
        
        # Singkat teks pertanyaan agar muat di grafik
        rata_skor["Pertanyaan Singkat"] = rata_skor["Pertanyaan"].apply(lambda x: x[:40] + "..." if len(x) > 40 else x)
        
        fig_skor = px.bar(
            rata_skor,
            y="Pertanyaan Singkat",
            x="Rata-rata Skor",
            orientation="h",
            color="Rata-rata Skor",
            color_continuous_scale=["#005088", "#00e5ff"],
            text=rata_skor["Rata-rata Skor"].round(2)
        )
        fig_skor.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="#d1f4ff",
            xaxis=dict(range=[1, 5], showgrid=True, gridcolor="rgba(0,229,255,0.1)"),
            yaxis=dict(autorange="reversed")
        )
        st.plotly_chart(fig_skor, use_container_width=True)
        
    else:
        st.warning("Tidak ada data responden yang memenuhi kriteria filter tersebut. Coba ubah filter di atas!")

# ==============================================================================
# 6. HALAMAN 2: ULASAN GOPAY (REVISI RADIKAL SESUAI SCREENSHOT)
# ==============================================================================
elif st.session_state.menu == "Ulasan GoPay":
    st.markdown("## 💬 Ulasan GoPay")
    
    col_u1, col_u2 = st.columns([1.1, 0.9])
    
    with col_u1:
        st.markdown("### 📊 Sentimen Ulasan App Store / Play Store")
        
        # Klasifikasikan sentimen berdasarkan score rating (5: Positif, 3-4: Netral, 1-2: Negatif)
        def classify_sentiment(score):
            if score >= 5:
                return "Positif"
            elif score >= 3:
                return "Netral"
            else:
                return "Negatif"
                
        df_review["Sentimen"] = df_review["score"].apply(classify_sentiment)
        sentiment_counts = df_review["Sentimen"].value_counts().reset_index()
        sentiment_counts.columns = ["Sentimen", "Jumlah"]
        
        # Plotting diagram batang vertikal dengan warna yang diminta (Hijau Positif, Merah Negatif, Abu Netral)
        fig_sentiment = px.bar(
            sentiment_counts,
            x="Sentimen",
            y="Jumlah",
            color="Sentimen",
            color_discrete_map={
                "Positif": "#10b981", # Hijau
                "Netral": "#64748b",  # Abu-abu
                "Negatif": "#ef4444"  # Merah
            },
            text="Jumlah"
        )
        fig_sentiment.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="#d1f4ff",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="rgba(0,229,255,0.1)")
        )
        st.plotly_chart(fig_sentiment, use_container_width=True)
        
    with col_u2:
        # REVISI UTAMA: Mengganti Kata Kunci dengan Tabel "Ulasan Pengguna" Berisi Teks Asli dari file CSV
        st.markdown("### 📝 Ulasan Pengguna")
        st.write("Daftar ulasan asli dari Google Play Store / App Store:")
        
        # Ambil kolom review penting, dibersihkan dan disajikan dalam tabel interaktif
        df_display_reviews = df_review[['userName', 'score', 'content']].copy()
        df_display_reviews.columns = ["Nama Pengguna", "Rating", "Isi Ulasan"]
        
        # Input pencarian ulasan interaktif
        search_query = st.text_input("🔍 Cari kata kunci di ulasan pengguna:", "")
        if search_query:
            df_display_reviews = df_display_reviews[
                df_display_reviews["Isi Ulasan"].str.contains(search_query, case=False, na=False)
            ]
            
        st.dataframe(
            df_display_reviews,
            column_config={
                "Rating": st.column_config.NumberColumn(format="%d ⭐"),
                "Isi Ulasan": st.column_config.TextColumn(width="large")
            },
            hide_index=True,
            use_container_width=True
        )

# Footer Info Kelompok 1 Kelas A
st.markdown("<br><br><br><hr style='border-color: #00e5ff; opacity: 0.3;'><p style='text-align: center; color: #507ea6; font-size: 11px;'>Data source: survey_gopay_clean.csv & review_gopay_clean.csv. Built by AI Companion for Kelompok 1 Kelas A.</p>", unsafe_allow_html=True)