import os

# Broker address: "mosquitto" inside Docker, "localhost" on the host machine
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

# MQTT topics
TOPIC_SENSORS = "home/security/sensors"          # motion, door and DHT sensor data
TOPIC_CONTROL = "home/security/control"          # ARM / DISARM commands from the GUI
TOPIC_ALERTS = "home/security/alerts"            # INFO / WARNING / ALARM messages
TOPIC_SIREN_CMD = "home/security/actuators/siren"          # ON / OFF commands to the siren relay
TOPIC_SIREN_STATUS = "home/security/actuators/siren/status"  # siren relay reports its state

# Local database (SQLite)
DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "security.db"))

# Thresholds for the DHT sensor
TEMP_WARNING = 45.0   # above this: WARNING (possible fire)
TEMP_ALARM = 60.0     # above this: ALARM (fire)
