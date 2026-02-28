import random
from datetime import date
from django.core.management.base import BaseCommand
from energy.models import Building, EnergyReading, EmissionFactor, MonthlySummary


class Command(BaseCommand):
    help = "Seed database with realistic German household energy data"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")
        EnergyReading.objects.all().delete()
        MonthlySummary.objects.all().delete()
        Building.objects.all().delete()
        EmissionFactor.objects.all().delete()

        factors = {
            "electricity": (0.380, "Umweltbundesamt 2024 - German grid mix"),
            "natural_gas": (0.201, "Umweltbundesamt 2024"),
            "heating_oil": (0.266, "Umweltbundesamt 2024"),
            "district_heating": (0.120, "AGFW 2024 average"),
            "water": (0.001, "Estimated pumping energy"),
            "solar_generated": (0.0, "Zero direct emissions"),
        }
        for etype, (factor, source) in factors.items():
            EmissionFactor.objects.create(energy_type=etype, factor_kg_per_kwh=factor, source=source)

        buildings_data = [
            {"name": "Schallstadt Apartment", "building_type": "apartment",
             "address": "Hauptstr. 12, 79227 Schallstadt", "area_sqm": 65,
             "construction_year": 1985, "num_residents": 1},
            {"name": "Freiburg Family Home", "building_type": "house",
             "address": "Schwarzwaldstr. 45, 79104 Freiburg", "area_sqm": 140,
             "construction_year": 1972, "num_residents": 4},
            {"name": "Vauban Eco Apartment", "building_type": "apartment",
             "address": "Vaubanallee 8, 79100 Freiburg", "area_sqm": 85,
             "construction_year": 2005, "num_residents": 2},
        ]
        buildings = [Building.objects.create(**d) for d in buildings_data]

        today = date.today()
        start_date = date(today.year - 1, today.month, 1)
        elec = [280, 260, 240, 220, 200, 190, 185, 190, 210, 240, 260, 290]
        gas = [1800, 1500, 1000, 400, 100, 50, 50, 50, 200, 800, 1400, 1800]
        water = [8, 8, 9, 10, 11, 12, 13, 12, 11, 10, 9, 8]

        for building in buildings:
            size_f = building.area_sqm / 80
            res_f = building.num_residents / 2
            eco_f = 0.6 if building.construction_year >= 2000 else 1.0

            for mo in range(12):
                rd = date(start_date.year + (start_date.month + mo - 1) // 12,
                         (start_date.month + mo - 1) % 12 + 1, 15)
                mi = rd.month - 1

                EnergyReading.objects.create(building=building, energy_type="electricity",
                    value=round(elec[mi] * res_f * eco_f * random.uniform(0.85, 1.15), 1),
                    unit="kwh", date=rd)

                if building.name != "Vauban Eco Apartment":
                    gv = gas[mi] * size_f * eco_f * random.uniform(0.85, 1.15)
                    if gv > 10:
                        EnergyReading.objects.create(building=building, energy_type="natural_gas",
                            value=round(gv, 1), unit="kwh", date=rd)
                else:
                    hv = gas[mi] * size_f * 0.5 * random.uniform(0.85, 1.15)
                    if hv > 10:
                        EnergyReading.objects.create(building=building, energy_type="district_heating",
                            value=round(hv, 1), unit="kwh", date=rd)

                EnergyReading.objects.create(building=building, energy_type="water",
                    value=round(water[mi] * res_f * random.uniform(0.9, 1.1), 1),
                    unit="m3", date=rd)

        # Compute monthly summaries
        for building in buildings:
            for mo in range(12):
                rd = date(start_date.year + (start_date.month + mo - 1) // 12,
                         (start_date.month + mo - 1) % 12 + 1, 1)
                readings = EnergyReading.objects.filter(
                    building=building, date__year=rd.year, date__month=rd.month)
                if readings.exists():
                    s, _ = MonthlySummary.objects.get_or_create(
                        building=building, year=rd.year, month=rd.month)
                    s.total_kwh = sum(r.value for r in readings)
                    s.total_co2_kg = sum(r.co2_kg for r in readings)
                    s.electricity_kwh = sum(r.value for r in readings.filter(energy_type="electricity"))
                    s.gas_kwh = sum(r.value for r in readings.filter(energy_type="natural_gas"))
                    s.heating_kwh = sum(r.value for r in readings.filter(
                        energy_type__in=["heating_oil", "district_heating"]))
                    s.water_m3 = sum(r.value for r in readings.filter(energy_type="water"))
                    s.save()

        self.stdout.write(self.style.SUCCESS("Database seeded successfully!"))