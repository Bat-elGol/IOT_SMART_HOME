import paho.mqtt.client as mqtt
import json
import time
import random

from config import MQTT_BROKER, MQTT_PORT, TOPIC_SENSORS


class SensorEmulator:
    """Emulates the home sensors:
    - Motion_PIR and Magnetic_Door: event sensors (OK / ALERT)
    - DHT: data producer (temperature and humidity)
    """

    def __init__(self):
        self.client = mqtt.Client("SensorEmulator-" + str(random.randint(1, 100000)))
        self.temperature = 24.0

    def connect(self):
        while True:
            try:
                self.client.connect(MQTT_BROKER, MQTT_PORT)
                self.client.loop_start()
                print(f"Connected to MQTT Broker at {MQTT_BROKER}")
                return
            except Exception as e:
                print(f"Failed to connect: {e}. Retrying in 3 seconds...")
                time.sleep(3)

    def publish(self, payload):
        payload["timestamp"] = time.time()
        payload["location"] = "Main Entrance"
        self.client.publish(TOPIC_SENSORS, json.dumps(payload))
        print(f" [Sensor] {payload}")

    def publish_sensor_data(self, sensor_type, status):
        """שליחת נתוני חיישן בפורמט JSON"""
        self.publish({"type": sensor_type, "status": status})

    def publish_dht(self):
        """שליחת טמפרטורה ולחות מחיישן DHT"""
        # usually small changes, sometimes a jump up (to test WARNING / ALARM)
        if random.random() < 0.08:
            self.temperature = random.choice([50.0, 65.0])
        else:
            self.temperature = round(max(20.0, min(30.0, self.temperature + random.uniform(-0.5, 0.5))), 1)
        humidity = round(random.uniform(40, 60), 1)
        self.publish({"type": "DHT", "status": "DATA", "temperature": self.temperature, "humidity": humidity})
        if self.temperature > 30:
            self.temperature = 24.0  # back to normal after the jump

    def run_simulation(self):
        """סימולציה של אירועי אבטחה אקראיים"""
        sensors = ["Motion_PIR", "Magnetic_Door"]

        while True:
            selected_sensor = random.choice(sensors)
            current_status = "ALERT" if random.random() < 0.2 else "OK"
            self.publish_sensor_data(selected_sensor, current_status)
            self.publish_dht()

            time.sleep(5)


if __name__ == "__main__":
    emulator = SensorEmulator()
    emulator.connect()
    print("Starting Sensor Simulation... (Press Ctrl+C to stop)")
    emulator.run_simulation()
