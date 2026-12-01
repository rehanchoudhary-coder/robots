from backend.models.schemas import RobotRequirementsInput
from backend.recommendation.engine import recommendation_engine

def test_budget_calculation_within_limit():
    req = RobotRequirementsInput(
        budget=15000,
        purpose="Warehouse Delivery",
        environment_id="warehouse"
    )
    res = recommendation_engine.recommend(req)
    assert res.total_cost <= req.budget
    assert res.budget_remaining == req.budget - res.total_cost
    assert res.total_cost > 0

def test_low_budget_handling():
    req = RobotRequirementsInput(
        budget=5000,
        purpose="Simple Rover",
        environment_id="indoor_room"
    )
    res = recommendation_engine.recommend(req)
    assert res.total_cost <= req.budget
    assert len(res.selected_components) > 0
