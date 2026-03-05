"""PDF Energy Report Generator using ReportLab."""
import io
from datetime import date
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

from .models import Building, EnergyReading, EmissionFactor
from .benchmarks import get_benchmarks_for_building

GREEN_DARK = colors.HexColor("#0F4C3A")
GREEN_LIGHT = colors.HexColor("#E8F5E9")
GRAY = colors.HexColor("#666666")
LIGHT_GRAY = colors.HexColor("#F5F5F5")

RATING_HEX = {
    "A+": "#00845A", "A": "#22C55E", "B": "#84CC16", "C": "#FACC15",
    "D": "#F59E0B", "E": "#F97316", "F": "#EF4444", "G": "#991B1B",
}

TYPE_LABELS = {
    "electricity": "Electricity", "natural_gas": "Natural Gas",
    "heating_oil": "Heating Oil", "district_heating": "District Heating",
    "water": "Water", "solar_generated": "Solar Generated",
}


def generate_energy_report(building_id):
    building = Building.objects.get(id=building_id)
    readings = EnergyReading.objects.filter(building=building)
    benchmarks = get_benchmarks_for_building(building)

    total_co2 = sum(r.co2_kg for r in readings)
    total_kwh = sum(r.value for r in readings)

    co2_by_type = {}
    kwh_by_type = {}
    for r in readings:
        co2_by_type[r.energy_type] = co2_by_type.get(r.energy_type, 0) + r.co2_kg
        kwh_by_type[r.energy_type] = kwh_by_type.get(r.energy_type, 0) + r.value

    yearly_co2 = total_co2
    co2_per_sqm = yearly_co2 / building.area_sqm if building.area_sqm else 0

    ratings = [(5, "A+"), (10, "A"), (20, "B"), (35, "C"), (50, "D"), (75, "E"), (100, "F")]
    efficiency = "G"
    for threshold, rating in ratings:
        if co2_per_sqm <= threshold:
            efficiency = rating
            break

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Title2", fontSize=22, leading=28, textColor=GREEN_DARK,
                              fontName="Helvetica-Bold", spaceAfter=6))
    styles.add(ParagraphStyle(name="Subtitle", fontSize=11, leading=14, textColor=GRAY,
                              fontName="Helvetica", spaceAfter=20))
    styles.add(ParagraphStyle(name="SectionHeader", fontSize=14, leading=18, textColor=GREEN_DARK,
                              fontName="Helvetica-Bold", spaceBefore=20, spaceAfter=10))
    styles.add(ParagraphStyle(name="BodyText2", fontSize=10, leading=14, textColor=colors.black,
                              fontName="Helvetica", spaceAfter=6))
    styles.add(ParagraphStyle(name="SmallGray", fontSize=8, leading=10, textColor=GRAY,
                              fontName="Helvetica"))

    elements = []

    # Header
    elements.append(Paragraph("GreenHome Energy Report", styles["Title2"]))
    elements.append(Paragraph(
        f"Generated on {date.today().strftime('%d.%m.%Y')} · Reporting Period: 12 Months",
        styles["Subtitle"]))
    elements.append(HRFlowable(width="100%", thickness=2, color=GREEN_DARK))
    elements.append(Spacer(1, 10))

    # Building Info
    elements.append(Paragraph("Building Information", styles["SectionHeader"]))
    building_data = [
        ["Property", "Value"],
        ["Name", building.name],
        ["Type", building.get_building_type_display()],
        ["Address", building.address or "—"],
        ["Living Area", f"{building.area_sqm} m²"],
        ["Construction Year", str(building.construction_year or "—")],
        ["Residents", str(building.num_residents)],
    ]
    t = Table(building_data, colWidths=[5 * cm, 11 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 1), (0, -1), LIGHT_GRAY),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))

    # Efficiency Rating
    elements.append(Paragraph("Energy Efficiency Rating", styles["SectionHeader"]))
    benchmark_co2 = benchmarks["annual"]["co2_per_sqm"]
    is_below = co2_per_sqm <= benchmark_co2
    rating_data = [[
        Paragraph(f'<font size="28" color="{RATING_HEX.get(efficiency, "#999")}">'
                  f'<b>{efficiency}</b></font>', styles["BodyText2"]),
        Paragraph(
            f'<b>{co2_per_sqm:.1f} kg CO₂/m²/year</b><br/>'
            f'German benchmark: {benchmark_co2} kg CO₂/m²/year<br/>'
            f'<font color="{"green" if is_below else "red"}">'
            f'{"Below" if is_below else "Above"} average</font>',
            styles["BodyText2"]),
    ]]
    t = Table(rating_data, colWidths=[3 * cm, 13 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), LIGHT_GRAY),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
        ("PADDING", (0, 0), (-1, -1), 12),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))

    # Consumption Summary
    elements.append(Paragraph("Energy Consumption Summary", styles["SectionHeader"]))
    summary_data = [["Energy Source", "Consumption", "CO₂ Emissions", "Share"]]
    for etype, co2 in sorted(co2_by_type.items(), key=lambda x: -x[1]):
        kwh = kwh_by_type.get(etype, 0)
        share = (co2 / total_co2 * 100) if total_co2 > 0 else 0
        unit = "m³" if etype == "water" else "kWh"
        summary_data.append([
            TYPE_LABELS.get(etype, etype),
            f"{kwh:,.1f} {unit}",
            f"{co2:,.1f} kg CO₂",
            f"{share:.1f}%",
        ])
    summary_data.append([
        Paragraph("<b>Total</b>", styles["BodyText2"]),
        Paragraph(f"<b>{total_kwh:,.1f} kWh</b>", styles["BodyText2"]),
        Paragraph(f"<b>{total_co2:,.1f} kg CO₂</b>", styles["BodyText2"]),
        Paragraph("<b>100%</b>", styles["BodyText2"]),
    ])
    t = Table(summary_data, colWidths=[4.5 * cm, 4 * cm, 4 * cm, 3.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, -1), (-1, -1), GREEN_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))

    # Benchmark Comparison
    elements.append(Paragraph("Comparison with German Averages", styles["SectionHeader"]))
    bench_annual = benchmarks["annual"]
    actual_heating = kwh_by_type.get("natural_gas", 0) + kwh_by_type.get("heating_oil", 0) + kwh_by_type.get("district_heating", 0)

    def compare(actual, benchmark):
        if benchmark == 0:
            return "—"
        pct = ((actual - benchmark) / benchmark) * 100
        if pct < -5:
            return f"↓ {abs(pct):.0f}% below avg"
        elif pct > 5:
            return f"↑ {pct:.0f}% above avg"
        return "≈ Average"

    bench_data = [
        ["Category", "Your Usage", "German Average", "Comparison"],
        ["Electricity", f"{kwh_by_type.get('electricity', 0):,.0f} kWh",
         f"{bench_annual['electricity_kwh']:,} kWh/yr",
         compare(kwh_by_type.get("electricity", 0), bench_annual["electricity_kwh"])],
        ["Heating", f"{actual_heating:,.0f} kWh",
         f"{bench_annual['heating_kwh']:,} kWh/yr",
         compare(actual_heating, bench_annual["heating_kwh"])],
        ["CO₂ Total", f"{total_co2:,.0f} kg",
         f"{bench_annual['total_co2_kg']:,} kg/yr",
         compare(total_co2, bench_annual["total_co2_kg"])],
    ]
    t = Table(bench_data, colWidths=[3.5 * cm, 3.5 * cm, 4 * cm, 5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("ALIGN", (1, 1), (2, -1), "RIGHT"),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))

    # Footer
    elements.append(HRFlowable(width="100%", thickness=1, color=GRAY))
    elements.append(Spacer(1, 6))
    for source_name, source_ref in benchmarks["sources"].items():
        elements.append(Paragraph(f"• {source_name.title()}: {source_ref}", styles["SmallGray"]))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        "Generated by GreenHome Energy Tracker. CO₂ factors: Umweltbundesamt 2024.",
        styles["SmallGray"]))

    doc.build(elements)
    buffer.seek(0)
    return buffer