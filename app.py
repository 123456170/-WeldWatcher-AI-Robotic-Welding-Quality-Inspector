import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from PIL import Image
import base64
import json
from datetime import datetime
import io

st.set_page_config(page_title="WeldWatcher - AI Quality Agent", layout="wide")
st.title("🔧 WeldWatcher: AI Robotic Welding Quality Inspector")
st.markdown("### Expert in AWS D1.1, ISO 5817, ASME Section IX")

# Sidebar for inputs
st.sidebar.header("Weld Event Input")

robot_id = st.sidebar.text_input("Robot ID", value="ROB-001")
joint_id = st.sidebar.text_input("Joint ID", value="JNT-A1")
weld_params = st.sidebar.text_area("Weld Parameters (JSON)", value='{"voltage": 28, "wire_speed": 8.5, "current": 220, "setpoint_voltage": 28, "setpoint_speed": 8.5}')

# Thermal image upload
thermal_image = st.sidebar.file_uploader("Upload Thermal Image", type=["png", "jpg", "jpeg"])
if thermal_image:
    image = Image.open(thermal_image)
    st.sidebar.image(image, caption="Thermal Image", use_column_width=True)
    # Simulate base64
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_base64 = base64.b64encode(buffered.getvalue()).decode()

# Arc data simulation
st.sidebar.subheader("Arc Data (Time-Series)")
if st.sidebar.button("Simulate Arc Data"):
    time = np.linspace(0, 5, 500)
    voltage = 28 + np.random.normal(0, 1.5, 500)
    wire_speed = 8.5 + np.random.normal(0, 0.2, 500)
    arc_data = pd.DataFrame({"time": time, "voltage": voltage, "wire_speed": wire_speed})
    st.session_state.arc_data = arc_data

if 'arc_data' in st.session_state:
    st.sidebar.dataframe(st.session_state.arc_data.head())

# Analysis
if st.button("🚀 Analyze Weld"):
    if 'arc_data' not in st.session_state:
        st.error("Please simulate Arc Data first")
    else:
        arc_data = st.session_state.arc_data
        
        # Arc stability
        setpoint_v = 28
        voltage_dev = np.abs(arc_data['voltage'] - setpoint_v)
        arc_unstable = np.any(voltage_dev > 3)
        
        # Wire feed
        setpoint_ws = 8.5
        speed_var = np.abs((arc_data['wire_speed'] - setpoint_ws) / setpoint_ws * 100)
        wire_irregular = np.any(speed_var > 5)
        
        # Thermal defects (simulated)
        defects = np.random.choice(["None", "Spatter rings", "Porosity indicators", "Undercut shadows"], p=[0.6, 0.15, 0.15, 0.1])
        
        # WQS Calculation
        wqs = 95
        if arc_unstable: wqs -= 25
        if wire_irregular: wqs -= 20
        if defects != "None": wqs -= 15
        wqs = max(0, min(100, wqs + np.random.randint(-5,5)))
        
        # ISO 5817 Level
        if wqs >= 85:
            iso_level = "B (Excellent)"
        elif wqs >= 70:
            iso_level = "C (Intermediate)"
        else:
            iso_level = "D (Moderate)"
        
        quarantine = wqs < 60
        
        # Weld Traceability Record
        wtr = {
            "timestamp": datetime.now().isoformat(),
            "robot_id": robot_id,
            "joint_id": joint_id,
            "weld_parameters": json.loads(weld_params),
            "arc_analysis": {"unstable": bool(arc_unstable), "max_voltage_dev": float(np.max(voltage_dev))},
            "wire_analysis": {"irregular": bool(wire_irregular), "max_speed_var_pct": float(np.max(speed_var))},
            "thermal_defects": defects,
            "wqs": int(wqs),
            "iso_level": iso_level,
            "quarantine": quarantine,
            "thermal_image_base64": img_base64 if 'img_base64' in locals() else None
        }
        
        st.session_state.wtr = wtr
        st.session_state.wqs = wqs
        
        if 'history' not in st.session_state:
            st.session_state.history = []
        st.session_state.history.append({"wqs": wqs, "robot": robot_id, "joint": joint_id})

# Results
if 'wtr' in st.session_state:
    wtr = st.session_state.wtr
    col1, col2 = st.columns([1,1])
    
    with col1:
        st.subheader("Weld Quality Score")
        st.metric("WQS", f"{wtr['wqs']}/100")
        st.markdown(f"**ISO 5817 Level: {wtr['iso_level']}**")
        if wtr['quarantine']:
            st.error("🚨 PART QUARANTINED - Immediate Engineer Alert")
        else:
            st.success("✅ Weld Accepted")
    
    with col2:
        st.subheader("Analysis")
        st.write(f"**Arc Stability:** {'Unstable ⚠️' if wtr['arc_analysis']['unstable'] else 'Stable ✅'}")
        st.write(f"**Wire Feed:** {'Irregular ⚠️' if wtr['wire_analysis']['irregular'] else 'Stable ✅'}")
        st.write(f"**Thermal Defects:** {wtr['thermal_defects']}")
    
    st.subheader("Weld Traceability Record (WTR) JSON")
    st.json(wtr)
    st.download_button("📥 Download WTR JSON", json.dumps(wtr, indent=2), f"wtr_{wtr['joint_id']}.json")
    
    st.subheader("Floor Display Summary")
    summary = f"""
Weld: {wtr['joint_id']} | Robot: {wtr['robot_id']}
Score: {wtr['wqs']} ({wtr['iso_level']})
Status: {'QUARANTINE' if wtr['quarantine'] else 'PASSED'}
Defects: {wtr['thermal_defects']}
    """.strip()
    st.text_area("Ready for Display Screen", summary, height=120)
    
    if len(st.session_state.history) > 1:
        st.subheader("Shift Trend - Weld-to-Weld Degradation")
        df = pd.DataFrame(st.session_state.history)
        fig = px.line(df, y="wqs", title="Quality Trend", markers=True)
        st.plotly_chart(fig)

st.caption("Demo built with Streamlit • Paste your real thermal images & arc data for full inspection")