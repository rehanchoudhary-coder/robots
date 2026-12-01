from backend.models.schemas import RobotRequirementsInput
from backend.recommendation.engine import recommendation_engine

def test_recommendation_categories_coverage():
    req = RobotRequirementsInput(
        budget=25000,
        purpose="Outdoor Inspection",
        environment_id="outdoor_terrain",
        mobility_type="tracked",
        payload_kg=5.0
    )
    res = recommendation_engine.recommend(req)
    categories_present = set(c.category for c in res.selected_components)
    
    assert "microcontroller" in categories_present or "processor" in categories_present
    assert "motors" in categories_present
    assert "battery" in categories_present
    assert "chassis" in categories_present

def test_tracked_chassis_selection():
    req = RobotRequirementsInput(
        budget=30000,
        purpose="Rough Terrain Scout",
        mobility_type="tracked"
    )
    res = recommendation_engine.recommend(req)
    chassis = next((c for c in res.selected_components if c.category == "chassis"), None)
    assert chassis is not None
    assert "tracked" in chassis.id.lower() or "tank" in chassis.name.lower()
