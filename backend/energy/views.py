from datetime import date, timedelta
from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import Building, EnergyReading, EmissionFactor, MonthlySummary
from .serializers import (
    BuildingSerializer, BuildingDetailSerializer,
    EnergyReadingSerializer, EmissionFactorSerializer, MonthlySummarySerializer,
)
from .benchmarks import get_benchmarks_for_building
from .reports import generate_energy_report


class BuildingViewSet(viewsets.ModelViewSet):
    queryset = Building.objects.all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return BuildingDetailSerializer
        return BuildingSerializer

    @action(detail=True, methods=["get"])
    def dashboard(self, request, pk=None):
        building = self.get_object()
        today = date.today()
        current_month_start = today.replace(day=1)
        last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)

        readings = EnergyReading.objects.filter(building=building)

        totals = {"total_co2": 0, "total_kwh": 0}
        co2_by_type = {}
        for reading in readings:
            co2 = reading.co2_kg
            totals["total_co2"] += co2
            totals["total_kwh"] += reading.value
            co2_by_type[reading.energy_type] = co2_by_type.get(reading.energy_type, 0) + co2

        current_month_co2 = sum(
            r.co2_kg for r in readings.filter(date__gte=current_month_start)
        )
        last_month_co2 = sum(
            r.co2_kg for r in readings.filter(
                date__gte=last_month_start, date__lt=current_month_start
            )
        )
        mom_change = ((current_month_co2 - last_month_co2) / last_month_co2 * 100) if last_month_co2 > 0 else 0

        summaries = MonthlySummary.objects.filter(building=building)[:12]

        yearly_co2 = sum(r.co2_kg for r in readings.filter(date__gte=today - timedelta(days=365)))
        co2_per_sqm = yearly_co2 / building.area_sqm if building.area_sqm else 0

        ratings = [(5, "A+"), (10, "A"), (20, "B"), (35, "C"), (50, "D"), (75, "E"), (100, "F")]
        efficiency = "G"
        for threshold, rating in ratings:
            if co2_per_sqm <= threshold:
                efficiency = rating
                break

        return Response({
            "total_co2_kg": round(totals["total_co2"], 2),
            "total_kwh": round(totals["total_kwh"], 2),
            "month_over_month_change": round(mom_change, 1),
            "co2_by_type": {k: round(v, 2) for k, v in co2_by_type.items()},
            "monthly_trends": MonthlySummarySerializer(summaries, many=True).data,
            "efficiency_rating": efficiency,
            "avg_co2_per_sqm": round(co2_per_sqm, 2),
        })

    @action(detail=True, methods=["get"])
    def benchmarks(self, request, pk=None):
        building = self.get_object()
        return Response(get_benchmarks_for_building(building))

    @action(detail=True, methods=["get"])
    def report(self, request, pk=None):
        building = self.get_object()
        pdf_buffer = generate_energy_report(building.id)
        response = HttpResponse(pdf_buffer.read(), content_type="application/pdf")
        filename = f"GreenHome_Report_{building.name.replace(' ', '_')}_{date.today()}.pdf"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        response["Access-Control-Expose-Headers"] = "Content-Disposition"
        return response


class EnergyReadingViewSet(viewsets.ModelViewSet):
    serializer_class = EnergyReadingSerializer

    def get_queryset(self):
        queryset = EnergyReading.objects.all()
        building_id = self.request.query_params.get("building")
        energy_type = self.request.query_params.get("energy_type")
        date_from = self.request.query_params.get("date_from")
        date_to = self.request.query_params.get("date_to")
        if building_id:
            queryset = queryset.filter(building_id=building_id)
        if energy_type:
            queryset = queryset.filter(energy_type=energy_type)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset

    def perform_create(self, serializer):
        reading = serializer.save()
        summary, _ = MonthlySummary.objects.get_or_create(
            building=reading.building, year=reading.date.year, month=reading.date.month,
        )
        month_readings = EnergyReading.objects.filter(
            building=reading.building, date__year=reading.date.year, date__month=reading.date.month,
        )
        summary.total_kwh = sum(r.value for r in month_readings)
        summary.total_co2_kg = sum(r.co2_kg for r in month_readings)
        summary.electricity_kwh = sum(r.value for r in month_readings.filter(energy_type="electricity"))
        summary.gas_kwh = sum(r.value for r in month_readings.filter(energy_type="natural_gas"))
        summary.heating_kwh = sum(r.value for r in month_readings.filter(energy_type__in=["heating_oil", "district_heating"]))
        summary.water_m3 = sum(r.value for r in month_readings.filter(energy_type="water"))
        summary.save()


class EmissionFactorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EmissionFactor.objects.all()
    serializer_class = EmissionFactorSerializer


@api_view(["GET"])
def api_overview(request):
    return Response({
        "message": "GreenHome Energy Tracker API",
        "version": "1.0.0",
        "endpoints": {
            "buildings": "/api/buildings/",
            "readings": "/api/readings/",
            "emission_factors": "/api/emission-factors/",
            "dashboard": "/api/buildings/{id}/dashboard/",
            "benchmarks": "/api/buildings/{id}/benchmarks/",
            "report": "/api/buildings/{id}/report/",
        },
    })