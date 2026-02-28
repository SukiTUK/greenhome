from rest_framework import serializers
from .models import Building, EnergyReading, EmissionFactor, MonthlySummary


class EnergyReadingSerializer(serializers.ModelSerializer):
    co2_kg = serializers.FloatField(read_only=True)
    energy_type_display = serializers.CharField(source="get_energy_type_display", read_only=True)

    class Meta:
        model = EnergyReading
        fields = ["id", "building", "energy_type", "energy_type_display",
                  "value", "unit", "date", "notes", "co2_kg", "created_at"]


class BuildingSerializer(serializers.ModelSerializer):
    building_type_display = serializers.CharField(source="get_building_type_display", read_only=True)
    total_readings = serializers.SerializerMethodField()

    class Meta:
        model = Building
        fields = ["id", "name", "building_type", "building_type_display",
                  "address", "area_sqm", "construction_year", "num_residents",
                  "total_readings", "created_at", "updated_at"]

    def get_total_readings(self, obj):
        return obj.readings.count()


class BuildingDetailSerializer(BuildingSerializer):
    recent_readings = serializers.SerializerMethodField()

    class Meta(BuildingSerializer.Meta):
        fields = BuildingSerializer.Meta.fields + ["recent_readings"]

    def get_recent_readings(self, obj):
        readings = obj.readings.all()[:10]
        return EnergyReadingSerializer(readings, many=True).data


class EmissionFactorSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmissionFactor
        fields = ["id", "energy_type", "factor_kg_per_kwh", "source", "updated_at"]


class MonthlySummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = MonthlySummary
        fields = ["id", "building", "year", "month", "total_kwh", "total_co2_kg",
                  "electricity_kwh", "gas_kwh", "heating_kwh", "water_m3", "updated_at"]