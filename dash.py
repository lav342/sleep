import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import random
from streamlit_autorefresh import st_autorefresh

# ==========================
# MODE SWITCH
# ==========================

USE_HARDWARE = False

# ==========================
# AUTO REFRESH
# ==========================

st_autorefresh(interval=2000)

# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="Driver Health Control Panel",
    page_icon="🚑",
    layout="wide"
)

# ==========================
# DEMO SENSOR DATA
# ==========================

demo_lat = 13.3145
demo_lon = 76.9132

demo_hr = random.randint(70,140)
demo_spo2 = random.randint(85,100)
demo_eyes = random.choice([True,False])

# ==========================
# HARDWARE PLACEHOLDERS
# ==========================

def read_gps():
    return 0,0

def read_heart():
    return 0

def read_spo2():
    return 0

def read_eye():
    return False

# ==========================
# SENSOR DATA
# ==========================

def get_data():

    if USE_HARDWARE:

        lat,lon = read_gps()
        hr = read_heart()
        spo2 = read_spo2()
        eyes = read_eye()

    else:

        lat = demo_lat
        lon = demo_lon
        hr = demo_hr
        spo2 = demo_spo2
        eyes = demo_eyes

    return lat,lon,hr,spo2,eyes

# ==========================
# EMERGENCY LOGIC
# ==========================

def detect_status(hr,spo2,eyes):

    if eyes:
        return "Driver Drowsiness Detected"

    if hr>120:
        return "Possible Heart Attack"

    if hr<40:
        return "Critical Low Heart Rate"

    if spo2<90:
        return "Low Oxygen Level"

    return "Normal"

# ==========================
# READ DATA
# ==========================

lat,lon,hr,spo2,eyes = get_data()
status = detect_status(hr,spo2,eyes)

# ==========================
# TITLE
# ==========================

st.title("🚗 Driver Health & Emergency Monitoring System")

# ==========================
# TOP METRICS
# ==========================

c1,c2,c3,c4 = st.columns(4)

c1.metric("Heart Rate (BPM)",hr)
c2.metric("SpO₂ (%)",spo2)
c3.metric("Latitude",lat)
c4.metric("Longitude",lon)

# ==========================
# ALERT PANEL
# ==========================

if status!="Normal":

    st.error(f"🚨 EMERGENCY: {status}")

else:

    st.success("Driver Status Normal")

# ==========================
# HEART RATE ECG GRAPH
# ==========================

st.subheader("Live Heart Monitoring")

ecg = [random.randint(70,140) for _ in range(40)]

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        y=ecg,
        mode='lines',
        name='Heart Rate'
    )
)

fig.update_layout(
    height=300,
    title="ECG-Style Heart Rate Monitor"
)

st.plotly_chart(fig,use_container_width=True)

# ==========================
# SPO2 GAUGE
# ==========================

st.subheader("Oxygen Level Monitor")

gauge = go.Figure(go.Indicator(
    mode="gauge+number",
    value=spo2,
    title={'text': "SpO₂"},
    gauge={
        'axis': {'range': [0,100]},
        'steps':[
            {'range':[0,90],'color':"red"},
            {'range':[90,95],'color':"yellow"},
            {'range':[95,100],'color':"green"}
        ]
    }
))

st.plotly_chart(gauge,use_container_width=True)

# ==========================
# DRIVER LOCATION
# ==========================

st.subheader("Driver Location")

map_df = pd.DataFrame({
    "lat":[lat],
    "lon":[lon]
})

st.map(map_df)

# ==========================
# NAVIGATION LINK
# ==========================

st.subheader("Emergency Navigation")

map_link = f"https://maps.google.com/?q={lat},{lon}"

st.markdown(f"[Open Location in Google Maps]({map_link})")

# ==========================
# SYSTEM STATUS
# ==========================

st.subheader("System Status")

if USE_HARDWARE:

    st.write("Mode: Hardware Sensors Active")

else:

    st.write("Mode: Demo Simulation")

st.write("GPS Module: Connected")
st.write("Vital Sensors: Active")
st.write("Emergency SMS System: Ready")