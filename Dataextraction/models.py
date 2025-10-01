from django.db import models

# class PLCData(models.Model):
#     tag_name = models.CharField(max_length=100)
#     int_value = models.IntegerField(null=True, blank=True)
#     float_value = models.FloatField(null=True, blank=True)
#     # string_value = models.CharField(max_length=255, null=True, blank=True)
#     # bool_value = models.BooleanField(null=True, blank=True)
#     timestamp = models.DateTimeField(auto_now_add=True)  # Only this

#     class Meta:
#         db_table = 'plc_data'  # Explicitly define the table name

#     def __str__(self):
#         return f'{self.tag_name} - {self.int_value}, {self.float_value},'
from django.db import models

class PLCData(models.Model):
    id = models.AutoField(primary_key=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    # Define all fields from plc_live_data
    C3F1_ACID_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F2_ACID_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F1_ACID_DRAIN = models.FloatField(null=True, blank=True)
    C3F2_ACID_DRAIN = models.FloatField(null=True, blank=True)
    C3F1_ACID_RECOVERED_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F2_ACID_RECOVERED_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F1_ACID_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F2_ACID_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F1_ACID_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F2_ACID_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F1_CT03_ACTUAL = models.FloatField(null=True, blank=True)
    C3F1_DRAIN_PV = models.FloatField(null=True, blank=True)
    C3F2_DRAIN_PV = models.FloatField(null=True, blank=True)
    C3F1_DRAIN_START = models.BooleanField(null=True, blank=True)
    C3F2_DRAIN_START = models.BooleanField(null=True, blank=True)
    C3F1_FINAL_RINSE_FRESH_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F2_FINAL_RINSE_FRESH_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F1_FINAL_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F2_FINAL_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F1_FINAL_RINSE_RECOV_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F2_FINAL_RINSE_RECOV_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F1_FINAL_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F2_FINAL_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F1_FINAL_RINSE_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F2_FINAL_RINSE_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F1_INT_FRESH_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F2_INT_FRESH_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F1_INT_RECOV_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F2_INT_RECOV_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F1_INT_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F2_INT_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F1_INTERMEDIATE_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F2_INTERMEDIATE_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F1_INTERMEDIATE_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F2_INTERMEDIATE_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F1_LYE_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F2_LYE_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F1_LYE_DRAIN = models.FloatField(null=True, blank=True)
    C3F2_LYE_DRAIN = models.FloatField(null=True, blank=True)
    C3F1_LYE_RECOVERED_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F2_LYE_RECOVERED_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F1_LYE_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F2_LYE_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F1_LYE_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F2_LYE_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F1_OBJ1_SUBOBJ = models.IntegerField(null=True, blank=True)
    C3F1_OBJ3_SUBOBJ = models.IntegerField(null=True, blank=True)
    C3F2_OBJ4_SUBOBJ = models.IntegerField(null=True, blank=True)
    C3F1_OPERATOR_ID = models.IntegerField(null=True, blank=True)
    C3F2_OPERATOR_ID = models.IntegerField(null=True, blank=True)
    C3F1_PRE_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F2_PRE_RINSE_PV = models.FloatField(null=True, blank=True)
    C3F1_PRE_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F2_PRE_RINSE_START = models.BooleanField(null=True, blank=True)
    C3F1_PRERINSE_FRESH_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F2_PRERINSE_FRESH_WATER_CONSUM = models.FloatField(null=True, blank=True)
    C3F1_PRERINSE_FRESH_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F2_PRERINSE_FRESH_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F1_RECIPE_NO = models.SmallIntegerField(null=True, blank=True)
    C3F2_RECIPE_NO = models.SmallIntegerField(null=True, blank=True)
    C3F2_RECIPE_NO1 = models.SmallIntegerField(null=True, blank=True)
    C3F1_ROUTE_CIP_COMPLETE = models.BooleanField(null=True, blank=True)
    C3F2_ROUTE_CIP_COMPLETE = models.BooleanField(null=True, blank=True)
    C3F1_ROUTE_NO = models.IntegerField(null=True, blank=True)
    C3F2_ROUTE_NO = models.IntegerField(null=True, blank=True)
    C3F1_START = models.BooleanField(null=True, blank=True)
    C3F2_START = models.BooleanField(null=True, blank=True)
    C3F1_STERIL_START = models.BooleanField(null=True, blank=True)
    C3F2_STERIL_START = models.BooleanField(null=True, blank=True)
    C3F1_STERILIZATION_HOT_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F2_STERILIZATION_HOT_WATER_DRAIN = models.FloatField(null=True, blank=True)
    C3F1_STR_HOT_WATER_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F2_STR_HOT_WATER_CONSUMPTION = models.FloatField(null=True, blank=True)
    C3F1_STR_HOT_WATER_RECO_CONSUM = models.FloatField(null=True, blank=True)
    C3F2_STR_HOT_WATER_RECO_CONSUM = models.FloatField(null=True, blank=True)
    C3F1_STR_PV = models.FloatField(null=True, blank=True)
    C3F2_STR_PV = models.FloatField(null=True, blank=True)
    C3F1_TT05_ACTUAL = models.FloatField(null=True, blank=True)
    C3F2_CT04_ACTUAL = models.FloatField(null=True, blank=True)
    C3F2_TT06_ACTUAL = models.FloatField(null=True, blank=True)
    FT01_ACTUAL = models.FloatField(null=True, blank=True)
    FT01_TOTALIZED_VALUE = models.FloatField(null=True, blank=True)
    FT02_TOTALIZED_VALUE = models.FloatField(null=True, blank=True)
    SOFT_WATER_CONSUMPTION = models.FloatField(null=True, blank=True)
    THERMAL_CONSUMPTION = models.FloatField(null=True, blank=True)

    class Meta:
        db_table = 'plc_live_data_2'

    def __str__(self):
        return f"PLC Data Entry {self.id}"



class HistoricalData(models.Model):
    id = models.AutoField(primary_key=True)
    circuit = models.CharField(max_length=20)
    recipe = models.CharField(max_length=50)
    
    start_timestamp = models.DateTimeField(null=True, blank=True)
    stop_timestamp = models.DateTimeField(null=True, blank=True)

    operator_id = models.IntegerField(null=True, blank=True)
    program = models.CharField(max_length=50)
    sub_program = models.CharField(max_length=50, null=True, blank=True)

    pre_rinse_seconds = models.IntegerField(default=0)

    lye_rinse_seconds = models.IntegerField(default=0)
    lye_rinse_strength = models.FloatField(null=True, blank=True)
    lye_rinse_temp = models.FloatField(null=True, blank=True)

    acid_rinse_seconds = models.IntegerField(default=0)
    acid_rinse_strength = models.FloatField(null=True, blank=True)
    acid_rinse_temp = models.FloatField(null=True, blank=True)

    sterilization_seconds = models.IntegerField(default=0)
    sterilization_temp = models.FloatField(null=True, blank=True)

    final_rinse_seconds = models.IntegerField(default=0)

    route_cip_status = models.CharField(max_length=50, default="Not Completed")
    time_taken_sec = models.IntegerField(default=0)
    soft_water_consumption = models.FloatField(default=0.0)


    class Meta:
        db_table = 'historical_data'

    def __str__(self):
        return f"{self.circuit} - {self.start_timestamp}"
    
class ToggleData(models.Model):
    id = models.AutoField(primary_key=True)
    timestamp = models.DateTimeField(auto_now_add=True)  # Automatically records insertion time
    user_id = models.CharField(max_length=255)  # Add a default

    custom_seconds = models.IntegerField(default=0)

    class Meta:
        db_table = 'toggle_data'

    def __str__(self):
        return ""