from typing import Dict, List


def classify_hazard(
    region: str,
    slope: float,
    rainfall: float,
    temperature: float,
    glacier_movement: float = 0.0,
    soil_moisture: float = 0.0,
    river_level: float = 0.0,
) -> Dict[str, object]:
    """Classify mountain hazards using simple, interpretable safety rules."""
    evidence: List[str] = []

    if river_level >= 70 or rainfall >= 45 or soil_moisture >= 75:
        hazard_type = "Flood Risk"
        evidence.append("High rainfall, river level, or soil saturation suggest flood conditions.")
    elif slope >= 35 and rainfall >= 25 and soil_moisture >= 60:
        hazard_type = "Landslide Risk"
        evidence.append("Steep terrain with heavy rain and wet soil points to slope instability.")
    elif glacier_movement >= 15 and temperature >= 5:
        hazard_type = "Glacier Instability Risk"
        evidence.append("Rapid glacier movement and warming temperatures may increase ice fall risk.")
    else:
        hazard_type = "Low Risk"
        evidence.append("Conditions appear stable, though monitoring remains important.")

    if hazard_type == "Flood Risk":
        if river_level >= 85 or rainfall >= 55:
            risk_level = "High Risk"
            recommended_action = "Move to higher ground immediately and avoid river crossings."
        else:
            risk_level = "Medium Risk"
            recommended_action = "Monitor river levels closely and prepare an evacuation route."
    elif hazard_type == "Landslide Risk":
        if slope >= 42 or rainfall >= 40:
            risk_level = "High Risk"
            recommended_action = "Avoid steep slopes, stay clear of valleys, and move to safer ground."
        else:
            risk_level = "Medium Risk"
            recommended_action = "Limit travel on unstable slopes and watch for cracks or ground movement."
    elif hazard_type == "Glacier Instability Risk":
        if glacier_movement >= 22 or temperature >= 18:
            risk_level = "High Risk"
            recommended_action = "Avoid glacier routes and ice-covered zones until conditions improve."
        else:
            risk_level = "Medium Risk"
            recommended_action = "Restrict travel near glacier margins and monitor for crevasses."
    else:
        risk_level = "Low Risk"
        recommended_action = "Continue routine monitoring and follow local guidance."

    confidence = 0.0
    if risk_level == "High Risk":
        confidence = 88.0
    elif risk_level == "Medium Risk":
        confidence = 76.0
    else:
        confidence = 70.0

    return {
        "region": region,
        "hazard_type": hazard_type,
        "risk_level": risk_level,
        "confidence": round(confidence, 2),
        "evidence": evidence,
        "recommended_action": recommended_action,
    }
