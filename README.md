# 🏠 Smart Home Security System – IoT Project 🏠 

An IoT security system for a smart home. Virtual sensors report what happens in the house, a central manager decides when to raise an alarm and saves everything to a database, a siren relay reacts to alarms, and a desktop dashboard lets the owner arm the system and watch it live.  
Every part is a separate program, and they talk to each other **only through MQTT**.

---

## What the system does

- 🚶 **Detects intrusions** – motion and door sensors report `OK` / `ALERT`; when the house is armed, an alert becomes an alarm
- 🌡️ **Monitors temperature and humidity** – a DHT sensor reports readings; high values raise a warning, very high values raise a fire alarm
- 🔊 **Controls a siren** – an actuator (relay) turns the siren ON for any alarm and OFF when the system is disarmed
- 🗄️ **Keeps a history** – every sensor reading and every alert is stored in a SQLite database
- 🖥️ **Shows everything live** – a dashboard with ARM / DISARM buttons, live sensor values, siren state, a color-coded alert log and the database history

---

## Architecture

```mermaid
flowchart LR
    S["Sensor Emulator<br/>Motion · Door · DHT"] -- sensors --> B(("MQTT Broker<br/>Mosquitto"))
    B -- "sensors, control" --> M["Data Manager"]
    M --> DB[("SQLite DB")]
    M -- "alerts, siren commands" --> B
    B -- "siren ON/OFF" --> R["Siren Relay<br/>(actuator)"]
    R -- "siren status" --> B
    B -- "alerts, sensors, siren status" --> G["GUI Dashboard"]
    G -- "ARM / DISARM" --> B
```

The broker, sensors, siren relay and Data Manager run in **Docker** containers. The GUI runs on the host computer, because it opens a window on the screen.

---

## Components

| Part | File | Role |
|---|---|---|
| Emulator – sensors | `src/sensor_emulator.py` | Every 5 s publishes a Motion_PIR or Magnetic_Door event (`OK` / `ALERT`) and a DHT reading (temperature, humidity) |
| Emulator – actuator | `src/actuator_emulator.py` | Siren relay: receives `ON` / `OFF` commands and reports its state |
| Data manager | `src/data_manager.py` | Subscribes to sensors and control, saves every message to the DB, applies the rules, publishes alerts and siren commands |
| Local database | `src/database.py` | SQLite file `data/security.db` with tables `sensor_events` and `alerts` |
| Main GUI | `src/gui_app.py` | Tkinter dashboard: ARM / DISARM, live data, Info / Warning / Alarm window, DB HISTORY |
| Settings | `src/config.py` | Broker address, topic names, temperature thresholds, DB path |

---

## Course requirements

| Requirement | Where it is implemented |
|---|---|
| a. At least three types of emulators | Event sensors (Motion_PIR, Magnetic_Door) and a data producer (DHT) in `sensor_emulator.py`; an actuator (siren relay) in `actuator_emulator.py` |
| b. Data manager app | `data_manager.py` – collects data from the broker, writes it to the DB, processes the messages and sends Warning / Alarm messages |
| c. Main GUI app | `gui_app.py` – live sensor data, siren state and the Info / Warning / Alarm status window |
| d. Local DB | `database.py` – SQLite (`data/security.db`) |

---

## Alarm rules

| Condition | Level | Action |
|---|---|---|
| User presses ARM or DISARM | `INFO` | DISARM also turns the siren OFF |
| System armed **and** motion / door sensor sends `ALERT` | `ALARM` – intrusion | Siren ON |
| Temperature above 45 °C | `WARNING` | – |
| Temperature above 60 °C | `ALARM` – fire | Siren ON |

In the dashboard, `INFO` lines are blue, `WARNING` lines are yellow and `ALARM` lines are red with a popup window.

---

## MQTT topics

All topics start with `home/security/`. Messages are JSON.

| Topic | From | To | Example |
|---|---|---|---|
| `sensors` | Sensor Emulator | Data Manager, GUI | `{"type": "DHT", "temperature": 24.4, "humidity": 42.5}` |
| `control` | GUI | Data Manager | `{"state": "ARM"}` |
| `alerts` | Data Manager | GUI | `{"level": "ALARM", "event": "INTRUSION_DETECTED", "source": "Motion_PIR"}` |
| `actuators/siren` | Data Manager | Siren Relay | `{"command": "ON"}` |
| `actuators/siren/status` | Siren Relay | GUI | `{"device": "Siren_Relay", "state": "ON"}` |

---

## How to run

**Requirements:** Docker Desktop, Python 3.9+ with `paho-mqtt==1.6.1` (Tkinter and SQLite come with Python).

1. Start the broker, emulators and Data Manager:
   ```bash
   docker compose up --build
   ```
2. In a second terminal, start the dashboard:
   ```bash
   pip install paho-mqtt==1.6.1
   cd src
   python gui_app.py
   ```
3. Press **ARM SYSTEM** and wait for an alarm, then **DISARM SYSTEM**, then **DB HISTORY** to see the saved data.

---

## Project structure

```
IOT_SMART_HOME/
├── docker-compose.yml     # broker + sensors + siren relay + data manager
├── Dockerfile             # Python image for the services
├── mosquitto.conf         # broker settings (port 1883)
├── requirements.txt       # paho-mqtt==1.6.1
└── src/
    ├── config.py
    ├── sensor_emulator.py
    ├── actuator_emulator.py
    ├── data_manager.py
    ├── database.py
    └── gui_app.py
```

The database file is created automatically in `data/security.db` the first time the Data Manager runs.

---

## Technologies

Python · MQTT (paho-mqtt) · Eclipse Mosquitto · Docker Compose · SQLite · Tkinter
