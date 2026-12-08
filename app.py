import os
import pandas as pd
import streamlit as st
from llm_service import find_songs_with_word

st.set_page_config(
    page_title="Lyric Word Finder",
    page_icon="🎵",
    layout="centered"
)

st.markdown(
    """
    <style>
    /* พื้นหลังหลักของแอป */
    .stApp {
        background-color: #E5E7EB;
        color: #1F2937;
    }
    
    /* กล่องคอนเทนเนอร์หลัก */
    .block-container {
        background-color: #F3F4F6;
        padding: 2.5rem 2rem;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        margin-top: 2rem;
        border: 1px solid #D1D5DB;
    }

    /* หัวข้อ */
    h1, h2, h3 {
        color: #111827 !important;
        font-weight: 700;
    }

    /* ช่องกรอกข้อความ */
    .stTextInput > div > div > input {
        background-color: #FFFFFF;
        color: #1F2937;
        border: 1px solid #000000;
        border-radius: 8px;
    }

    /* ปุ่มกด */
    .stButton > button {
        background-color: #4B5563;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        width: 100%;
        transition: background-color 0.2s;
    }
    .stButton > button:hover {
        background-color: #374151;
        color: #FFFFFF;
    }

    /* ตกแต่งตาราง DataFrame / Table */
    [data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border-radius: 10px;
        border: 1px solid #9CA3AF;
        padding: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🎧 ค้นหาเพลงจากคำในเนื้อร้อง")
st.markdown("ป้อนคำที่ต้องการ ระบบจะใช้ **Google Gemini** ค้นหา 3 เพลงที่มีคำนั้น พร้อมศิลปินและท่อนร้องตัวอย่าง")

st.divider()

default_api_key = os.environ.get("GEMINI_API_KEY", "")
api_key = st.text_input(
    "🔑 Google Gemini API Key",
    value=default_api_key,
    type="password",
    placeholder="ป้อน Gemini API Key ของคุณที่นี่..."
)

col1, col2 = st.columns([3, 1])
with col1:
    keyword = st.text_input(
        "🔍 คำที่ต้องการค้นหาในเนื้อเพลง",
        placeholder="เช่น ดาว, ฝน, คิดถึง, love, star..."
    )
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    search_btn = st.button("ค้นหาเพลง")

if search_btn:
    if not api_key.strip():
        st.warning("⚠️ กรุณากรอก Google Gemini API Key ก่อนเริ่มค้นหา")
    elif not keyword.strip():
        st.warning("⚠️ กรุณาป้อนคำที่ต้องการค้นหา")
    else:
        with st.spinner(f"กำลังค้นหาเพลงที่มีคำว่า '{keyword}'..."):
            try:
                song_data = find_songs_with_word(keyword.strip(), api_key.strip())

                if song_data:
                    st.success(f"พบเพลงที่มีคำว่า **\"{keyword}\"** จำนวน {len(song_data)} เพลง")
                    
                    df = pd.DataFrame(song_data)
                    
                    df.index = df.index + 1

                    st.dataframe(
                        df,
                        use_container_width=True,
                        column_config={
                            "ชื่อเพลง": st.column_config.TextColumn("🎵 ชื่อเพลง", width="medium"),
                            "ศิลปิน": st.column_config.TextColumn("🎤 ศิลปิน", width="medium"),
                            "ตัวอย่างเนื้อเพลง": st.column_config.TextColumn("📝 ตัวอย่างเนื้อเพลง", width="large"),
                        }
                    )
                else:
                    st.info("ไม่พบข้อมูลเพลงที่ตรงกับคำค้นหา กรุณาลองคำอื่น")

            except Exception as e:
                st.error(f"เกิดข้อผิดพลาดในการเชื่อมต่อ API: {e}")
