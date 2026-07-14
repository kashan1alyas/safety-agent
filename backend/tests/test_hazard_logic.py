import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "hazard_logic.py"

spec = importlib.util.spec_from_file_location("hazard_logic", MODULE_PATH)
hazard_logic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hazard_logic)


def test_classify_hazard_detects_flood_and_landslide_signals():
    flood_result = hazard_logic.classify_hazard(
        region="Hunza Valley",
        slope=25,
        rainfall=55,
        temperature=18,
        glacier_movement=20,
        soil_moisture=80,
        river_level=75,
    )
    assert flood_result["hazard_type"] == "Flood Risk"
    assert flood_result["risk_level"] == "High Risk"

    landslide_result = hazard_logic.classify_hazard(
        region="Skardu Road",
        slope=42,
        rainfall=38,
        temperature=12,
        glacier_movement=15,
        soil_moisture=72,
        river_level=30,
    )
    assert landslide_result["hazard_type"] == "Landslide Risk"
    assert landslide_result["risk_level"] in {"Medium Risk", "High Risk"}
