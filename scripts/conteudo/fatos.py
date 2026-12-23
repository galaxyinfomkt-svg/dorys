"""Ficha de fatos por cidade para os redatores (fase 2, 22/12/2026).
Junta: data/cities/<cidade>.json (Census 2020, Gazetteer, ZIP, saude local, instalacoes de saude com fonte)
+ bloco medido copiado de ~/repos/waterfront-conteudo/data/facts/_measured.json (ACS 2020-24, NOAA, USGS, MACRIS)
+ distancia/direcao de Marlborough (linha reta) e 8 vizinhas atendidas.
Saida: data/facts/<cidade>-ma.json e data/facts/_company.json.
uso: python scripts/conteudo/fatos.py"""
import json, math, os

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = lambda *p: os.path.join(R, "data", *p)
MEAS = os.path.expanduser("~/repos/waterfront-conteudo/data/facts/_measured.json")
BASE = (42.3459, -71.5523)  # Marlborough, data/company.json


def dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))


def bearing(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    deg = (math.degrees(math.atan2(y, x)) + 360) % 360
    return ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"][int((deg + 22.5) // 45) % 8]


def main():
    slugs = json.load(open(D("locations-index.json")))
    meas = json.load(open(MEAS, encoding="utf-8"))
    cities = {s: json.load(open(D("cities", s[:-3] + ".json"), encoding="utf-8")) for s in slugs}
    pos = {s: (c["geo"]["lat"], c["geo"]["lng"]) for s, c in cities.items()}
    os.makedirs(D("facts"), exist_ok=True)
    for s, c in cities.items():
        hl = c.get("healthcareLandscape") or {}
        near = sorted((dist(pos[s], pos[o]), o) for o in slugs if o != s)[:8]
        f = {
            "slug": s, "name": c["name"], "county": c.get("county") + " County", "region": c.get("region"),
            "municipalType": (c.get("geo") or {}).get("municipalType"),
            "zipCodes": c.get("zipCodes"),
            "population2020": (c.get("population") or {}).get("value"),
            "landSqMi": round((c.get("geo") or {}).get("landSqMi") or 0, 1),
            "waterSqMi": round((c.get("geo") or {}).get("waterSqMi") or 0, 1),
            "fromMarlborough": {"miles": round(dist(BASE, pos[s]), 1), "direction": bearing(BASE, pos[s]),
                                "note": "straight line from our Marlborough base"},
            "nearbyServed": [{"slug": o, "name": cities[o]["name"], "miles": round(d, 1)} for d, o in near],
            "healthcareSettings": {
                "facilities": [{k: v for k, v in x.items() if k in ("name", "type")} for x in hl.get("majorFacilities") or []],
                "healthSystems": hl.get("healthSystems"),
                "dominantFacilityType": hl.get("dominantFacilityType"),
                "medicalCorridors": hl.get("medicalCorridors"),
                "note": hl.get("note"),
                "RULE": "Market context only. These facilities are NOT clients. Never imply we clean them. Say 'practices near X' at most.",
            },
            "localHealth": {k: (c.get("localHealth") or {}).get(k) for k in ("boardOfHealthName", "boardOfHealthUrl")},
            "measured": meas.get(s[:-3]),
            "sources": "Census 2020 + Gazetteer (population, area); USPS (ZIP); municipal site (health dept); ACS 2020-2024 (housing, heating); NOAA RCC-ACIS 1991-2020 (frost nights, precipitation); USGS (elevation); MACRIS via MassGIS (historic inventory); MassGIS (utilities)",
        }
        json.dump(f, open(D("facts", s + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    co = json.load(open(D("company.json"), encoding="utf-8"))
    json.dump({
        "allowed": {
            "name": co["shortName"], "founder": co["founder"], "founderTitle": co["founderTitle"],
            "founderClinicalYears": co["yearsClinicalExperience"], "base": "Marlborough, MA",
            "phone": co["phoneDisplay"], "hours": co["hours"], "citiesServed": co["citiesServed"],
            "freeOnSiteAssessment": True, "ownership": "Black-owned and women-owned business (never MBE/WBE)",
        },
        "forbidden": ["prices or rates", "guarantees", "best / #1 / top-rated", "star ratings or review counts",
                      "number of jobs/facilities/clients", "licensed / certified / insured claims about the company",
                      "MBE / WBE / CIMS", "naming any facility as a client", "testimonials", "GHL / GoHighLevel",
                      "response-time promises"],
        "note": "Massachusetts does not license cleaning companies. Insurance figures stay out of the written text.",
    }, open(D("facts", "_company.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("fichas:", len(cities))


if __name__ == "__main__":
    main()
