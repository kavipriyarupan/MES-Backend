from django.urls import path
from .views import get_plc_data

urlpatterns = [
    # Other routes
    path("api/plc-data/", get_plc_data, name="plc_data"),
]