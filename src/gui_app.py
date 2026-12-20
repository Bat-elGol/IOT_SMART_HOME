import tkinter as tk
from tkinter import messagebox
import paho.mqtt.client as mqtt
import json
import os
import queue
import random

from config import (MQTT_BROKER, MQTT_PORT, TOPIC_SENSORS, TOPIC_CONTROL, TOPIC_ALERTS,
                    TOPIC_SIREN_STATUS, DB_PATH)
import database as db

BG = "#2c3e50"
PANEL = "#34495e"
LEVEL_COLORS = {"INFO": "#5dade2", "WARNING": "#f1c40f", "ALARM": "#e74c3c"}


class SecurityGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Home Security Dashboard")
        self.root.geometry("760x600")
        self.root.configure(bg=BG)
        self.events = queue.Queue()  # MQTT thread -> GUI thread

        tk.Label(root, text="Security System Control", font=("Arial", 18, "bold"), fg="white", bg=BG).pack(pady=10)

        # ---- Control ----
        control = tk.Frame(root, bg=BG)
        control.pack(pady=5)
        tk.Button(control, text="ARM SYSTEM", command=self.arm_system, bg="#e74c3c", fg="white",
                  font=("Arial", 12, "bold"), width=15).grid(row=0, column=0, padx=10)
        tk.Button(control, text="DISARM SYSTEM", command=self.disarm_system, bg="#27ae60", fg="white",
                  font=("Arial", 12, "bold"), width=15).grid(row=0, column=1, padx=10)
        tk.Button(control, text="DB HISTORY", command=self.show_history, bg="#5d6d7e", fg="white",
                  font=("Arial", 12, "bold"), width=15).grid(row=0, column=2, padx=10)

        self.status_label = tk.Label(root, text="System Status: Connecting...", font=("Arial", 12), fg="#ecf0f1", bg=BG)
        self.status_label.pack(pady=8)

        # ---- Live sensor data ----
        data = tk.LabelFrame(root, text=" Live sensor data ", font=("Arial", 11, "bold"), fg="white", bg=PANEL, padx=10, pady=8)
        data.pack(fill="x", padx=20, pady=5)
        self.values = {}
        for i, (key, title) in enumerate([("temperature", "Temperature"), ("humidity", "Humidity"),
                                          ("Motion_PIR", "Motion sensor"), ("Magnetic_Door", "Door sensor"),
                                          ("siren", "Siren relay")]):
            tk.Label(data, text=title, font=("Arial", 10), fg="#aeb6bf", bg=PANEL).grid(row=0, column=i, padx=12)
            lbl = tk.Label(data, text="--", font=("Arial", 14, "bold"), fg="white", bg=PANEL)
            lbl.grid(row=1, column=i, padx=12)
            self.values[key] = lbl

        # ---- Info / Warning / Alarm window ----
        alerts = tk.LabelFrame(root, text=" Info / Warning / Alarm status ", font=("Arial", 11, "bold"), fg="white", bg=PANEL, padx=10, pady=8)
        alerts.pack(fill="both", expand=True, padx=20, pady=10)
        self.log_list = tk.Listbox(alerts, height=12, bg="#1b2631", fg="white", font=("Consolas", 10))
        self.log_list.pack(fill="both", expand=True)

        self.client = mqtt.Client("SecurityGUI-" + str(random.randint(1, 100000)))
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        try:
            self.client.connect(MQTT_BROKER, MQTT_PORT)
            self.client.loop_start()
        except Exception:
            self.status_label.config(text="Status: Broker Offline", fg="red")

        self.root.after(200, self.process_events)

    # ---------- MQTT (runs in the MQTT thread) ----------
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            client.subscribe([(TOPIC_ALERTS, 0), (TOPIC_SENSORS, 0), (TOPIC_SIREN_STATUS, 0)])
            self.events.put(("status", "System Status: Ready (connected)", "#ecf0f1"))

    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except ValueError:
            return
        self.events.put((msg.topic, payload))

    # ---------- GUI updates (runs in the Tkinter thread) ----------
    def process_events(self):
        while not self.events.empty():
            item = self.events.get()
            if item[0] == "status":
                self.status_label.config(text=item[1], fg=item[2])
            elif item[0] == TOPIC_SENSORS:
                self.update_sensor(item[1])
            elif item[0] == TOPIC_SIREN_STATUS:
                state = item[1].get("state", "--")
                self.values["siren"].config(text=state, fg="#e74c3c" if state == "ON" else "#2ecc71")
            elif item[0] == TOPIC_ALERTS:
                self.show_alert(item[1])
        self.root.after(200, self.process_events)

    def update_sensor(self, payload):
        sensor = payload.get("type")
        if sensor == "DHT":
            self.values["temperature"].config(text=f"{payload.get('temperature')} °C")
            self.values["humidity"].config(text=f"{payload.get('humidity')} %")
        elif sensor in self.values:
            status = payload.get("status")
            self.values[sensor].config(text=status, fg="#e74c3c" if status == "ALERT" else "#2ecc71")

    def show_alert(self, payload):
        level = payload.get("level", "ALARM")
        text = f"[{level}] {payload.get('timestamp', '')}  {payload.get('message', payload.get('event'))}"
        self.log_list.insert(0, text)
        self.log_list.itemconfig(0, fg=LEVEL_COLORS.get(level, "white"))
        if level == "ALARM":
            messagebox.showwarning("SECURITY ALERT", payload.get("message", "Alarm!"))

    def arm_system(self):
        self.client.publish(TOPIC_CONTROL, json.dumps({"state": "ARM"}))
        self.status_label.config(text="System Status: ARMED", fg="#e74c3c")

    def disarm_system(self):
        self.client.publish(TOPIC_CONTROL, json.dumps({"state": "DISARM"}))
        self.status_label.config(text="System Status: DISARMED", fg="#27ae60")

    def show_history(self):
        """Reads the last records from the local database (SQLite)."""
        if not os.path.exists(DB_PATH):
            messagebox.showinfo("DB history", "No database yet. Start the Data Manager first.")
            return
        conn = db.get_connection(DB_PATH)
        win = tk.Toplevel(self.root)
        win.title("Database history (last 10 records)")
        win.configure(bg=BG)
        box = tk.Listbox(win, width=95, height=24, bg="#1b2631", fg="white", font=("Consolas", 10))
        box.pack(padx=10, pady=10)
        box.insert("end", "--- ALERTS ---")
        for ts, level, source, message in db.last_alerts(conn):
            box.insert("end", f"{ts}  [{level}]  {source}: {message}")
        box.insert("end", "", "--- SENSOR EVENTS ---")
        for ts, sensor, status, temp, hum in db.last_sensor_events(conn):
            extra = f"  {temp} C  {hum} %" if temp is not None else ""
            box.insert("end", f"{ts}  {sensor}: {status}{extra}")
        conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = SecurityGUI(root)
    root.mainloop()
