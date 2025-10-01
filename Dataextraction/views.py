import json
from django.http import JsonResponse
from django.views import View
from .map import fetch_and_process_data
from .models import PLCData
from django.shortcuts import render
from django.utils.decorators import sync_and_async_middleware
from .models import ToggleData
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import localtime
from .models import HistoricalData
from django.views.decorators.csrf import csrf_exempt
class PLCDataView(View):
    def get(self, request):
        data = fetch_and_process_data()
        return JsonResponse({"data": data})
from django.views import View
from django.http import JsonResponse
from .models import HistoricalData, PLCData  # Assuming these are your models

class HistoryView(View):
    def get(self, request):
        try:
            historical_records = HistoricalData.objects.all().order_by('-start_timestamp')
            data = []
            for record in historical_records:
                record_dict = {
                    "circuit": record.circuit,
                    "recipe": record.recipe,
                    "start_timestamp": record.start_timestamp.strftime("%d-%b-%y %H:%M:%S"),
                    "stop_timestamp": record.stop_timestamp.strftime("%d-%b-%y %H:%M:%S") if record.stop_timestamp else None,
                    "operator_id": record.operator_id,
                    "program": record.program,
                    "sub_program": record.sub_program,
                    "pre_rinse_seconds": record.pre_rinse_seconds,
                    "lye_rinse_seconds": record.lye_rinse_seconds,
                    "lye_rinse_strength": float(record.lye_rinse_strength) if record.lye_rinse_strength is not None else None,
                    "lye_rinse_temp": float(record.lye_rinse_temp) if record.lye_rinse_temp is not None else None,
                    "acid_rinse_seconds": record.acid_rinse_seconds,
                    "acid_rinse_strength": float(record.acid_rinse_strength) if record.acid_rinse_strength is not None else None,
                    "acid_rinse_temp": float(record.acid_rinse_temp) if record.acid_rinse_temp is not None else None,
                    "sterilization_seconds": record.sterilization_seconds,
                    "sterilization_temp": float(record.sterilization_temp) if record.sterilization_temp is not None else None,
                    "final_rinse_seconds": record.final_rinse_seconds,
                    "route_cip_status": record.route_cip_status,
                    "time_taken_sec": record.time_taken_sec,
                    "soft_water_consumption": float(record.soft_water_consumption) if record.soft_water_consumption is not None else None,
                }

                detailed_records = []
                if record.stop_timestamp:
                    plc_records = PLCData.objects.filter(
                        timestamp__gte=record.start_timestamp,
                        timestamp__lte=record.stop_timestamp
                    ).order_by('timestamp')

                    circuit_prefix = "C3F1" if record.circuit == "Circuit1" else "C3F2" if record.circuit == "Circuit2" else None

                    # Define keys for strength, temperature, and PV values based on circuit
                    if circuit_prefix == "C3F1":
                        strength_key = f"{circuit_prefix}_CT03_ACTUAL"
                        temperature_key = f"{circuit_prefix}_TT05_ACTUAL"
                        pre_rinse_pv_key = f"{circuit_prefix}_PRE_RINSE_PV"
                        lye_rinse_pv_key = f"{circuit_prefix}_LYE_RINSE_PV"
                        acid_rinse_pv_key = f"{circuit_prefix}_ACID_RINSE_PV"
                        steril_pv_key = f"{circuit_prefix}_STERIL_PV"
                        final_rinse_pv_key = f"{circuit_prefix}_FINAL_RINSE_PV"
                    elif circuit_prefix == "C3F2":
                        strength_key = f"{circuit_prefix}_CT04_ACTUAL"
                        temperature_key = f"{circuit_prefix}_TT06_ACTUAL"
                        pre_rinse_pv_key = f"{circuit_prefix}_PRE_RINSE_PV"
                        lye_rinse_pv_key = f"{circuit_prefix}_LYE_RINSE_PV"
                        acid_rinse_pv_key = f"{circuit_prefix}_ACID_RINSE_PV"
                        steril_pv_key = f"{circuit_prefix}_STERIL_PV"
                        final_rinse_pv_key = f"{circuit_prefix}_FINAL_RINSE_PV"
                    else:
                        strength_key = None
                        temperature_key = None
                        pre_rinse_pv_key = None
                        lye_rinse_pv_key = None
                        acid_rinse_pv_key = None
                        steril_pv_key = None
                        final_rinse_pv_key = None

                    # Track previous states to detect transitions
                    previous_states = {
                        "pre_rinse": 0,
                        "lye_rinse": 0,
                        "acid_rinse": 0,
                        "sterilization": 0,
                        "final_rinse": 0,
                    }

                    for plc_record in plc_records:
                        # Fetch current strength, temperature, and PV values
                        current_strength = float(getattr(plc_record, strength_key, 0)) if strength_key and hasattr(plc_record, strength_key) and getattr(plc_record, strength_key) is not None else 0
                        current_temp = float(getattr(plc_record, temperature_key, 0)) if temperature_key and hasattr(plc_record, temperature_key) and getattr(plc_record, temperature_key) is not None else 0
                        pre_rinse_pv = float(getattr(plc_record, pre_rinse_pv_key, 0)) if pre_rinse_pv_key and hasattr(plc_record, pre_rinse_pv_key) and getattr(plc_record, pre_rinse_pv_key) is not None else 0
                        lye_rinse_pv = float(getattr(plc_record, lye_rinse_pv_key, 0)) if lye_rinse_pv_key and hasattr(plc_record, lye_rinse_pv_key) and getattr(plc_record, lye_rinse_pv_key) is not None else 0
                        acid_rinse_pv = float(getattr(plc_record, acid_rinse_pv_key, 0)) if acid_rinse_pv_key and hasattr(plc_record, acid_rinse_pv_key) and getattr(plc_record, acid_rinse_pv_key) is not None else 0
                        steril_pv = float(getattr(plc_record, steril_pv_key, 0)) if steril_pv_key and hasattr(plc_record, steril_pv_key) and getattr(plc_record, steril_pv_key) is not None else 0
                        final_rinse_pv = float(getattr(plc_record, final_rinse_pv_key, 0)) if final_rinse_pv_key and hasattr(plc_record, final_rinse_pv_key) and getattr(plc_record, final_rinse_pv_key) is not None else 0

                        # Check for transitions in each subprocess
                        for subprocess, state_key, pv_key in [
                            ("pre_rinse", f"{circuit_prefix}_PRE_RINSE_START", pre_rinse_pv_key),
                            ("lye_rinse", f"{circuit_prefix}_LYE_RINSE_START", lye_rinse_pv_key),
                            ("acid_rinse", f"{circuit_prefix}_ACID_RINSE_START", acid_rinse_pv_key),
                            ("sterilization", f"{circuit_prefix}_STERIL_START", steril_pv_key),
                            ("final_rinse", f"{circuit_prefix}_FINAL_RINSE_START", final_rinse_pv_key),
                        ]:
                            current_state = getattr(plc_record, state_key, 0)

                            # Detect transition (start or stop)
                            if current_state != previous_states[subprocess]:
                                process_name = f"{subprocess}_{'started' if current_state == 1 else 'stopped'}"

                                # Use PV value for the corresponding subprocess duration
                                subprocess_seconds = float(getattr(plc_record, pv_key, 0)) if pv_key and hasattr(plc_record, pv_key) and getattr(plc_record, pv_key) is not None else 0

                                detailed_dict = {
                                    "circuit": record.circuit,
                                    "recipe": record.recipe,
                                    "timestamp": plc_record.timestamp.strftime("%d-%b-%y %H:%M:%S"),
                                    "operator_id": record.operator_id,
                                    "program": record.program,
                                    "sub_program": record.sub_program,
                                    "pre_rinse_seconds": subprocess_seconds if subprocess == "pre_rinse" else 0,
                                    "lye_rinse_seconds": subprocess_seconds if subprocess == "lye_rinse" else 0,
                                    "lye_rinse_strength": current_strength if subprocess == "lye_rinse" else 0,
                                    "lye_rinse_temp": current_temp if subprocess == "lye_rinse" else 0,
                                    "acid_rinse_seconds": subprocess_seconds if subprocess == "acid_rinse" else 0,
                                    "acid_rinse_strength": current_strength if subprocess == "acid_rinse" else 0,
                                    "acid_rinse_temp": current_temp if subprocess == "acid_rinse" else 0,
                                    "sterilization_seconds": subprocess_seconds if subprocess == "sterilization" else 0,
                                    "sterilization_temp": current_temp if subprocess == "sterilization" else 0,
                                    "final_rinse_seconds": subprocess_seconds if subprocess == "final_rinse" else 0,
                                    "route_cip_status": record.route_cip_status,
                                    "soft_water_consumption": float(plc_record.SOFT_WATER_CONSUMPTION) if hasattr(plc_record, 'SOFT_WATER_CONSUMPTION') and plc_record.SOFT_WATER_CONSUMPTION is not None else 0,
                                    "process_name": process_name,
                                }
                                detailed_records.append(detailed_dict)

                                # Update previous state
                                previous_states[subprocess] = current_state

                record_dict["detailed_records"] = detailed_records
                data.append(record_dict)

            return JsonResponse({"status": "success", "data": data}, status=200)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

def live_data_view(request):
    return render(request, "dataextraction/live_data.html")
  
@csrf_exempt  # Disable CSRF for this view
def update_toggle_seconds(request):
    if request.method == "POST":
        try:
            # Ensure the user is authenticated (check for Authorization token)
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return JsonResponse({"status": "error", "message": "Unauthorized"}, status=401)

            request_body = request.body.decode('utf-8')  # Decode request body
            if not request_body:
                return JsonResponse({"status": "error", "message": "Empty request body"}, status=400)

            data = json.loads(request_body)  # Parse JSON
            user_id = str(data.get("user_id"))
            custom_seconds = int(data.get("custom_seconds", 0))

            # Validate data
            if user_id is None or not isinstance(custom_seconds, int):
                return JsonResponse({"status": "error", "message": "Invalid data"}, status=400)

            # Create ToggleData entry
            toggle_entry = ToggleData.objects.create(user_id=user_id, custom_seconds=custom_seconds)
            local_timestamp = localtime(toggle_entry.timestamp).strftime('%Y-%m-%d %H:%M:%S')

            return JsonResponse({
                "status": "success",
                "user_id": toggle_entry.user_id,
                "custom_seconds": toggle_entry.custom_seconds,
                "timestamp": local_timestamp
            })

        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "Invalid JSON format"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)

def get_last_updated_toggle(request):
    if request.method == "GET":
        try:
            last_entry = ToggleData.objects.order_by('-timestamp').first()
            
            if not last_entry:
                return JsonResponse({"status": "error", "message": "No data available"}, status=404)
            
            local_timestamp = localtime(last_entry.timestamp).strftime('%Y-%m-%d %H:%M:%S')
            
            return JsonResponse({
                "status": "success",
                "user_id": last_entry.user_id,
                "custom_seconds": last_entry.custom_seconds,
                "timestamp": local_timestamp
            })
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)
    
    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)
