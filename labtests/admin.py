from django.contrib import admin
from .models import TestMenuMaster, AssayMaster

@admin.register(TestMenuMaster)
class TestMenuAdmin(admin.ModelAdmin):
    list_display = ['menu_code', 'menu_name', 'department', 'status']

@admin.register(AssayMaster)
class AssayAdmin(admin.ModelAdmin):
    list_display = ['assay_code', 'assay_name', 'menu', 'sample_type', 'status']
    list_filter = ['status', 'sample_type']
    search_fields = ['assay_code', 'assay_name']
