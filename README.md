# 🏭 Industrial Machine Monitoring System (IIoT)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![OPC UA](https://img.shields.io/badge/Protocol-OPC%20UA-00599C)
![MQTT](https://img.shields.io/badge/Protocol-MQTT-660066)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

A real-time **Industrial Internet of Things (IIoT)** monitoring system built with **Python, OPC UA (`asyncua`), MQTT (`paho-mqtt`), and Streamlit**.

This project simulates a smart factory machine on the shop floor, exposes its live sensor telemetry through an industrial **OPC UA server**, bridges that data via an **IoT Edge Gateway** to an **MQTT broker**, and visualizes live operational health on a **Streamlit web dashboard**.

---

## 📑 Table of Contents

1. [Project Overview](#-project-overview)
2. [System Architecture](#-system-architecture)
3. [Why OPC UA + MQTT?](#-why-opc-ua--mqtt)
4. [Key Features](#-key-features)
5. [Tech Stack](#-tech-stack)
6. [Project Structure](#-project-structure)
7. [Telemetry Data Format (JSON)](#-telemetry-data-format-json)
8. [Prerequisites](#-prerequisites)
9. [Installation & Setup](#-installation--setup)
10. [How to Run](#-how-to-run)
11. [Example Output](#-example-output)
12. [Troubleshooting](#-troubleshooting)
13. [Cloud Deployment (Streamlit Community Cloud)](#-cloud-deployment-streamlit-community-cloud)
14. [Future Enhancements](#-future-enhancements)

---

## 🎯 Project Overview

In modern **Industry 4.0** environments, factory machines (PLCs, CNC mills, hydraulic presses, turbines) communicate using industrial protocols like **OPC UA**, while cloud platforms and web dashboards rely on lightweight messaging protocols like **MQTT**.

This project demonstrates a complete **OT-to-IT (Operational Technology to Information Technology)** data pipeline:
* **Simulates** a factory machine (`M001`) producing live **Temperature (°C)**, **Pressure (PSI)**, and **Speed (RPM)** readings.
* **Evaluates** machine operating state automatically (`RUNNING`, `WARNING (OVERHEAT)`, `STOPPED`, `OFFLINE`).
* **Decouples** data generation from visualization using a publish/subscribe architecture.
* **Monitors** both machine telemetry and protocol connection health in real time.

---

## 📐 System Architecture

```text
┌─────────────────────────────────────────┐
│     1. SIMULATED FACTORY MACHINE        │
│            (opcua_server.py)            │
│  • Generates Temp, Pressure, Speed      │
│  • Evaluates RUNNING / OVERHEAT status  │
└────────────────────┬────────────────────┘
                     │  OPC UA (opc.tcp://127.0.0.1:4840)
                     ▼
┌─────────────────────────────────────────┐
│     2. IOT EDGE GATEWAY / BRIDGE        │
│           (bridge_client.py)            │
│  • Connects as OPC UA Client            │
│  • Reads sensor nodes every 1 second    │
│  • Packs data into JSON payload         │
│  • Auto-reconnects on failure           │
└────────────────────┬────────────────────┘
                     │  MQTT Publish (Port 1883)
                     ▼
┌─────────────────────────────────────────┐
│            3. MQTT BROKER               │
│       (Mosquitto / HiveMQ Cloud)        │
│  • Routes topic messages to subscribers │
└────────────────────┬────────────────────┘
                     │  MQTT Subscribe
                     ▼
┌─────────────────────────────────────────┐
│     4. LIVE MONITORING DASHBOARD        │
│             (dashboard.py)              │
│  • Background MQTT listener thread      │
│  • Thread-safe shared state             │
│  • Live 1-second UI refresh (Streamlit) │
└─────────────────────────────────────────┘
