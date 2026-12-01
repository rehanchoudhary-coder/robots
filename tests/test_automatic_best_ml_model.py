import os
import joblib
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.ml.evaluation import ml_evaluator, SAVED_MODELS_DIR

client = TestClient(app)

def test_multi_model_training_and_counts():
    """Verify all 8 regression and 6 classification algorithms are trained and evaluated."""
    res = ml_evaluator.evaluate_models()

    assert "dataset_info" in res
    assert "classification" in res
    assert "regression" in res

    # 8 Regression Models
    reg_models = res["regression"]["models"]
    assert len(reg_models) == 8
    reg_names = [m["model_name"] for m in reg_models]
    assert "Linear Regression" in reg_names
    assert "Ridge Regression" in reg_names
    assert "Decision Tree Regressor" in reg_names
    assert "Random Forest Regressor" in reg_names
    assert "Gradient Boosting Regressor" in reg_names
    assert "Extra Trees Regressor" in reg_names
    assert "Support Vector Regressor" in reg_names
    assert "HistGradientBoosting Regressor" in reg_names

    # 6 Classification Models
    cls_models = res["classification"]["models"]
    assert len(cls_models) == 6
    cls_names = [m["model_name"] for m in cls_models]
    assert "Logistic Regression" in cls_names
    assert "Decision Tree Classifier" in cls_names
    assert "Random Forest Classifier" in cls_names
    assert "Gradient Boosting Classifier" in cls_names
    assert "Support Vector Classifier" in cls_names
    assert "Extra Trees Classifier" in cls_names

def test_data_integrity_splits_and_leakage_guard():
    """Verify strict 70/15/15 train/val/test splits and zero data leakage."""
    res = ml_evaluator.evaluate_models()
    info = res["dataset_info"]

    assert info["total_samples"] == 1000
    assert info["train_samples"] in [699, 700]
    assert info["val_samples"] in [150, 151]
    assert info["test_samples"] == 150
    assert info["train_samples"] + info["val_samples"] + info["test_samples"] == 1000
    assert "Strictly Isolated" in info["data_integrity"]

def test_automatic_best_model_selection_criteria():
    """Verify that winning models are dynamically selected using primary validation metrics."""
    res = ml_evaluator.evaluate_models()

    # Regression: Winner must have highest validation R²
    reg_models = res["regression"]["models"]
    best_reg = next(m for m in reg_models if m["is_best"])
    assert best_reg["model_name"] == res["regression"]["best_model"]
    for m in reg_models:
        assert best_reg["r2_score"] >= m["r2_score"]

    # Classification: Winner must have highest validation F1-score
    cls_models = res["classification"]["models"]
    best_cls = next(m for m in cls_models if m["is_best"])
    assert best_cls["model_name"] == res["classification"]["best_model"]
    for m in cls_models:
        assert best_cls["f1_score"] >= m["f1_score"]

def test_final_untouched_test_evaluation():
    """Verify that winning models have detailed test-set metrics and actual vs predicted values."""
    res = ml_evaluator.evaluate_models()

    # Regressor Test Details
    reg_details = res["regression"]["best_model_details"]
    assert "test_r2_score" in reg_details
    assert "test_mae" in reg_details
    assert "test_rmse" in reg_details
    assert len(reg_details["sample_predictions"]) >= 5
    for s in reg_details["sample_predictions"]:
        assert "actual" in s
        assert "predicted" in s
        assert "absolute_error" in s
        assert abs(round(abs(s["actual"] - s["predicted"]), 2) - s["absolute_error"]) <= 0.02

    # Classifier Test Details
    cls_details = res["classification"]["best_model_details"]
    assert "test_accuracy_pct" in cls_details
    assert "test_precision_pct" in cls_details
    assert "test_recall_pct" in cls_details
    assert "test_f1_score" in cls_details
    assert "confusion_matrix" in cls_details
    cm = cls_details["confusion_matrix"]
    assert "tn" in cm and "fp" in cm and "fn" in cm and "tp" in cm
    assert len(cls_details["sample_predictions"]) >= 5

def test_saved_models_persisted_and_loadable():
    """Verify that winning models are saved to disk with their scalers and metadata."""
    res = ml_evaluator.evaluate_models()
    paths = res["saved_model_paths"]

    assert os.path.exists(paths["regressor"])
    assert os.path.exists(paths["classifier"])

    reg_payload = joblib.load(paths["regressor"])
    cls_payload = joblib.load(paths["classifier"])

    assert "model" in reg_payload
    assert "scaler" in reg_payload
    assert "algorithm_name" in reg_payload
    assert reg_payload["algorithm_name"] == res["regression"]["best_model"]

    assert "model" in cls_payload
    assert "scaler" in cls_payload
    assert "algorithm_name" in cls_payload
    assert cls_payload["algorithm_name"] == res["classification"]["best_model"]

def test_prediction_using_winning_models():
    """Verify inference pipeline generates predictions using the selected winning models."""
    input_data = {
        "start_x": 2.0,
        "start_y": 2.0,
        "goal_x": 26.0,
        "goal_y": 16.0,
        "static_objects": 14,
        "dynamic_objects": 4,
        "path_length_m": 32.5,
        "computation_time_ms": 45.0
    }

    pred = ml_evaluator.predict_with_best_models(input_data)

    assert "predicted_energy_efficiency_pct" in pred
    assert 0.0 <= pred["predicted_energy_efficiency_pct"] <= 100.0
    assert "predicted_pathfinding_success" in pred
    assert pred["predicted_pathfinding_success"] in [0, 1]
    assert "predicted_success_label" in pred
    assert "success_probability_pct" in pred
    assert "winning_regressor" in pred
    assert "winning_classifier" in pred

def test_api_ml_routes():
    """Verify the FastAPI ML endpoints for evaluation, retraining, and prediction."""
    from backend.api.routes import get_ml_model_evaluation, retrain_and_select_best_models, predict_with_best_models

    # 1. GET /api/ml/evaluation
    data_eval = get_ml_model_evaluation()
    assert data_eval["regression"]["best_model"] is not None
    assert data_eval["classification"]["best_model"] is not None

    # 2. POST /api/ml/predict
    payload = {
        "start_x": 4.0,
        "start_y": 4.0,
        "goal_x": 20.0,
        "goal_y": 12.0,
        "path_length_m": 25.0
    }
    data_pred = predict_with_best_models(payload)
    assert "predicted_energy_efficiency_pct" in data_pred
    assert "predicted_pathfinding_success" in data_pred
    assert "winning_regressor" in data_pred
    assert "winning_classifier" in data_pred

    # 3. POST /api/ml/retrain
    data_retrain = retrain_and_select_best_models()
    assert data_retrain["model_training_status"] == "AUTOMATICALLY_TRAINED_SELECTED_AND_PERSISTED"
