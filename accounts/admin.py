from django.contrib import admin
from .models import CustomUser
 
class CustomUserAdmin(admin.ModelAdmin):
     list_display = ('user_id', 'name', 'role_id', 'created_by', 'created_at', 'updated_at')
     search_fields = ['user_id', 'name']
     ordering = ['created_at']
 
 
admin.site.register(CustomUser, CustomUserAdmin)