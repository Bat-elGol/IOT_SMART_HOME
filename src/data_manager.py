import paho.mqtt.client as mqtt
import json
import time

from config import (MQTT_BROKER, MQTT_PORT, TOPIC_SENSORS, TOPIC_CONTROL, TOPIC_ALERTS,
                    TOPIC_SIREN_CMD, TEMP_WARNING, TEMP_ALARM)
import database as db


class DataManager:
    """Collects data from the broker, writes it to the local DB (SQLite),
    processes the messages and sends INFO / WARNING / ALARM messages."""

    def __init__(self):
        self.is_armed = False
        self.conn = db.get_connection()
        self.client = mqtt.Client("DataManager")
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("Successfully connected to MQTT Broker")
            self.client.subscribe(TOPIC_SENSORS)
            self.client.subscribe(TOPIC_CONTROL)
        else:
            print(f"Connection failed with code {rc}")

    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except ValueError:
            print(f"Bad message on {msg.topic}: {msg.payload!r}")
            return

        if msg.topic == TOPIC_CONTROL:
            new_state = payload.get("state")
            if new_state == "ARM":
                self.is_armed = True
                print(">>> System ARMED")
                self.send_alert("INFO", "GUI", "System ARMED")
            elif new_state == "DISARM":
                self.is_armed = False
                print(">>> System DISARMED")
                self.set_siren("OFF")
                self.send_alert("INFO", "GUI", "System DISARMED, siren OFF")

        elif msg.topic == TOPIC_SENSORS:
            sensor_type = payload.get("type")
            status = payload.get("status")

            if sensor_type == "DHT":
                temperature = payload.get("temperature")
                humidity = payload.get("humidity")
                db.add_sensor_event(self.conn, sensor_type, status, temperature, humidity)
                print(f"Log: DHT temperature={temperature} humidity={humidity}")
                self.check_temperature(temperature)
            else:
                db.add_sensor_event(self.conn, sensor_type, status)
                print(f"Log: Sensor {sensor_type} reported {status}")
                if self.is_armed and status == "ALERT":
                    self.trigger_alarm(sensor_type)

    def check_temperature(self, temperature):
        if temperature is None:
            return
        if temperature > TEMP_ALARM:
            self.send_alert("ALARM", "DHT", f"FIRE: temperature {temperature} C", event="FIRE_DETECTED")
            self.set_siren("ON")
        elif temperature > TEMP_WARNING:
            self.send_alert("WARNING", "DHT", f"High temperature {temperature} C")

    def trigger_alarm(self, sensor_source):
        self.send_alert("ALARM", sensor_source, f"Intrusion detected by {sensor_source}", event="INTRUSION_DETECTED")
        self.set_siren("ON")
        print(f"!!! ALARM TRIGGERED by {sensor_source} !!!")

    def send_alert(self, level, source, message, event=None):
        """level: INFO / WARNING / ALARM"""
        db.add_alert(self.conn, level, source, message)
        alert_msg = {
            "level": level,
            "event": event or level,
            "source": source,
            "message": message,
            "timestamp": time.ctime(),
            "action": "SIREN_ON" if level == "ALARM" else "NONE",
        }
        self.client.publish(TOPIC_ALERTS, json.dumps(alert_msg))
        print(f"[{level}] {message}")

    def set_siren(self, command):
        self.client.publish(TOPIC_SIREN_CMD, json.dumps({"command": command}))

    def run(self):
        while True:
            try:
                self.client.connect(MQTT_BROKER, MQTT_PORT)
                self.client.loop_forever()
            except Exception as e:
                print(f"Error: {e}. Retrying in 3 seconds...")
                time.sleep(3)


if __name__ == "__main__":
    manager = DataManager()
    manager.run()
