# 🏠 Smart Home Security System

A smart home security system simulator built with **Python**, **MQTT**, **SQLite** and **Docker**.  
This project demonstrates an **event-driven IoT architecture** using the publish/subscribe messaging model.

---

## Overview

The system simulates a home security environment with virtual sensors, an actuator (siren relay), centralized decision logic with a local database, and a graphical user interface.

All components are **decoupled** and communicate **only through MQTT topics**, similar to real-world IoT systems.

---

## Architecture

- **Sensor Emulator** publishes motion, door and DHT (temperature / humidity) data
- **Siren Relay Emulator** (actuator) turns the siren ON / OFF on command
- **Data Manager** stores every message in SQLite, processes the data and sends INFO / WARNING / ALARM messages
- **GUI Application** controls the system and shows live data and the alert status window
- **MQTT Broker (Mosquitto)** acts as the communication layer

**Runtime locations:**
- Broker, sensors, siren relay and Data Manager run in Docker containers
- GUI Application runs on the host machine

---

## Components (project requirements)

| Requirement | File |
|---|---|
| a. Emulators (3 types) | `sensor_emulator.py`: Motion_PIR + Magnetic_Door (event sensors), DHT (data producer); `actuator_emulator.py`: Siren relay (actuator) |
| b. Data manager app | `data_manager.py`: collects data from the broker, writes it to the DB, sends Warning / Alarm messages |
| c. Main GUI app | `gui_app.py`: live sensor data + Info / Warning / Alarm status window + DB history |
| d. Local DB | `database.py`: SQLite file `data/security.db` (tables `sensor_events`, `alerts`) |

Shared settings (broker, topics, thresholds) are in `config.py`.

### Rules in the Data Manager
- System **ARMED** + Motion / Door **ALERT** → `ALARM` (INTRUSION_DETECTED) + siren **ON**
- Temperature > 45 °C → `WARNING`
- Temperature > 60 °C → `ALARM` (FIRE_DETECTED) + siren **ON**
- ARM / DISARM → `INFO` (DISARM also turns the siren **OFF**)

---

## MQTT Topics

| Topic | Description |
|------|------------|
| `home/security/sensors` | Sensor data (motion, door, DHT) |
| `home/security/control` | Control commands (ARM / DISARM) |
| `home/security/alerts` | INFO / WARNING / ALARM messages |
| `home/security/actuators/siren` | Commands to the siren relay (ON / OFF) |
| `home/security/actuators/siren/status` | Siren relay state |

---

## Getting Started

### 1. Start backend services
```bash
docker compose up --build
```
This starts: Mosquitto broker, sensor emulator, siren relay emulator, Data Manager.

### 2. Run the GUI application
```bash
pip install paho-mqtt==1.6.1
cd src
python gui_app.py
```
⚠️ Ensure Docker is running and all containers are up before starting the GUI.

### Running without Docker (optional)
With a local Mosquitto broker on `localhost:1883`, run each file from `src` in its own terminal:
`python data_manager.py`, `python sensor_emulator.py`, `python actuator_emulator.py`, `python gui_app.py`.

---

## Requirements
- Python 3.9+
- Docker & Docker Compose
- Python packages: `paho-mqtt==1.6.1`, `tkinter` (built in), `sqlite3` (built in)

## Key Concepts Demonstrated
- MQTT publish/subscribe messaging
- Event-driven architecture
- Data storage in a local database (SQLite)
- Service decoupling and Docker networking
- IoT system simulation (sensors + actuator)
