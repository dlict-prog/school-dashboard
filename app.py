import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Config & Theme
st.set_page_config(layout="wide", page_title="ระบบรายงานข้อมูลนักเรียน 2568")
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

# 2. เชื่อมต่อ Google Sheet (ดึงข้อมูล Real-time)
# อย่าลืม Publish Google Sheet เป็น CSV ก่อน
SHEET_ID = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQSU-in31KI7CdcSwK-C7grxXRXXF584SSkm7C84Kcp4bSw5XszzpRX9awTpVJ3iTQmG0lHKvqkLi7_/pub?gid=81353667&single=true&output=csv"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=60) # อัปเดตข้อมูลใหม่จาก Sheet ทุก 60 วินาที
def load_data():
    df = pd.read_csv(SHEET_URL)
    # รวมรหัสและชื่อโรงเรียนเพื่อการค้นหาที่ง่าย
    df['School_Select'] = df['รหัสโรงเรียน'].astype(str) + " - " + df['ชื่อโรงเรียน']
    return df

try:
    df = load_data()
except:
    st.error("⚠️ ไม่สามารถเชื่อมต่อกับ Google Sheet ได้ โปรดตรวจสอบ Link หรือการ Publish CSV")
    st.stop()

# 3. SIDEBAR (เมนูควบคุม)
st.sidebar.title("🔍 เมนูค้นหา")

# Filter: รหัสโรงเรียน + ชื่อโรงเรียน
school_list = ["--- แสดงทุกโรงเรียน ---"] + list(df['School_Select'].unique())
selected_school = st.sidebar.selectbox("ค้นหา/เลือกโรงเรียน", school_list)

# Filter: ประเภทข้อมูล (ชาย/หญิง/รวม)
st.sidebar.markdown("---")
view_option = st.sidebar.radio(
    "เลือกมุมมองข้อมูล",
    ["รวมทั้งหมด", "ชาย", "หญิง", "จำนวนห้องทั้งหมด"]
)

# 4. การกรองข้อมูล (Logic)
if selected_school != "--- แสดงทุกโรงเรียน ---":
    filtered_df = df[df['School_Select'] == selected_school]
else:
    filtered_df = df

# กำหนด Column เป้าหมายตามการ Filter
target_col = {
    "รวมทั้งหมด": "รวมทั้งหมด",
    "ชาย": "รวมทั้งหมด ชาย",
    "หญิง": "รวมทั้งหมด หญิง",
    "จำนวนห้องทั้งหมด": "รวมห้องทั้งหมด" # คอลัมน์ที่คำนวณยอดรวมห้อง
}[view_option]

# 5. การแสดงผล (Dashboard)
st.title(f"📊 รายงานข้อมูลนักเรียน: {view_option}")
if selected_school != "--- แสดงทุกโรงเรียน ---":
    st.caption(f"โรงเรียน: {selected_school}")

# แถวที่ 1: KPI Metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("นักเรียนชาย", f"{filtered_df['รวมทั้งหมด ชาย'].sum():,}")
m2.metric("นักเรียนหญิง", f"{filtered_df['รวมทั้งหมด หญิง'].sum():,}")
m3.metric("ยอดรวมสุทธิ", f"{filtered_df['รวมทั้งหมด'].sum():,}")
m4.metric("ห้องเรียนทั้งหมด", f"{filtered_df['รวมห้องทั้งหมด'].sum():,}")

# แถวที่ 2: กราฟเปรียบเทียบชั้นเรียน
st.subheader(f"📈 แผนภูมิแสดง {view_option} แยกตามระดับชั้น")
levels = {
    'ก่อนประถม': 'รวมก่อนประถม' if view_option == "รวมทั้งหมด" else f'รวมก่อนประถม {view_option}' if view_option != "จำนวนห้องทั้งหมด" else 'รวมห้องก่อนประถม',
    'ประถมศึกษา': 'รวมประถม' if view_option == "รวมทั้งหมด" else f'รวมประถม {view_option}' if view_option != "จำนวนห้องทั้งหมด" else 'รวมห้องประถม',
    'มัธยมต้น': 'รวมม.ต้น' if view_option == "รวมทั้งหมด" else f'รวมม.ต้น {view_option}' if view_option != "จำนวนห้องทั้งหมด" else 'รวมห้องม.ต้น'
}

chart_data = pd.DataFrame({
    'ระดับ': levels.keys(),
    'จำนวน': [filtered_df[v].sum() for v in levels.values()]
})

fig = px.bar(chart_data, x='ระดับ', y='จำนวน', color='ระดับ', text_auto=True,
             color_discrete_sequence=px.colors.qualitative.Pastel)
st.plotly_chart(fig, use_container_width=True)

# แถวที่ 3: ตารางข้อมูล
st.subheader("📋 ตารางข้อมูลโดยละเอียด")
cols_to_display = ['รหัสโรงเรียน', 'ชื่อโรงเรียน', 'รวมก่อนประถม', 'รวมประถม', 'รวมม.ต้น', target_col]
st.dataframe(filtered_df[cols_to_display], use_container_width=True, hide_index=True)


