from django.urls import path
from .views import PLCDataView
from .views import live_data_view,update_toggle_seconds,HistoryView,get_last_updated_toggle


urlpatterns = [
    path('plc-data/', PLCDataView.as_view(), name='plc-data'),
    path('historical-data/',HistoryView.as_view(), name='historical-data'),
     path('update-toggle-seconds/', update_toggle_seconds, name='update_toggle_seconds'),
    path("live-data/", live_data_view, name="live_data"),
    path("last-update-seconds/",get_last_updated_toggle,name='custom-seconds')
    
]

