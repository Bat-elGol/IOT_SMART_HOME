import paho.mqtt.client as mqtt
import json
import time
import random

from config import MQTT_BROKER, MQTT_PORT, TOPIC_SIREN_CMD, TOPIC_SIREN_STATUS


class SirenRelay:
    """Emulates an actuator: a relay that turns the house siren ON / OFF."""

    def __init__(self):
        self.state = "OFF"
        self.client = mqtt.Client("SirenRelay-" + str(random.randint(1, 100000)))
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("Siren relay connected to MQTT Broker")
            self.client.subscribe(TOPIC_SIREN_CMD)
            self.report_state()
        else:
            print(f"Connection failed with code {rc}")

    def on_message(self, client, userdata, msg):
        payload = json.loads(msg.payload.decode())
        command = payload.get("command")
        if command in ("ON", "OFF") and command != self.state:
            self.state = command
            print(f">>> SIREN {self.state}")
            self.report_state()

    def report_state(self):
        status = {"device": "Siren_Relay", "state": self.state, "timestamp": time.time()}
        self.client.publish(TOPIC_SIREN_STATUS, json.dumps(status), retain=True)

    def run(self):
        while True:
            try:
                self.client.connect(MQTT_BROKER, MQTT_PORT)
                self.client.loop_forever()
            except Exception as e:
                print(f"Error: {e}. Retrying in 3 seconds...")
                time.sleep(3)


if __name__ == "__main__":
    SirenRelay().run()
