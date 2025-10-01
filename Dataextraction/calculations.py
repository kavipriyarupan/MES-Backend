# import os
# import sys
# import time
# from django.core.wsgi import get_wsgi_application
# from datetime import datetime
# # from Dataextraction.models import HistoricalData  # Replace 'your_app_name' with your Django app
# from code import PLCDataExtractor  # Import PLCDataExtractor from code.py

# # Set the Django settings module environment variable
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# sys.path.append("D:/python/PLC")
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PLC.settings')

# # Ensure the application is initialized
# get_wsgi_application()

# # Mapping functions remain unchanged
# def map_recipe(value):
#     return {1: "RECIPE-1", 2: "RECIPE-2", 3: "RECIPE-3", 4: "RECIPE-4", 5: "RECIPE-5"}.get(value, "Unknown")

# def map_route(value):
#     return {1: "SC", 2: "TKR unload", 3: "RSM", 4: "SPARE", 11: "MPM1", 12: "MPM2", 13: "CPM", 14: "CP"}.get(value, "Unknown")

# def map_subroute_circuit_1(value):
#     return {
#         0: "-", 1: "NOT_SEL", 2: "SCVAT_01", 3: "SCVAT_02", 4: "SCVAT_03", 5: "SCVAT_04", 6: "SCVAT_05",
#         7: "SCVAT_06", 8: "SCVAT_07", 9: "SCVAT_09", 10: "SCVAT_10", 11: "SCVAT_11", 12: "SCVAT_12",
#         13: "SCVAT_13", 14: "SCVAT_14", 102: "CT_01", 103: "CT_02", 104: "CT_03", 105: "RSM_01", 106: "RSM_02"
#     }.get(value, "Unknown")

# def map_subroute_circuit_2(value):
#     return {
#         0: "-", 1: "NOT_SEL", 2: "CP_VAT_01", 3: "CP_VAT_02", 4: "CP_VAT_03", 5: "CP_VAT_04",
#         6: "CP_VAT_05", 7: "CP_HT_01", 8: "CP_HT_02"
#     }.get(value, "Unknown")

# # Initialize PLC connection
# plc = PLCDataExtractor("192.168.0.2")  # Replace with your PLC IP

# def get_data():
#     records = []
#     circuit1_record = {}
#     circuit2_record = {}
#     last_c3f1_start = None
#     last_c3f2_start = None

#     while True:  # Continuous loop for live data
#         data = plc.get_all_data()  # Fetch live data from PLC
#         current_time = datetime.now()  # Use current system time as timestamp

#         # Circuit 1 logic
#         if data['C3F1_START'] == True and not circuit1_record:
#             circuit1_record = {
#                 "circuit": "Circuit1",
#                 "recipe": map_recipe(data['C3F1_RECIPE_NO']),
#                 "start_time": current_time.strftime("%d-%b-%y %H:%M:%S"),
#                 "operator_id": data.get('C3F1_OPERATOR_ID', None),
#                 "program": map_route(data['C3F1_ROUTE_NO']),
#                 "sub_program": map_subroute_circuit_1(data['C3F1_OBJ1_SUBOBJ']),
#                 "Pre_rinse": {"started": False, "sec": 0},
#                 "Lye_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
#                 "Acid_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
#                 "Sterilization": {"started": False, "sec": 0, "temp": 0},
#                 "Final_rinse": {"started": False, "sec": 0},
#                 "end_time": None,
#                 "time_taken_sec": 0,
#                 "soft_water": 0.0,
#                 "route_cip_status": "Running"
#             }

#         # Circuit 2 logic
#         if data['C3F2_START'] == True and not circuit2_record:
#             circuit2_record = {
#                 "circuit": "Circuit2",
#                 "recipe": map_recipe(data['C3F2_RECIPE_NO']),
#                 "start_time": current_time.strftime("%d-%b-%y %H:%M:%S"),
#                 "operator_id": data.get('C3F2_OPERATOR_ID', None),
#                 "program": map_route(data['C3F2_ROUTE_NO']),
#                 "sub_program": map_subroute_circuit_2(data['C3F2_OBJ4_SUBOBJ']),
#                 "Pre_rinse": {"started": False, "sec": 0},
#                 "Lye_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
#                 "Acid_rinse": {"started": False, "sec": 0, "strength": 0, "temp": 0},
#                 "Sterilization": {"started": False, "sec": 0, "temp": 0},
#                 "Final_rinse": {"started": False, "sec": 0},
#                 "end_time": None,
#                 "time_taken_sec": 0,
#                 "soft_water": 0.0,
#                 "route_cip_status": "Running"
#             }

#         # Update Circuit 1 record
#         if circuit1_record:
#             if data['C3F1_PRE_RINSE_START'] == True:
#                 circuit1_record["Pre_rinse"]["started"] = True
#                 circuit1_record["Pre_rinse"]["sec"] = data['C3F1_PRE_RINSE_PV']

#             if data['C3F1_LYE_RINSE_START'] == True:
#                 circuit1_record["Lye_rinse"]["started"] = True
#                 circuit1_record["Lye_rinse"]["sec"] = data['C3F1_LYE_RINSE_PV']
#                 circuit1_record["Lye_rinse"]["strength"] = data['C3F1_CT03_ACTUAL']
#                 circuit1_record["Lye_rinse"]["temp"] = data['C3F1_TT05_ACTUAL']

#             if data['C3F1_ACID_RINSE_START'] == True:
#                 circuit1_record["Acid_rinse"]["started"] = True
#                 circuit1_record["Acid_rinse"]["sec"] = data['C3F1_ACID_RINSE_PV']
#                 circuit1_record["Acid_rinse"]["strength"] = data['C3F1_CT03_ACTUAL']
#                 circuit1_record["Acid_rinse"]["temp"] = data['C3F1_TT05_ACTUAL']

#             if data['C3F1_STERIL_START'] == True:
#                 circuit1_record["Sterilization"]["started"] = True
#                 circuit1_record["Sterilization"]["sec"] = data['C3F1_STR_PV']
#                 circuit1_record["Sterilization"]["temp"] = data['C3F1_TT05_ACTUAL']

#             if data['C3F1_FINAL_RINSE_START'] == True:
#                 circuit1_record["Final_rinse"]["started"] = True
#                 circuit1_record["Final_rinse"]["sec"] = data['C3F1_FINAL_RINSE_PV']

#             # Route CIP status logic for Circuit 1
#             if data['C3F1_START'] == True:
#                 is_running = any([
#                     data['C3F1_PRE_RINSE_START'] == True,
#                     data['C3F1_LYE_RINSE_START'] == True,
#                     data['C3F1_ACID_RINSE_START'] == True,
#                     data['C3F1_STERIL_START'] == True,
#                     data['C3F1_FINAL_RINSE_START'] == True
#                 ])
#                 circuit1_record["route_cip_status"] = "Running" if is_running else "Paused"
#             elif data['C3F1_START'] == False and last_c3f1_start == True:
#                 circuit1_record["route_cip_status"] = "Completed"
#                 circuit1_record["end_time"] = current_time.strftime("%d-%b-%y %H:%M:%S")
#                 circuit1_record["time_taken_sec"] = (current_time - datetime.strptime(circuit1_record["start_time"], "%d-%b-%y %H:%M:%S")).total_seconds()
#                 records.append(circuit1_record)
#                 # save_records_to_db([circuit1_record])  # Save immediately when completed
#                 circuit1_record = {}

#             last_c3f1_start = data['C3F1_START']

#         # Update Circuit 2 record
#         if circuit2_record:
#             if data['C3F2_PRE_RINSE_START'] == True:
#                 circuit2_record["Pre_rinse"]["started"] = True
#                 circuit2_record["Pre_rinse"]["sec"] = data['C3F2_PRE_RINSE_PV']

#             if data['C3F2_LYE_RINSE_START'] == True:
#                 circuit2_record["Lye_rinse"]["started"] = True
#                 circuit2_record["Lye_rinse"]["sec"] = data['C3F2_LYE_RINSE_PV']
#                 circuit2_record["Lye_rinse"]["strength"] = data['C3F2_CT04_ACTUAL']
#                 circuit2_record["Lye_rinse"]["temp"] = data['C3F2_TT06_ACTUAL']

#             if data['C3F2_ACID_RINSE_START'] == True:
#                 circuit2_record["Acid_rinse"]["started"] = True
#                 circuit2_record["Acid_rinse"]["sec"] = data['C3F2_ACID_RINSE_PV']
#                 circuit2_record["Acid_rinse"]["strength"] = data['C3F2_CT04_ACTUAL']
#                 circuit2_record["Acid_rinse"]["temp"] = data['C3F2_TT06_ACTUAL']

#             if data['C3F2_STERIL_START'] == True:
#                 circuit2_record["Sterilization"]["started"] = True
#                 circuit2_record["Sterilization"]["sec"] = data['C3F2_STR_PV']
#                 circuit2_record["Sterilization"]["temp"] = data['C3F2_TT06_ACTUAL']

#             if data['C3F2_FINAL_RINSE_START'] == True:
#                 circuit2_record["Final_rinse"]["started"] = True
#                 circuit2_record["Final_rinse"]["sec"] = data['C3F2_FINAL_RINSE_PV']

#             # Route CIP status logic for Circuit 2
#             if data['C3F2_START'] == True:
#                 is_running = any([
#                     data['C3F2_PRE_RINSE_START'] == True,
#                     data['C3F2_LYE_RINSE_START'] == True,
#                     data['C3F2_ACID_RINSE_START'] == True,
#                     data['C3F2_STERIL_START'] == True,
#                     data['C3F2_FINAL_RINSE_START'] == True
#                 ])
#                 circuit2_record["route_cip_status"] = "Running" if is_running else "Paused"
#             elif data['C3F2_START'] == False and last_c3f2_start == True:
#                 circuit2_record["route_cip_status"] = "Completed"
#                 circuit2_record["end_time"] = current_time.strftime("%d-%b-%y %H:%M:%S")
#                 circuit2_record["time_taken_sec"] = (current_time - datetime.strptime(circuit2_record["start_time"], "%d-%b-%y %H:%M:%S")).total_seconds()
#                 records.append(circuit2_record)
#                 # save_records_to_db([circuit2_record])  # Save immediately when completed
#                 circuit2_record = {}

#             last_c3f2_start = data['C3F2_START']

#         # Sleep briefly to avoid overwhelming the system
#         time.sleep(1)

# # def save_records_to_db(records):
# #     for record in records:
# #         HistoricalData.objects.create(
# #             circuit=record["circuit"],
# #             recipe=record["recipe"],
# #             start_timestamp=datetime.strptime(record["start_time"], "%d-%b-%y %H:%M:%S"),
# #             stop_timestamp=datetime.strptime(record["end_time"], "%d-%b-%y %H:%M:%S") if record["end_time"] else None,
# #             operator_id=record["operator_id"],
# #             program=record["program"],
# #             sub_program=record["sub_program"],
# #             pre_rinse_seconds=record["Pre_rinse"]["sec"],
# #             lye_rinse_seconds=record["Lye_rinse"]["sec"],
# #             lye_rinse_strength=record["Lye_rinse"]["strength"],
# #             lye_rinse_temp=record["Lye_rinse"]["temp"],
# #             acid_rinse_seconds=record["Acid_rinse"]["sec"],
# #             acid_rinse_strength=record["Acid_rinse"]["strength"],
# #             acid_rinse_temp=record["Acid_rinse"]["temp"],
# #             sterilization_seconds=record["Sterilization"]["sec"],
# #             sterilization_temp=record["Sterilization"]["temp"],
# #             final_rinse_seconds=record["Final_rinse"]["sec"],
# #             route_cip_status=record["route_cip_status"],
# #             time_taken_sec=record["time_taken_sec"],
# #             soft_water_consumption=record["soft_water"],
# #         )
# #     print("Data saved to the database.")

# # Start the live data processing
# if __name__ == "__main__":
#     get_data()