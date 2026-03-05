from datetime import date, timedelta
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Building, EnergyReading, EmissionFactor, MonthlySummary


class EmissionFactorModelTest(TestCase):
    def setUp(self):
        EmissionFactor.objects.create(
            energy_type="electricity", factor_kg_per_kwh=0.380,
            source="Umweltbundesamt 2024"
        )

    def test_get_factor_from_database(self):
        self.assertEqual(EmissionFactor.get_factor("electricity"), 0.380)

    def test_get_factor_falls_back_to_defaults(self):
        self.assertEqual(EmissionFactor.get_factor("natural_gas"), 0.201)

    def test_get_factor_unknown_type_returns_zero(self):
        self.assertEqual(EmissionFactor.get_factor("nuclear"), 0.0)

    def test_solar_has_zero_emissions(self):
        self.assertEqual(EmissionFactor.get_factor("solar_generated"), 0.0)


class BuildingModelTest(TestCase):
    def test_create_building(self):
        building = Building.objects.create(
            name="Test Apartment", building_type="apartment",
            area_sqm=65, num_residents=2,
        )
        self.assertEqual(str(building), "Test Apartment (Apartment)")

    def test_building_ordering(self):
        Building.objects.create(name="First", area_sqm=50)
        Building.objects.create(name="Second", area_sqm=60)
        buildings = list(Building.objects.all())
        self.assertEqual(buildings[0].name, "Second")


class EnergyReadingModelTest(TestCase):
    def setUp(self):
        self.building = Building.objects.create(name="Test", area_sqm=80, num_residents=2)
        EmissionFactor.objects.create(energy_type="electricity", factor_kg_per_kwh=0.380)

    def test_co2_calculation_electricity(self):
        reading = EnergyReading.objects.create(
            building=self.building, energy_type="electricity",
            value=100, unit="kwh", date=date.today(),
        )
        self.assertAlmostEqual(reading.co2_kg, 38.0, places=1)

    def test_co2_calculation_gas(self):
        reading = EnergyReading.objects.create(
            building=self.building, energy_type="natural_gas",
            value=1000, unit="kwh", date=date.today(),
        )
        self.assertAlmostEqual(reading.co2_kg, 201.0, places=1)

    def test_co2_solar_is_zero(self):
        reading = EnergyReading.objects.create(
            building=self.building, energy_type="solar_generated",
            value=500, unit="kwh", date=date(2025, 6, 15),
        )
        self.assertEqual(reading.co2_kg, 0.0)

    def test_unique_together_constraint(self):
        EnergyReading.objects.create(
            building=self.building, energy_type="electricity",
            value=100, unit="kwh", date=date(2025, 1, 15),
        )
        with self.assertRaises(Exception):
            EnergyReading.objects.create(
                building=self.building, energy_type="electricity",
                value=200, unit="kwh", date=date(2025, 1, 15),
            )


class BuildingAPITest(APITestCase):
    def setUp(self):
        self.building = Building.objects.create(
            name="API Test", building_type="apartment",
            address="Teststr. 1, Freiburg", area_sqm=75,
            construction_year=1990, num_residents=2,
        )

    def test_list_buildings(self):
        response = self.client.get("/api/buildings/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_building(self):
        response = self.client.post("/api/buildings/", {
            "name": "New", "building_type": "house",
            "area_sqm": 120, "num_residents": 3,
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Building.objects.count(), 2)

    def test_create_building_invalid_area(self):
        response = self.client.post("/api/buildings/", {
            "name": "Bad", "area_sqm": 0,
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_building_detail(self):
        response = self.client.get(f"/api/buildings/{self.building.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("recent_readings", response.json())

    def test_update_building(self):
        response = self.client.patch(
            f"/api/buildings/{self.building.id}/",
            {"name": "Updated"}, format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.building.refresh_from_db()
        self.assertEqual(self.building.name, "Updated")

    def test_delete_building(self):
        response = self.client.delete(f"/api/buildings/{self.building.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


class EnergyReadingAPITest(APITestCase):
    def setUp(self):
        self.building = Building.objects.create(name="Test", area_sqm=80)
        EmissionFactor.objects.create(energy_type="electricity", factor_kg_per_kwh=0.380)

    def test_create_reading(self):
        response = self.client.post("/api/readings/", {
            "building": self.building.id, "energy_type": "electricity",
            "value": 250, "unit": "kwh", "date": "2025-06-15",
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertAlmostEqual(response.json()["co2_kg"], 95.0, places=1)

    def test_create_reading_updates_monthly_summary(self):
        self.client.post("/api/readings/", {
            "building": self.building.id, "energy_type": "electricity",
            "value": 250, "unit": "kwh", "date": "2025-06-15",
        })
        summary = MonthlySummary.objects.get(building=self.building, year=2025, month=6)
        self.assertEqual(summary.electricity_kwh, 250)

    def test_filter_by_building(self):
        other = Building.objects.create(name="Other", area_sqm=50)
        EnergyReading.objects.create(building=self.building, energy_type="electricity",
                                     value=100, unit="kwh", date=date(2025, 1, 15))
        EnergyReading.objects.create(building=other, energy_type="electricity",
                                     value=200, unit="kwh", date=date(2025, 1, 15))
        response = self.client.get(f"/api/readings/?building={self.building.id}")
        results = response.json().get("results", response.json())
        self.assertEqual(len(results), 1)

    def test_filter_by_date_range(self):
        EnergyReading.objects.create(building=self.building, energy_type="electricity",
                                     value=100, unit="kwh", date=date(2025, 1, 15))
        EnergyReading.objects.create(building=self.building, energy_type="electricity",
                                     value=200, unit="kwh", date=date(2025, 6, 15))
        response = self.client.get("/api/readings/?date_from=2025-05-01&date_to=2025-07-01")
        results = response.json().get("results", response.json())
        self.assertEqual(len(results), 1)


class DashboardAPITest(APITestCase):
    def setUp(self):
        EmissionFactor.objects.create(energy_type="electricity", factor_kg_per_kwh=0.380)
        EmissionFactor.objects.create(energy_type="natural_gas", factor_kg_per_kwh=0.201)
        self.building = Building.objects.create(name="Dashboard Test", area_sqm=80)
        EnergyReading.objects.create(building=self.building, energy_type="electricity",
                                     value=250, unit="kwh", date=date.today().replace(day=15))
        EnergyReading.objects.create(building=self.building, energy_type="natural_gas",
                                     value=800, unit="kwh", date=date.today().replace(day=15))

    def test_dashboard_returns_totals(self):
        response = self.client.get(f"/api/buildings/{self.building.id}/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(response.json()["total_co2_kg"], 0)

    def test_dashboard_co2_by_type(self):
        response = self.client.get(f"/api/buildings/{self.building.id}/dashboard/")
        data = response.json()
        self.assertIn("electricity", data["co2_by_type"])
        self.assertIn("natural_gas", data["co2_by_type"])

    def test_dashboard_efficiency_rating(self):
        response = self.client.get(f"/api/buildings/{self.building.id}/dashboard/")
        self.assertIn(response.json()["efficiency_rating"],
                      ["A+", "A", "B", "C", "D", "E", "F", "G"])


class BenchmarkAPITest(APITestCase):
    def setUp(self):
        self.building = Building.objects.create(
            name="Benchmark Test", area_sqm=80,
            construction_year=1985, num_residents=2,
        )

    def test_benchmarks_endpoint(self):
        response = self.client.get(f"/api/buildings/{self.building.id}/benchmarks/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertIn("annual", data)
        self.assertIn("electricity_kwh", data["annual"])
        self.assertEqual(data["annual"]["electricity_kwh"], 2500)

    def test_benchmarks_heating_by_age(self):
        response = self.client.get(f"/api/buildings/{self.building.id}/benchmarks/")
        data = response.json()
        self.assertEqual(data["annual"]["heating_kwh"], 10400)


class APIOverviewTest(APITestCase):
    def test_api_overview(self):
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("benchmarks", response.json()["endpoints"])
        self.assertIn("report", response.json()["endpoints"])