import os
import sys
import time
import threading
import asyncio
import websockets
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from django.core.wsgi import get_wsgi_application
import snap7
from snap7.util import get_bool, get_real
import struct
import re
import django
import tzlocal  # For local timezone

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
print("sys.path:", sys.path)

# Set the Django settings module environment variable
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PLC.settings')

# Initialize Django application
application = get_wsgi_application()
from Dataextraction.models import PLCData, HistoricalData, ToggleData

class PLCDataExtractor:
    def __init__(self, ip, rack=0, slot=1):
        self.ip = ip
        self.rack = rack
        self.slot = slot
        self.plc = snap7.client.Client()
        self.connect_to_plc()
        self.clients = set()
        self.latest_data = {}
        self.data_lock = threading.Lock()
        self.running = True
        self.last_periodic_save = None

    def connect_to_plc(self):
        try:
            self.plc.connect(self.ip, self.rack, self.slot)
            if self.plc.get_connected():
                print(f"✅ Connected to PLC: {self.ip}")
            else:
                print(f"❌ Failed to connect to PLC: {self.ip}")
                exit()
        except Exception as e:
            print(f"⚠️ Connection Error: {e}")
            self.retry_connection()

    def retry_connection(self):
        attempt = 0
        while True:
            attempt += 1
            time.sleep(5)
            try:
                self.plc.connect(self.ip, self.rack, self.slot)
                if self.plc.get_connected():
                    print(f"✅ Reconnected to PLC: {self.ip} after {attempt} attempts")
                    return
            except Exception as e:
                print(f"⚠️ Retry {attempt} failed: {e}")

    def read_float(self, db_number, start_address):
        try:
            data = self.plc.db_read(db_number, start_address, 4)
            return get_real(data, 0)
        except Exception as e:
            print(f"⚠️ Error reading float from DB{db_number} at {start_address}: {e}")
            return None

    def read_bool(self, db_number, byte_address, bit_position):
        try:
            data = self.plc.db_read(db_number, byte_address, 1)
            return 1 if get_bool(data, 0, bit_position) else 0  # Return 1 or 0 instead of True/False
        except Exception as e:
            print(f"⚠️ Error reading bool from DB{db_number} at {byte_address}.{bit_position}: {e}")
            return None

    def read_dint(self, db_number, start_address):
        try:
            data = self.plc.db_read(db_number, start_address, 4)
            return struct.unpack(">i", data)[0]
        except Exception as e:
            print(f"⚠️ Error reading DINT from DB{db_number} at {start_address}: {e}")
            return None

    def read_int(self, db_number, start_address):
        try:
            data = self.plc.db_read(db_number, start_address, 2)
            return struct.unpack(">h", data)[0]
        except Exception as e:
            print(f"⚠️ Error reading INT from DB{db_number} at {start_address}: {e}")
            return None

    def fetch_data(self):
        while self.running:
            try:
                data = {
                    "timestamp": datetime.now(tzlocal.get_localzone()).strftime("%d-%b-%y %H:%M:%S"),
                    "C3F1_ACID_CONSUMPTION": self.read_float(502, 6),
                    "C3F1_ACID_DRAIN": self.read_float(502, 60),
                    "C3F1_ACID_RECOVERED_CONSUMPTION": self.read_float(502, 72),
                    "C3F1_ACID_RINSE_PV": self.read_float(1500, 122),
                    "C3F1_ACID_RINSE_START": self.read_bool(501, 0, 2),
                    "C3F1_CT03_ACTUAL": self.read_float(360, 40),
                    "C3F1_DRAIN_PV": self.read_float(1500, 182),
                    "C3F1_DRAIN_START": self.read_bool(501, 1, 0),
                    "C3F1_FINAL_RINSE_FRESH_WATER_CONSUM": self.read_float(502, 144),
                    "C3F1_FINAL_RINSE_PV": self.read_float(1500, 162),
                    "C3F1_FINAL_RINSE_RECOV_WATER_CONSUM": self.read_float(502, 150),
                    "C3F1_FINAL_RINSE_START": self.read_bool(501, 10, 5),
                    "C3F1_FINAL_RINSE_WATER_DRAIN": self.read_float(502, 156),
                    "C3F1_INT_FRESH_WATER_CONSUM": self.read_float(502, 108),
                    "C3F1_INT_RECOV_WATER_CONSUM": self.read_float(502, 114),
                    "C3F1_INT_RINSE_PV": self.read_float(1500, 142),
                    "C3F1_INTERMEDIATE_RINSE_START": self.read_bool(501, 10, 3),
                    "C3F1_INTERMEDIATE_WATER_DRAIN": self.read_float(502, 120),
                    "C3F1_LYE_CONSUMPTION": self.read_float(502, 0),
                    "C3F1_LYE_DRAIN": self.read_float(502, 84),
                    "C3F1_LYE_RECOVERED_CONSUMPTION": self.read_float(502, 96),
                    "C3F1_LYE_RINSE_PV": self.read_float(1500, 102),
                    "C3F1_LYE_RINSE_START": self.read_bool(501, 0, 1),
                    "C3F1_OBJ1_SUBOBJ": self.read_dint(501, 12),
                    "C3F1_OBJ3_SUBOBJ": self.read_dint(501, 16),
                    "C3F1_OPERATOR_ID": self.read_dint(501, 24),
                    "C3F1_PRE_RINSE_PV": self.read_float(1500, 82),
                    "C3F1_PRE_RINSE_START": self.read_bool(501, 10, 1),
                    "C3F1_PRERINSE_FRESH_WATER_CONSUM": self.read_float(502, 204),
                    "C3F1_PRERINSE_FRESH_WATER_DRAIN": self.read_float(502, 204),
                    "C3F1_RECIPE_NO": self.read_int(1500, 236),
                    "C3F1_ROUTE_CIP_COMPLETE": self.read_bool(1601, 24, 6),
                    "C3F1_ROUTE_NO": self.read_int(501, 2),
                    "C3F1_START": self.read_bool(501, 0, 0),
                    "C3F1_STERIL_START": self.read_bool(501, 0, 3),
                    "C3F1_STERILIZATION_HOT_WATER_DRAIN": self.read_float(502, 180),
                    "C3F1_STR_HOT_WATER_CONSUMPTION": self.read_float(502, 12),
                    "C3F1_STR_HOT_WATER_RECO_CONSUM": self.read_float(502, 192),
                    "C3F1_STR_PV": self.read_float(1500, 206),
                    "C3F1_TT05_ACTUAL": self.read_float(354, 40),
                    "C3F2_ACID_CONSUMPTION": self.read_float(502, 24),
                    "C3F2_ACID_DRAIN": self.read_float(502, 66),
                    "C3F2_ACID_RECOVERED_CONSUMPTION": self.read_float(502, 78),
                    "C3F2_ACID_RINSE_PV": self.read_float(1530, 122),
                    "C3F2_ACID_RINSE_START": self.read_bool(501, 0, 6),
                    "C3F2_CT04_ACTUAL": self.read_float(361, 40),
                    "C3F2_DRAIN_PV": self.read_float(1530, 182),
                    "C3F2_DRAIN_START": self.read_bool(501, 1, 1),
                    "C3F2_FINAL_RINSE_FRESH_WATER_CONSUM": self.read_float(502, 162),
                    "C3F2_FINAL_RINSE_PV": self.read_float(1530, 162),
                    "C3F2_FINAL_RINSE_RECOV_WATER_CONSUM": self.read_float(502, 168),
                    "C3F2_FINAL_RINSE_START": self.read_bool(501, 10, 6),
                    "C3F2_FINAL_RINSE_WATER_DRAIN": self.read_float(502, 174),
                    "C3F2_INT_FRESH_WATER_CONSUM": self.read_float(502, 126),
                    "C3F2_INT_RECOV_WATER_CONSUM": self.read_float(502, 132),
                    "C3F2_INT_RINSE_PV": self.read_float(1530, 142),
                    "C3F2_INTERMEDIATE_RINSE_START": self.read_bool(501, 10, 4),
                    "C3F2_INTERMEDIATE_WATER_DRAIN": self.read_float(502, 138),
                    "C3F2_LYE_CONSUMPTION": self.read_float(502, 18),
                    "C3F2_LYE_DRAIN": self.read_float(502, 90),
                    "C3F2_LYE_RECOVERED_CONSUMPTION": self.read_float(502, 102),
                    "C3F2_LYE_RINSE_PV": self.read_float(1530, 102),
                    "C3F2_LYE_RINSE_START": self.read_bool(501, 0, 5),
                    "C3F2_OBJ4_SUBOBJ": self.read_dint(501, 20),
                    "C3F2_OPERATOR_ID": self.read_dint(501, 28),
                    "C3F2_PRE_RINSE_PV": self.read_float(1530, 82),
                    "C3F2_PRE_RINSE_START": self.read_bool(501, 10, 2),
                    "C3F2_PRERINSE_FRESH_WATER_CONSUM": self.read_float(502, 210),
                    "C3F2_PRERINSE_FRESH_WATER_DRAIN": self.read_float(502, 210),
                    "C3F2_RECIPE_NO": self.read_int(1530, 236),
                    "C3F2_ROUTE_CIP_COMPLETE": self.read_bool(1701, 24, 6),
                    "C3F2_ROUTE_NO": self.read_int(501, 4),
                    "C3F2_START": self.read_bool(501, 0, 4),
                    "C3F2_STERIL_START": self.read_bool(501, 0, 7),
                    "C3F2_STERILIZATION_HOT_WATER_DRAIN": self.read_float(502, 186),
                    "C3F2_STR_HOT_WATER_CONSUMPTION": self.read_float(502, 30),
                    "C3F2_STR_HOT_WATER_RECO_CONSUM": self.read_float(502, 198),
                    "C3F2_STR_PV": self.read_float(1530, 206),
                    "C3F2_TT06_ACTUAL": self.read_float(355, 40),
                    "FT01_ACTUAL": self.read_float(501, 4),
                    "FT01_TOTALIZED_VALUE": self.read_float(502, 36),
                    "FT02_TOTALIZED_VALUE": self.read_float(502, 42),
                    "SOFT_WATER_CONSUMPTION": self.read_float(502, 48),
                    "THERMAL_CONSUMPTION": self.read_float(502, 54),
                }
                with self.data_lock:
                    self.latest_data = data
            except Exception as e:
                print(f"⚠️ Error fetching PLC data: {e}")
            time.sleep(1)

    def get_latest_data(self):
        with self.data_lock:
            return self.latest_data.copy()

    async def send_live_data(self):
        while True:
            try:
                data = self.get_latest_data()
                c3f1_start = data.get("C3F1_START")
                c3f2_start = data.get("C3F2_START")
                if c3f1_start is None or c3f2_start is None:
                    message = json.dumps({"status": "PLC connection error"})
                elif c3f1_start or c3f2_start:  # Send data if either is 1
                    message = json.dumps(data)
                else:
                    message = json.dumps({"status": "Circuits aren't started"})
                for client in list(self.clients):
                    try:
                        await client.send(message)
                    except:
                        self.clients.remove(client)
            except Exception as e:
                print(f"⚠️ Error in send_live_data: {e}")
            await asyncio.sleep(1)

    async def handle_websocket(self, websocket):
        self.clients.add(websocket)
        try:
            await websocket.wait_closed()
        finally:
            self.clients.remove(websocket)

    def save_to_plc_live_data_2(self, data):
        try:
            PLCData.objects.create(**data)
            print(f"Saved PLC data to plc_live_data_2 at {data['timestamp']}")
        except Exception as e:
            print(f"Error saving to plc_live_data_2: {e}")

    def save_to_historical_data(self, record):
        try:
            local_tz = tzlocal.get_localzone()
            HistoricalData.objects.create(
                circuit=record["circuit"],
                recipe=record["recipe"],
                start_timestamp=datetime.strptime(record["start_time"], "%d-%b-%y %H:%M:%S").replace(tzinfo=local_tz),
                stop_timestamp=datetime.strptime(record["end_time"], "%d-%b-%y %H:%M:%S").replace(tzinfo=local_tz),
                operator_id=record["operator_id"],
                program=record["program"],
                sub_program=record["sub_program"],
                pre_rinse_seconds=record["Pre_rinse"]["sec"],
                lye_rinse_seconds=record["Lye_rinse"]["sec"],
                lye_rinse_strength=record["Lye_rinse"]["strength"],
                lye_rinse_temp=record["Lye_rinse"]["temp"],
                acid_rinse_seconds=record["Acid_rinse"]["sec"],
                acid_rinse_strength=record["Acid_rinse"]["strength"],
                acid_rinse_temp=record["Acid_rinse"]["temp"],
                sterilization_seconds=record["Sterilization"]["sec"],
                sterilization_temp=record["Sterilization"]["temp"],
                final_rinse_seconds=record["Final_rinse"]["sec"],
                route_cip_status=record["route_cip_status"],
                time_taken_sec=record["time_taken_sec"],
                soft_water_consumption=record["soft_water"],
            )
            print(f"Final Report Saved for {record['circuit']}: {json.dumps(record, indent=2)}")
        except Exception as e:
            print(f"Error saving to historical_data: {e}")

    def get_toggle_seconds(self):
        try:
            latest_toggle = ToggleData.objects.latest('timestamp')
            return latest_toggle.custom_seconds if latest_toggle else 0
        except Exception as e:
            print(f"Error getting toggle seconds: {e}")
            return 0

# HTTP Request Handler
class PLCRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/plc-data/":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            try:
                data = plc.get_latest_data()
                c3f1_start = data.get("C3F1_START")
                c3f2_start = data.get("C3F2_START")
                if c3f1_start is None or c3f2_start is None:
                    response = json.dumps({"status": "PLC connection error"})
                elif c3f1_start or c3f2_start:
                    response = json.dumps(data)
                else:
                    response = json.dumps({"status": "Circuits aren't started"})
            except Exception as e:
                print(f"⚠️ Error in HTTP GET: {e}")
                response = json.dumps({"status": "Server error"})
            self.wfile.write(response.encode())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")

# Mapping functions
def map_recipe(value):
    return {1: "RECIPE-1", 2: "RECIPE-2", 3: "RECIPE-3", 4: "RECIPE-4", 5: "RECIPE-5", 6: "RECIPE-6"}.get(value, "Unknown")

def map_route(value):
    return {1: "SC", 2: "TKR unload", 3: "RSM", 4: "SPARE", 11: "MPM1", 12: "MPM2", 13: "CPM", 14: "CP"}.get(value, "Unknown")

def map_subroute_circuit_1(value):
    return {
        0: "-", 1: "NOT_SEL", 2: "SCVAT_01", 3: "SCVAT_02", 4: "SCVAT_03", 5: "SCVAT_04", 6: "SCVAT_05",
        7: "SCVAT_06", 8: "SCVAT_07", 9: "SCVAT_09", 10: "SCVAT_10", 11: "SCVAT_11", 12: "SCVAT_12",
        13: "SCVAT_13", 14: "SCVAT_14", 102: "CT_01", 103: "CT_02", 104: "CT_03", 105: "RSM_01", 106: "RSM_02"
    }.get(value, "Unknown")

def map_subroute_circuit_2(value):
    return {
        0: "-", 1001: "NOT_SEL", 1002: "CP_VAT_01", 1003: "CP_VAT_02", 1004: "CP_VAT_03", 1005: "CP_VAT_04",
        1006: "CP_VAT_05", 1007: "CP_HT_01", 1008: "CP_HT_02"
    }.get(value, "Unknown")

# Processing logic
def process_plc_data(plc):
    circuit1_record = None
    circuit2_record = None
    last_c3f1_start = None
    last_c3f2_start = None
    c1_states = {}
    c2_states = {}
    # Track previous states for start/stop detection when toggle_seconds == 0
    prev_states = {
        "C3F1_PRE_RINSE_START": 0,
        "C3F2_PRE_RINSE_START": 0,
        "C3F1_LYE_RINSE_START": 0,
        "C3F2_LYE_RINSE_START": 0,
        "C3F1_ACID_RINSE_START": 0,
        "C3F2_ACID_RINSE_START": 0,
        "C3F1_STERIL_START": 0,
        "C3F2_STERIL_START": 0,
        "C3F1_FINAL_RINSE_START": 0,
        "C3F2_FINAL_RINSE_START": 0,
    }

    while True:
        data = plc.get_latest_data()
        current_time = datetime.now(tzlocal.get_localzone())
        toggle_seconds = plc.get_toggle_seconds()

        # Condition 1: toggle_seconds > 0 (Periodic Saving)
        if toggle_seconds > 0:
            if plc.last_periodic_save is None or (current_time - plc.last_periodic_save).total_seconds() >= toggle_seconds:
                if circuit1_record or circuit2_record:  # Save only if a circuit is active
                    plc.save_to_plc_live_data_2(data)
                plc.last_periodic_save = current_time

        # Condition 2: toggle_seconds == 0 (Start/Stop Event Saving)
        elif toggle_seconds == 0 and (data.get('C3F1_START', 0) == 1 or data.get('C3F2_START', 0) == 1):
            # Define the processes and their start tags
            processes = [
                ("Pre Rinse", ["C3F1_PRE_RINSE_START", "C3F2_PRE_RINSE_START"]),
                ("Lye Rinse", ["C3F1_LYE_RINSE_START", "C3F2_LYE_RINSE_START"]),
                ("Acid Rinse", ["C3F1_ACID_RINSE_START", "C3F2_ACID_RINSE_START"]),
                ("Sterilization", ["C3F1_STERIL_START", "C3F2_STERIL_START"]),
                ("Final Rinse", ["C3F1_FINAL_RINSE_START", "C3F2_FINAL_RINSE_START"]),
            ]

            # Check each process for start/stop transitions
            for proc_name, start_keys in processes:
                for start_key in start_keys:
                    current_state = data.get(start_key, 0)
                    prev_state = prev_states.get(start_key, 0)

                    # Start event: Transition from 0 to 1
                    if current_state == 1 and prev_state == 0:
                        print(f"{proc_name} Started for {start_key}: {json.dumps(data, indent=2)}")
                        plc.save_to_plc_live_data_2(data)  # Save only the start row
                    # Stop event: Transition from 1 to 0
                    elif current_state == 0 and prev_state == 1:
                        print(f"{proc_name} Stopped for {start_key}: {json.dumps(data, indent=2)}")
                        plc.save_to_plc_live_data_2(data)  # Save only the stop row

                    prev_states[start_key] = current_state

        # Circuit 1 Processing
        if data.get('C3F1_START', 0) == 1 and circuit1_record is None:
            circuit1_record = {
                "circuit": "Circuit1",
                "recipe": map_recipe(data.get('C3F1_RECIPE_NO')),
                "start_time": current_time.strftime("%d-%b-%y %H:%M:%S"),
                "operator_id": data.get('C3F1_OPERATOR_ID'),
                "program": map_route(data.get('C3F1_ROUTE_NO')),
                "sub_program": map_subroute_circuit_1(data.get('C3F1_OBJ1_SUBOBJ')),
                "Pre_rinse": {"started": False, "sec": 0},
                "Lye_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
                "Acid_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
                "Sterilization": {"started": False, "sec": 0, "temp": 0},
                "Final_rinse": {"started": False, "sec": 0},
                "end_time": None,
                "time_taken_sec": 0,
                "soft_water": 0.0,
                "route_cip_status": "Running"
            }

        if circuit1_record:
            processes = [
                ("Pre_rinse", "C3F1_PRE_RINSE_START", "C3F1_PRE_RINSE_PV"),
                ("Lye_rinse", "C3F1_LYE_RINSE_START", "C3F1_LYE_RINSE_PV"),
                ("Acid_rinse", "C3F1_ACID_RINSE_START", "C3F1_ACID_RINSE_PV"),
                ("Sterilization", "C3F1_STERIL_START", "C3F1_STR_PV"),
                ("Final_rinse", "C3F1_FINAL_RINSE_START", "C3F1_FINAL_RINSE_PV")
            ]

            for proc_name, start_key, pv_key in processes:
                current_state = data.get(start_key, 0)
                prev_state = c1_states.get(start_key, 0)
                
                if current_state == 1 and prev_state == 0:
                    circuit1_record[proc_name]["started"] = True
                    circuit1_record[proc_name]["sec"] = data.get(pv_key, 0)
                    if proc_name == "Lye_rinse":
                        circuit1_record["Lye_rinse"]["strength"] = data.get('C3F1_CT03_ACTUAL', 0)
                        circuit1_record["Lye_rinse"]["temp"] = data.get('C3F1_TT05_ACTUAL', 0)
                    elif proc_name == "Acid_rinse":
                        circuit1_record["Acid_rinse"]["strength"] = data.get('C3F1_CT03_ACTUAL', 0)
                        circuit1_record["Acid_rinse"]["temp"] = data.get('C3F1_TT05_ACTUAL', 0)
                    elif proc_name == "Sterilization":
                        circuit1_record["Sterilization"]["temp"] = data.get('C3F1_TT05_ACTUAL', 0)
                
                if current_state == 1:
                    circuit1_record[proc_name]["sec"] = data.get(pv_key, 0)
                    if proc_name == "Lye_rinse":
                        circuit1_record["Lye_rinse"]["strength"] = data.get('C3F1_CT03_ACTUAL', 0)
                        circuit1_record["Lye_rinse"]["temp"] = data.get('C3F1_TT05_ACTUAL', 0)
                    elif proc_name == "Acid_rinse":
                        circuit1_record["Acid_rinse"]["strength"] = data.get('C3F1_CT03_ACTUAL', 0)
                        circuit1_record["Acid_rinse"]["temp"] = data.get('C3F1_TT05_ACTUAL', 0)
                    elif proc_name == "Sterilization":
                        circuit1_record["Sterilization"]["temp"] = data.get('C3F1_TT05_ACTUAL', 0)

                c1_states[start_key] = current_state

            if data.get('C3F1_START', 0) == 1:
                is_running = any(data.get(key, 0) == 1 for _, key, _ in processes)
                circuit1_record["route_cip_status"] = "Running" if is_running else "Paused"
            elif data.get('C3F1_START', 0) == 0 and last_c3f1_start == 1:
                circuit1_record["route_cip_status"] = "Completed"
                circuit1_record["end_time"] = current_time.strftime("%d-%b-%y %H:%M:%S")
                circuit1_record["time_taken_sec"] = (current_time - datetime.strptime(circuit1_record["start_time"], "%d-%b-%y %H:%M:%S").replace(tzinfo=current_time.tzinfo)).total_seconds()
                circuit1_record["soft_water"] = data.get('SOFT_WATER_CONSUMPTION', 0.0)
                plc.save_to_historical_data(circuit1_record)
                circuit1_record = None
                c1_states = {}
            last_c3f1_start = data.get('C3F1_START', 0)

        # Circuit 2 Processing
        if data.get('C3F2_START', 0) == 1 and circuit2_record is None:
            circuit2_record = {
                "circuit": "Circuit2",
                "recipe": map_recipe(data.get('C3F2_RECIPE_NO')),
                "start_time": current_time.strftime("%d-%b-%y %H:%M:%S"),
                "operator_id": data.get('C3F2_OPERATOR_ID'),
                "program": map_route(data.get('C3F2_ROUTE_NO')),
                "sub_program": map_subroute_circuit_2(data.get('C3F2_OBJ4_SUBOBJ')),
                "Pre_rinse": {"started": False, "sec": 0},
                "Lye_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
                "Acid_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
                "Sterilization": {"started": False, "sec": 0, "temp": 0},
                "Final_rinse": {"started": False, "sec": 0},
                "end_time": None,
                "time_taken_sec": 0,
                "soft_water": 0.0,
                "route_cip_status": "Running"
            }

        if circuit2_record:
            processes = [
                ("Pre_rinse", "C3F2_PRE_RINSE_START", "C3F2_PRE_RINSE_PV"),
                ("Lye_rinse", "C3F2_LYE_RINSE_START", "C3F2_LYE_RINSE_PV"),
                ("Acid_rinse", "C3F2_ACID_RINSE_START", "C3F2_ACID_RINSE_PV"),
                ("Sterilization", "C3F2_STERIL_START", "C3F2_STR_PV"),
                ("Final_rinse", "C3F2_FINAL_RINSE_START", "C3F2_FINAL_RINSE_PV")
            ]

            for proc_name, start_key, pv_key in processes:
                current_state = data.get(start_key, 0)
                prev_state = c2_states.get(start_key, 0)
                
                if current_state == 1 and prev_state == 0:
                    circuit2_record[proc_name]["started"] = True
                    circuit2_record[proc_name]["sec"] = data.get(pv_key, 0)
                    if proc_name == "Lye_rinse":
                        circuit2_record["Lye_rinse"]["strength"] = data.get('C3F2_CT04_ACTUAL', 0)
                        circuit2_record["Lye_rinse"]["temp"] = data.get('C3F2_TT06_ACTUAL', 0)
                    elif proc_name == "Acid_rinse":
                        circuit2_record["Acid_rinse"]["strength"] = data.get('C3F2_CT04_ACTUAL', 0)
                        circuit2_record["Acid_rinse"]["temp"] = data.get('C3F2_TT06_ACTUAL', 0)
                    elif proc_name == "Sterilization":
                        circuit2_record["Sterilization"]["temp"] = data.get('C3F2_TT06_ACTUAL', 0)
                
                if current_state == 1:
                    circuit2_record[proc_name]["sec"] = data.get(pv_key, 0)
                    if proc_name == "Lye_rinse":
                        circuit2_record["Lye_rinse"]["strength"] = data.get('C3F2_CT04_ACTUAL', 0)
                        circuit2_record["Lye_rinse"]["temp"] = data.get('C3F2_TT06_ACTUAL', 0)
                    elif proc_name == "Acid_rinse":
                        circuit2_record["Acid_rinse"]["strength"] = data.get('C3F2_CT04_ACTUAL', 0)
                        circuit2_record["Acid_rinse"]["temp"] = data.get('C3F2_TT06_ACTUAL', 0)
                    elif proc_name == "Sterilization":
                        circuit2_record["Sterilization"]["temp"] = data.get('C3F2_TT06_ACTUAL', 0)

                c2_states[start_key] = current_state

            if data.get('C3F2_START', 0) == 1:
                is_running = any(data.get(key, 0) == 1 for _, key, _ in processes)
                circuit2_record["route_cip_status"] = "Running" if is_running else "Paused"
            elif data.get('C3F2_START', 0) == 0 and last_c3f2_start == 1:
                circuit2_record["route_cip_status"] = "Completed"
                circuit2_record["end_time"] = current_time.strftime("%d-%b-%y %H:%M:%S")
                circuit2_record["time_taken_sec"] = (current_time - datetime.strptime(circuit2_record["start_time"], "%d-%b-%y %H:%M:%S").replace(tzinfo=current_time.tzinfo)).total_seconds()
                circuit2_record["soft_water"] = data.get('SOFT_WATER_CONSUMPTION', 0.0)
                plc.save_to_historical_data(circuit2_record)
                circuit2_record = None
                c2_states = {}
            last_c3f2_start = data.get('C3F2_START', 0)

        time.sleep(1)

# Initialize PLC
plc = PLCDataExtractor("192.168.0.2")

# Start WebSocket server
async def start_websocket_server():
    server = await websockets.serve(plc.handle_websocket, "localhost", 8765)
    await plc.send_live_data()

# Start HTTP server
def start_http_server():
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, PLCRequestHandler)
    print("HTTP server running on port 8000")
    httpd.serve_forever()

# Start data fetching
def start_data_fetcher():
    print("Starting PLC data fetcher...")
    plc.fetch_data()

# Start calculation logic
def start_calculation():
    print("Starting PLC data processing...")
    process_plc_data(plc)

# Run servers and tasks
data_fetcher_thread = threading.Thread(target=start_data_fetcher)
websocket_thread = threading.Thread(target=lambda: asyncio.run(start_websocket_server()))
http_thread = threading.Thread(target=start_http_server)
calculation_thread = threading.Thread(target=start_calculation)

data_fetcher_thread.start()
websocket_thread.start()
http_thread.start()
calculation_thread.start()

data_fetcher_thread.join()
websocket_thread.join()
http_thread.join()
calculation_thread.join()

if __name__ == "__main__":
    pass