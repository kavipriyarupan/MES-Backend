import os
import django
import sys
from datetime import datetime
from django.db import connection
from django.http import JsonResponse
from django.views import View

# Set up Django environment (adjust the path as needed)
sys.path.append("D:/python/PLC")  
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "PLC.settings")
django.setup()

# Global variable to track circuit timestamps
circuit_timestamps = {
    "Circuit 1": {"start": None, "stop": None},
    "Circuit 2": {"start": None, "stop": None}
}

# Mapping functions
def map_recipe(value):
    return {1: "Recipe 1", 2: "Recipe 2", 3: "Recipe 3", 4: "Recipe 4", 5: "Recipe 5"}.get(value, "Unknown")

def map_route(value):
    return {1: "SC", 2: "TKR unload", 3: "RSM", 4: "SPARE", 11: "MPM1", 12: "MPM2", 13: "CPM", 14: "CP"}.get(value, "Unknown")

def map_subroute_circuit_1(value):
    return {
        0: "-",
        1: "NOT_SEL",
        2: "SCVAT_01",
        3: "SCVAT_02",
        4: "SCVAT_03",
        5: "SCVAT_04",
        6: "SCVAT_05",
        7: "SCVAT_06",
        8: "SCVAT_07",
        9: "SCVAT_09",
        10: "SCVAT_10",
        11: "SCVAT_11",
        12: "SCVAT_12",
        13: "SCVAT_13",
        14: "SCVAT_14",
        102: "CT_01",
        103: "CT_02",
        104: "CT_03",
        105: "RSM_01",
        106: "RSM_02"
    }.get(value, "Unknown")

def map_subroute_circuit_2(value):
    return {
        0: "-",
        1: "NOT_SEL",
        2: "CP_VAT_01",
        3: "CP_VAT_02",
        4: "CP_VAT_03",
        5: "CP_VAT_04",
        6: "CP_VAT_05",
        7: "CP_HT_01",
        8: "CP_HT_02"
    }.get(value, "Unknown")

def map_status(value, started_msg, not_started_msg):
    return started_msg if value == 1 else not_started_msg

# Format timestamp to 'YYYY-MM-DD HH:MM:SS.mmm'
def format_timestamp(timestamp):
    if timestamp:
        return timestamp.strftime('%Y-%m-%d %H:%M:%S') + f".{timestamp.microsecond // 1000:03d}"  # Milliseconds added
    return None

# Fetch and process PLC data
def fetch_and_process_data():
    global circuit_timestamps
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM plc_live_data_2 ORDER BY timestamp DESC")  # Adjust table name
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

    processed_data = []
    circuit_1_active = False
    circuit_2_active = False

    for row in rows:
        data = dict(zip(columns, row))
        circuits = []
        # Checking Circuit 1
        if data["C3F1_START"] == 1:
            circuits.append("Circuit 1")
            circuit_1_active = True
            if circuit_timestamps["Circuit 1"]["start"] is None:
                circuit_timestamps["Circuit 1"]["start"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif data["C3F1_START"] == 0 and circuit_timestamps["Circuit 1"]["start"] is not None:
            circuit_timestamps["Circuit 1"]["stop"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            circuit_timestamps["Circuit 1"]["start"] = None

        # Checking Circuit 2
        if data["C3F2_START"] == 1:
            circuits.append("Circuit 2")
            circuit_2_active = True
            if circuit_timestamps["Circuit 2"]["start"] is None:
                circuit_timestamps["Circuit 2"]["start"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif data["C3F2_START"] == 0 and circuit_timestamps["Circuit 2"]["start"] is not None:
            circuit_timestamps["Circuit 2"]["stop"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            circuit_timestamps["Circuit 2"]["start"] = None

        # Processing active circuits
        for circuit in circuits:
            prefix = "C3F1" if circuit == "Circuit 1" else "C3F2"
            subroute_key = f"{prefix}_OBJ1_SUBOBJ" if circuit == "Circuit 1" else f"{prefix}_OBJ4_SUBOBJ"
            
            # Determine Route CIP status
            route_cip_status = "Completed"  # Default status
            if data[f"{prefix}_START"] == 1:
                if (data[f"{prefix}_LYE_RINSE_START"] == 1 or
                    data[f"{prefix}_ACID_RINSE_START"] == 1 or
                    data[f"{prefix}_STERIL_START"] == 1 or
                    data[f"{prefix}_PRE_RINSE_START"] == 1 or
                    data[f"{prefix}_FINAL_RINSE_START"] == 1):
                    route_cip_status = "Running"
                else:
                    route_cip_status = "Paused"
            elif data[f"{prefix}_START"] == 0:
                if (data[f"{prefix}_LYE_RINSE_START"] == 0 and
                    data[f"{prefix}_ACID_RINSE_START"] == 0 and
                    data[f"{prefix}_STERIL_START"] == 0 and
                    data[f"{prefix}_PRE_RINSE_START"] == 0 and
                    data[f"{prefix}_FINAL_RINSE_START"] == 0):
                    route_cip_status = "Completed"
                else:
                    route_cip_status = "Paused"

            # Use the correct subroute mapping based on the circuit
            subroute_mapping = map_subroute_circuit_1 if circuit == "Circuit 1" else map_subroute_circuit_2
            sub_progno = subroute_mapping(data[subroute_key])

            result = {
                "Circuit": circuit,
                "Timestamp": format_timestamp(data['timestamp']),  # Applying timestamp format with milliseconds
                "Recipe": map_recipe(data[f"{prefix}_RECIPE_NO"]),
                "Prog_no": map_route(data[f"{prefix}_ROUTE_NO"]),
                "Sub_progno": sub_progno,
                "Pre Rinse Seconds": data[f"{prefix}_PRE_RINSE_PV"],
                "LYE Rinse": map_status(data[f"{prefix}_LYE_RINSE_START"], "Started", "Not Started"),
                "LYE Rinse Seconds": data[f"{prefix}_LYE_RINSE_PV"],
                "Acid Rinse": map_status(data[f"{prefix}_ACID_RINSE_START"], "Started", "Not Started"),
                "Acid Rinse Seconds": data[f"{prefix}_ACID_RINSE_PV"],
                "Sterilization": map_status(data[f"{prefix}_STERIL_START"], "Started", "Not Started"),
                "Sterilization Seconds": data[f"{prefix}_STR_PV"],
                "Final Rinse Seconds": data[f"{prefix}_FINAL_RINSE_PV"],
                "Route CIP": route_cip_status,  # Updated Route CIP status
                "Soft Water Consumption": data["SOFT_WATER_CONSUMPTION"],
                "Operator ID": data.get(f"{prefix}_OPERATOR_ID", "N/A"),
            }

            # Determine the active process and assign temperature/strength
            if data[f"{prefix}_LYE_RINSE_START"] == 1:
                temp_label = "LYE Rinse Temp"
                strength_label = "LYE Rinse Strength"
            elif data[f"{prefix}_ACID_RINSE_START"] == 1:
                temp_label = "Acid Rinse Temp"
                strength_label = "Acid Rinse Strength"
            elif data[f"{prefix}_STERIL_START"] == 1:
                temp_label = "Sterilization Temp"
                strength_label = None
            else:
                temp_label = None
                strength_label = None

            # Assigning values with dynamic labels
            if temp_label:
                result[temp_label] = data["C3F1_TT05_ACTUAL"] if circuit == "Circuit 1" else data["C3F2_TT06_ACTUAL"]
            if strength_label:
                result[strength_label] = data["C3F1_CT03_ACTUAL"] if circuit == "Circuit 1" else data["C3F2_CT04_ACTUAL"]

            processed_data.append(result)

    return processed_data


# Django View
class PLCDataView(View):
    def get(self, request):
        data = fetch_and_process_data()
        return JsonResponse({"data": data}, safe=False)

# Running script directly
if __name__ == "__main__":
    data = fetch_and_process_data()
    for item in data:
        print(item)  # pretty print for debugging