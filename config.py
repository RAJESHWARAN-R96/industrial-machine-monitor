"""
config.py
Central configuration file so all scripts use the exact same settings.
"""

# Machine Identification
MACHINE_ID = "M001"

# OPC UA Server Settings
OPCUA_ENDPOINT = "opc.tcp://127.0.0.1:4840/freeopcua/server/"
OPCUA_NAMESPACE = "http://factory.monitor.local"

# MQTT Broker Settings (Local Mosquitto)
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = f"ravi_factory_monitor/{MACHINE_ID}/telemetry"

# Update Interval (in seconds)
UPDATE_INTERVAL = 1.0