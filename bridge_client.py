"""
bridge_client.py
Connects to the OPC UA server, reads machine sensor values,
and publishes them as JSON messages to the Mosquitto MQTT broker.
"""

import asyncio
import json
import logging
from datetime import datetime
from asyncua import Client
import paho.mqtt.client as mqtt
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - [BRIDGE] - %(message)s")
logger = logging.getLogger(__name__)


def create_mqtt_client():
    """Creates and connects an MQTT client using Paho MQTT v2."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="opcua_mqtt_bridge")

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            logger.info(f"Connected to MQTT Broker at {config.MQTT_BROKER}:{config.MQTT_PORT}")
        else:
            logger.error(f"MQTT Connection failed with code: {reason_code}")

    client.on_connect = on_connect
    client.connect(config.MQTT_BROKER, config.MQTT_PORT, keepalive=60)
    client.loop_start()  # Runs network loop in a background thread
    return client


async def main():
    mqtt_client = create_mqtt_client()

    while True:
        try:
            logger.info(f"Connecting to OPC UA Server at {config.OPCUA_ENDPOINT}...")
            async with Client(url=config.OPCUA_ENDPOINT) as opc_client:
                logger.info("Connected to OPC UA Server!")

                # Find our custom namespace index
                idx = await opc_client.get_namespace_index(config.OPCUA_NAMESPACE)

                # Locate the Machine object and its sensor nodes
                machine_node = await opc_client.nodes.objects.get_child_from_string(f"{idx}:Machine_{config.MACHINE_ID}")
                temp_node = await machine_node.get_child_from_string(f"{idx}:Temperature")
                pressure_node = await machine_node.get_child_from_string(f"{idx}:Pressure")
                speed_node = await machine_node.get_child_from_string(f"{idx}:Speed")
                status_node = await machine_node.get_child_from_string(f"{idx}:Status")

                # Continuously read from OPC UA and publish to MQTT
                while True:
                    payload = {
                        "machine_id": config.MACHINE_ID,
                        "temperature": await temp_node.read_value(),
                        "pressure": await pressure_node.read_value(),
                        "speed": await speed_node.read_value(),
                        "machine_status": await status_node.read_value(),
                        "opcua_status": "Connected",
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                    }

                    # Convert dictionary to JSON string and publish to MQTT
                    mqtt_client.publish(config.MQTT_TOPIC, json.dumps(payload))
                    logger.info(f"Published to MQTT [{config.MQTT_TOPIC}]: {payload}")

                    await asyncio.sleep(config.UPDATE_INTERVAL)

        except Exception as e:
            logger.warning(f"OPC UA connection lost or unavailable: {e}")

            # Notify dashboard that OPC UA is disconnected
            offline_payload = {
                "machine_id": config.MACHINE_ID,
                "temperature": 0.0,
                "pressure": 0.0,
                "speed": 0,
                "machine_status": "OFFLINE",
                "opcua_status": "Disconnected",
                "timestamp": datetime.now().strftime("%H:%M:%S"),
            }
            mqtt_client.publish(config.MQTT_TOPIC, json.dumps(offline_payload))

            logger.info("Retrying OPC UA connection in 3 seconds...")
            await asyncio.sleep(3)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bridge stopped by user.")