from django.shortcuts import render
from django.http import JsonResponse
from .models import PLCData
# PLCData is we have to create a model then defined it


def store_plc_data(request):
    if request.method =='POST':
        int_value=request.POST.get("int_value")
        real_value = request.POST.get("real_value")
        # bool_value = request.POST.get("bool_value") == "true"

        plc_data = PLCData.objects.create(
            int_value=int_value, real_value=real_value, 
        )
        plc_data.save()

        return JsonResponse({"status": "success", "message": "Data stored successfully!"})

    return JsonResponse({"status": "error", "message": "Invalid request"})
    