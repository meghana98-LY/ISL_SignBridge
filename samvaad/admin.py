from django.contrib import admin
from .models import Conversion

@admin.register(Conversion)
class ConversionAdmin(admin.ModelAdmin):
    list_display = ("mode", "input_text", "output_text", "created_at")
    list_filter = ("mode",)
    search_fields = ("input_text", "output_text")
