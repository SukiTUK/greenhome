from django.db import models
from django.core.validators import MinValueValidator


class Building(models.Model):
    BUILDING_TYPES = [
        ("apartment", "Apartment"),
        ("house", "Single-Family House"),
        ("townhouse", "Townhouse"),
        ("office", "Office"),
    ]

    name = models.CharField(max_length=200)
    building_type = models.CharField(max_length=20, choices=BUILDING_TYPES, default="apartment")
    address = models.CharField(max_length=500, blank=True)
    area_sqm = models.FloatField(validators=[MinValueValidator(1)])
    construction_year = models.IntegerField(null=True, blank=True)
    num_residents = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_building_type_display()})"


class EmissionFactor(models.Model):
    energy_type = models.CharField(max_length=20, unique=True)
    factor_kg_per_kwh = models.FloatField()
    source = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    DEFAULTS = {
        "electricity": 0.380,
        "natural_gas": 0.201,
        "heating_oil": 0.266,
        "district_heating": 0.120,
        "water": 0.001,
        "solar_generated": 0.0,
    }

    def __str__(self):
        return f"{self.energy_type}: {self.factor_kg_per_kwh} kg CO2/kWh"

    @classmethod
    def get_factor(cls, energy_type):
        try:
            return cls.objects.get(energy_type=energy_type).factor_kg_per_kwh
        except cls.DoesNotExist:
            return cls.DEFAULTS.get(energy_type, 0.0)


class EnergyReading(models.Model):
    ENERGY_TYPES = [
        ("electricity", "Electricity"),
        ("natural_gas", "Natural Gas"),
        ("heating_oil", "Heating Oil"),
        ("district_heating", "District Heating"),
        ("water", "Water"),
        ("solar_generated", "Solar Generated"),
    ]
    UNITS = [
        ("kwh", "kWh"),
        ("m3", "m³"),
        ("liters", "Liters"),
    ]

    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="readings")
    energy_type = models.CharField(max_length=20, choices=ENERGY_TYPES)
    value = models.FloatField(validators=[MinValueValidator(0)])
    unit = models.CharField(max_length=10, choices=UNITS, default="kwh")
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        unique_together = ["building", "energy_type", "date"]

    def __str__(self):
        return f"{self.building.name} - {self.get_energy_type_display()}: {self.value} {self.unit}"

    @property
    def co2_kg(self):
        return self.value * EmissionFactor.get_factor(self.energy_type)


class MonthlySummary(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="monthly_summaries")
    year = models.IntegerField()
    month = models.IntegerField()
    total_kwh = models.FloatField(default=0)
    total_co2_kg = models.FloatField(default=0)
    electricity_kwh = models.FloatField(default=0)
    gas_kwh = models.FloatField(default=0)
    heating_kwh = models.FloatField(default=0)
    water_m3 = models.FloatField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-year", "-month"]
        unique_together = ["building", "year", "month"]