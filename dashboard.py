"""
dashboard.py
Subscribes to the MQTT broker and displays live machine data
on a Streamlit monitoring dashboard.
"""

import json
import time
import threading
import streamlit as st
import paho.mqtt.client as mqtt
import config

st.set_page_config(
    page_title="Industrial Machine Monitor",
    page_icon="🏭",
    layout="centered",
)


class SharedState:
    """Thread-safe container to store the latest MQTT data."""
    def __init__(self):
        self.lock = threading.Lock()
        self.mqtt_status = "Disconnected"
        self.data = {
            "machine_id": config.MACHINE_ID,
            "temperature": 0.0,
            "pressure": 0.0,
            "speed": 0,
            "machine_status": "WAITING FOR DATA...",
            "opcua_status": "Disconnected",
            "timestamp": "--:--:--",
        }


@st.cache_resource
def start_mqtt_subscriber():
    """Starts the MQTT subscriber once and keeps it alive across Streamlit reruns."""
    state = SharedState()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="streamlit_dashboard")

    def on_connect(client, userdata, flags, reason_code, properties):
        with state.lock:
            if reason_code == 0:
                state.mqtt_status = "Connected"
                client.subscribe(config.MQTT_TOPIC)
            else:
                state.mqtt_status = "Disconnected"

    def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
        with state.lock:
            state.mqtt_status = "Disconnected"

    def on_message(client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
            with state.lock:
                state.data = payload
        except json.JSONDecodeError:
            pass

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    try:
        client.connect(config.MQTT_BROKER, config.MQTT_PORT, keepalive=60)
        client.loop_start()
    except Exception:
        with state.lock:
            state.mqtt_status = "Disconnected"

    return state


# Initialize background MQTT listener
shared_state = start_mqtt_subscriber()

# Dashboard Header
st.title("🏭 INDUSTRIAL MACHINE MONITOR")
st.divider()

# Live updating placeholder (no pandas/pyarrow needed)
placeholder = st.empty()

while True:
    with shared_state.lock:
        data = shared_state.data.copy()
        mqtt_status = shared_state.mqtt_status

    with placeholder.container():
        st.subheader(f"Machine ID: {data['machine_id']}")
        st.caption(f"Last Updated: {data['timestamp']}")

        col1, col2, col3 = st.columns(3)
        col1.metric(label="Temperature", value=f"{data['temperature']}°C")
        col2.metric(label="Pressure", value=f"{data['pressure']} PSI")
        col3.metric(label="Speed", value=f"{data['speed']} RPM")

        st.divider()

        status = data["machine_status"]
        if status == "RUNNING":
            st.success(f"**Machine Status:** {status}")
        elif "WARNING" in status:
            st.warning(f"**Machine Status:** {status}")
        else:
            st.error(f"**Machine Status:** {status}")

        st.markdown("### System Connections")
        c1, c2 = st.columns(2)
        c1.info(f"**MQTT Status:** {mqtt_status}")
        c2.info(f"**OPC UA Status:** {data['opcua_status']}")

    time.sleep(1)