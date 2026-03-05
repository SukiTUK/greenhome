"""
German household energy benchmarks.
Sources: BDEW 2024, Statistisches Bundesamt, Heizspiegel Deutschland 2024
"""

ELECTRICITY_BY_RESIDENTS = {
    1: 1500, 2: 2500, 3: 3500, 4: 4250, 5: 5000,
}

HEATING_BY_BUILDING_AGE = {
    "pre_1970": 160, "1970_1990": 130, "1990_2005": 100,
    "2005_2015": 70, "post_2015": 45,
}

WATER_PER_PERSON_M3 = 46.3


def get_electricity_benchmark(num_residents):
    if num_residents in ELECTRICITY_BY_RESIDENTS:
        return ELECTRICITY_BY_RESIDENTS[num_residents]
    if num_residents > 5:
        return 5000 + (num_residents - 5) * 500
    return 1500


def get_heating_benchmark(construction_year, area_sqm):
    if construction_year is None:
        kwh_per_sqm = 130
    elif construction_year < 1970:
        kwh_per_sqm = HEATING_BY_BUILDING_AGE["pre_1970"]
    elif construction_year < 1990:
        kwh_per_sqm = HEATING_BY_BUILDING_AGE["1970_1990"]
    elif construction_year < 2005:
        kwh_per_sqm = HEATING_BY_BUILDING_AGE["1990_2005"]
    elif construction_year < 2015:
        kwh_per_sqm = HEATING_BY_BUILDING_AGE["2005_2015"]
    else:
        kwh_per_sqm = HEATING_BY_BUILDING_AGE["post_2015"]
    return kwh_per_sqm * area_sqm


def get_water_benchmark(num_residents):
    return WATER_PER_PERSON_M3 * num_residents


def get_benchmarks_for_building(building):
    annual_electricity = get_electricity_benchmark(building.num_residents)
    annual_heating = get_heating_benchmark(building.construction_year, building.area_sqm)
    annual_water = get_water_benchmark(building.num_residents)
    annual_co2 = (
        annual_electricity * 0.380 +
        annual_heating * 0.201 +
        annual_water * 0.001
    )
    return {
        "annual": {
            "electricity_kwh": round(annual_electricity),
            "heating_kwh": round(annual_heating),
            "water_m3": round(annual_water, 1),
            "total_co2_kg": round(annual_co2, 1),
            "co2_per_sqm": round(annual_co2 / building.area_sqm, 1),
        },
        "monthly": {
            "electricity_kwh": round(annual_electricity / 12, 1),
            "heating_kwh": round(annual_heating / 12, 1),
            "water_m3": round(annual_water / 12, 1),
            "total_co2_kg": round(annual_co2 / 12, 1),
        },
        "sources": {
            "electricity": "BDEW Stromverbrauch 2024",
            "heating": "Heizspiegel Deutschland 2024",
            "water": "BDEW Wasserfakten 2024",
            "co2_factors": "Umweltbundesamt 2024",
        },
    }