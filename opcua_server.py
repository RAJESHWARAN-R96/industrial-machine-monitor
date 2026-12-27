"""
opcua_server.py
Simulates a factory machine generating Temperature, Pressure, Speed, and Status,
and exposes them through an OPC UA server.
"""

import asyncio
import random
import logging
from asyncua import Server
import config

# Configure clean logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - [OPC UA SERVER] - %(message)s")
logger = logging.getLogger(__name__)


async def main():
    # 1. Initialize the OPC UA Server
    server = Server()
    await server.init()
    server.set_endpoint(config.OPCUA_ENDPOINT)
    server.set_server_name("Industrial Machine Simulator")

    # 2. Register a custom namespace (like a folder name for our machine)
    idx = await server.register_namespace(config.OPCUA_NAMESPACE)

    # 3. Create the Machine Object inside the OPC UA Server
    objects = server.nodes.objects
    machine = await objects.add_object(idx, f"Machine_{config.MACHINE_ID}")

    # 4. Add Variables (Sensors) to the Machine
    temp_node = await machine.add_variable(idx, "Temperature", 70.0)
    pressure_node = await machine.add_variable(idx, "Pressure", 20.0)
    speed_node = await machine.add_variable(idx, "Speed", 1500)
    status_node = await machine.add_variable(idx, "Status", "RUNNING")

    # Allow clients to read these variables
    await temp_node.set_writable()
    await pressure_node.set_writable()
    await speed_node.set_writable()
    await status_node.set_writable()

    logger.info(f"Starting OPC UA Server at {config.OPCUA_ENDPOINT}")

    # 5. Start the server and continuously generate fake sensor data
    async with server:
        temperature = 75.0
        pressure = 20.0
        speed = 1500

        while True:
            # Simulate realistic small fluctuations
            temperature = round(max(50.0, min(105.0, temperature + random.uniform(-1.5, 1.5))), 1)
            pressure = round(max(10.0, min(40.0, pressure + random.uniform(-0.8, 0.8))), 1)
            speed = int(max(0, min(2000, speed + random.randint(-25, 25))))

            # Determine machine status based on temperature
            if temperature > 95.0:
                status = "WARNING (OVERHEAT)"
            elif speed == 0:
                status = "STOPPED"
            else:
                status = "RUNNING"

            # Write new values to the OPC UA server nodes
            await temp_node.write_value(temperature)
            await pressure_node.write_value(pressure)
            await speed_node.write_value(speed)
            await status_node.write_value(status)

            logger.info(
                f"Machine {config.MACHINE_ID} | Temp: {temperature}°C | "
                f"Pressure: {pressure} PSI | Speed: {speed} RPM | Status: {status}"
            )

            await asyncio.sleep(config.UPDATE_INTERVAL)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("OPC UA Server stopped by user.")