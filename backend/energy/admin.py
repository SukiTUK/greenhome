from django.contrib import admin
from .models import Building, EnergyReading, EmissionFactor, MonthlySummary

@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ["name", "building_type", "area_sqm", "num_residents", "created_at"]

@admin.register(EnergyReading)
class EnergyReadingAdmin(admin.ModelAdmin):
    list_display = ["building", "energy_type", "value", "unit", "date"]

@admin.register(EmissionFactor)
class EmissionFactorAdmin(admin.ModelAdmin):
    list_display = ["energy_type", "factor_kg_per_kwh", "source"]

@admin.register(MonthlySummary)
class MonthlySummaryAdmin(admin.ModelAdmin):
    list_display = ["building", "year", "month", "total_kwh", "total_co2_kg"]