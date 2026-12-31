# Notes: scores are screening-level, not a hydrological model.
# Elevation above the nearest watercourse dominates risk.
# Drainage capacity is compared with peak rainfall intensity.
# Impervious surfaces convert rain to runoff almost instantly.
# Historical floods are the strongest real-world predictor.
# Use official flood maps for insurance or construction.
"""Flood risk scoring from site and rainfall factors."""
from dataclasses import dataclass

@dataclass
class Site:
    name: str
    elevation_above_river_m: float
    distance_to_river_m: float
    drainage_capacity_mm_h: float
    impervious_fraction: float   # 0..1 paved/built share
    historical_floods_30y: int

def clamp(v, lo=0.0, hi=100.0): return max(lo, min(hi, v))

def factor_scores(site, rainfall_mm_h):
    return {
        "low_elevation": clamp(100 - site.elevation_above_river_m * 12),
        "river_proximity": clamp(100 - site.distance_to_river_m / 10),
        "rainfall_vs_drainage": clamp(rainfall_mm_h / max(site.drainage_capacity_mm_h, 1) * 70),
        "impervious_surface": clamp(site.impervious_fraction * 100),
        "flood_history": clamp(site.historical_floods_30y * 18),
    }

WEIGHTS = {"low_elevation":0.28,"river_proximity":0.20,"rainfall_vs_drainage":0.27,
           "impervious_surface":0.12,"flood_history":0.13}

def risk_score(site, rainfall_mm_h):
    scores = factor_scores(site, rainfall_mm_h)
    return sum(scores[k] * WEIGHTS[k] for k in scores), scores

def band(score):
    return "Low" if score < 30 else "Moderate" if score < 55 else \
           "High" if score < 75 else "Severe"

ACTIONS = {"Low":"Standard drainage maintenance.",
           "Moderate":"Clear drains, raise stored goods, monitor forecasts.",
           "High":"Sandbags, move valuables upstairs, plan evacuation route.",
           "Severe":"Evacuate low floors early; do not cross flooded roads."}

def assess(site, rainfall_mm_h):
    score, scores = risk_score(site, rainfall_mm_h)
    print(f"\n{site.name} at {rainfall_mm_h} mm/h rain: risk {score:.0f}/100 ({band(score)})")
    for name, value in sorted(scores.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<24} {value:5.0f}  (weight {WEIGHTS[name]:.2f})")
    print(f"  Action: {ACTIONS[band(score)]}")
    return score

def main():
    print("Flood Risk Assessor")
    riverside = Site("Riverside colony", 1.5, 80, 25, 0.75, 4)
    hilltown = Site("Hill town ward", 18, 900, 40, 0.45, 0)
    farm = Site("Farm lowland", 3.0, 350, 15, 0.10, 2)
    for site in (riverside, hilltown, farm):
        assess(site, rainfall_mm_h=45)
    print("\nSame riverside colony, extreme cloudburst:")
    assess(riverside, rainfall_mm_h=90)

if __name__ == "__main__":
    main()
