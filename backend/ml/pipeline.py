import os
import json
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_absolute_error, root_mean_squared_error, r2_score
)
import joblib
from backend.config.settings import settings

MODEL_SAVE_PATH = os.path.join(settings.BASE_DIR, "models", "trained", "robot_ml_pipeline.pkl")
DATASET_SAVE_PATH = os.path.join(settings.DATA_DIR, "training", "synthetic_simulation_dataset.csv")

class MLPipeline:
    def __init__(self):
        self.clf_success = None
        self.reg_battery = None
        self.reg_score = None
        self.metrics: Dict[str, Any] = {}
        self.load_or_train()

    def generate_synthetic_dataset(self, num_samples: int = 1500) -> pd.DataFrame:
        """Generates structured synthetic simulation dataset based on physics & kinematics equations."""
        np.random.seed(42)

        data = []
        for _ in range(num_samples):
            robot_weight = np.random.uniform(0.5, 12.0)  # kg
            motor_torque = np.random.uniform(0.1, 5.0)   # Nm
            motor_rpm = np.random.uniform(100, 10000)
            battery_capacity = np.random.uniform(15.0, 80.0)  # Wh
            sensor_range = np.random.uniform(1.0, 20.0)  # meters
            sensor_accuracy = np.random.uniform(0.6, 0.99)
            has_camera = np.random.choice([0, 1])
            has_lidar = np.random.choice([0, 1])

            env_size = np.random.uniform(50, 4000)  # sq m
            obstacle_density_val = np.random.uniform(0.5, 3.0)  # obstacles per 100 sq m
            surface_friction = np.random.uniform(0.4, 0.95)
            lighting_val = np.random.uniform(0.2, 1.0)  # 0.2 dark to 1.0 bright
            task_distance = np.random.uniform(10, 100)  # meters
            payload = np.random.uniform(0.0, 8.0)  # kg

            # Physics equations for Targets
            total_mass = robot_weight + payload
            torque_demand = total_mass * (1.0 - surface_friction + 0.3)
            torque_ratio = motor_torque / max(0.1, torque_demand)

            # Effective Sensor Coverage
            sensor_coverage = (sensor_range / 20.0) * sensor_accuracy * 100.0
            if has_lidar:
                sensor_coverage += 25.0
            if has_camera and lighting_val > 0.5:
                sensor_coverage += 15.0
            sensor_coverage = min(99.0, max(20.0, sensor_coverage))

            # Obstacle Avoidance %
            avoidance_pct = sensor_coverage * (1.0 - (obstacle_density_val / 10.0))
            avoidance_pct = min(98.0, max(15.0, avoidance_pct))

            # Speed (m/s)
            speed_ms = (motor_rpm / 1000.0) * surface_friction * min(1.5, torque_ratio)
            speed_ms = max(0.2, min(3.0, speed_ms))

            # Operating Time & Energy
            power_draw_w = 4.0 + (total_mass * 1.5) + (speed_ms * 2.0)
            est_runtime_mins = (battery_capacity / power_draw_w) * 60.0
            travel_time_mins = (task_distance / (speed_ms * 60.0))

            battery_consumed_pct = min(100.0, (travel_time_mins / max(1.0, est_runtime_mins)) * 100.0)
            
            # Task Success Binary Target
            success_score = (avoidance_pct * 0.4) + (min(100.0, torque_ratio * 50) * 0.3) + (sensor_coverage * 0.3)
            task_success = 1 if (success_score > 55.0 and battery_consumed_pct < 90.0) else 0

            overall_perf_score = min(99.0, max(10.0, (success_score * 0.7) + ((100.0 - battery_consumed_pct) * 0.3)))

            data.append({
                'robot_weight': round(robot_weight, 2),
                'motor_torque': round(motor_torque, 2),
                'motor_rpm': int(motor_rpm),
                'battery_capacity': round(battery_capacity, 2),
                'sensor_range': round(sensor_range, 2),
                'sensor_accuracy': round(sensor_accuracy, 2),
                'has_camera': has_camera,
                'has_lidar': has_lidar,
                'env_size': round(env_size, 1),
                'obstacle_density_val': round(obstacle_density_val, 2),
                'surface_friction': round(surface_friction, 2),
                'lighting_val': round(lighting_val, 2),
                'task_distance': round(task_distance, 1),
                'payload': round(payload, 2),
                'predicted_task_success': task_success,
                'predicted_battery_consumption': round(battery_consumed_pct, 2),
                'predicted_performance_score': round(overall_perf_score, 2)
            })

        df = pd.DataFrame(data)
        os.makedirs(os.path.dirname(DATASET_SAVE_PATH), exist_ok=True)
        df.to_csv(DATASET_SAVE_PATH, index=False)
        return df

    def load_or_train(self):
        """Train models if not present, otherwise load existing saved models."""
        if os.path.exists(MODEL_SAVE_PATH):
            try:
                saved = joblib.load(MODEL_SAVE_PATH)
                self.clf_success = saved['clf_success']
                self.reg_battery = saved['reg_battery']
                self.reg_score = saved['reg_score']
                self.metrics = saved['metrics']
                print("[ML Pipeline] Loaded pre-trained Scikit-Learn ML models successfully.")
                return
            except Exception as e:
                print(f"[ML Pipeline Note] Loading saved model failed ({e}). Re-training pipeline.")

        self.train_pipeline()

    def train_pipeline(self):
        """Trains Classification & Regression models and computes evaluation metrics."""
        print("[ML Pipeline] Training new ML pipeline...")
        df = self.generate_synthetic_dataset(1500)

        features = [
            'robot_weight', 'motor_torque', 'motor_rpm', 'battery_capacity',
            'sensor_range', 'sensor_accuracy', 'has_camera', 'has_lidar',
            'env_size', 'obstacle_density_val', 'surface_friction', 'lighting_val',
            'task_distance', 'payload'
        ]

        X = df[features]
        y_cls = df['predicted_task_success']
        y_reg_batt = df['predicted_battery_consumption']
        y_reg_score = df['predicted_performance_score']

        X_train, X_test, y_train_cls, y_test_cls = train_test_split(X, y_cls, test_size=0.2, random_state=42)
        _, _, y_train_batt, y_test_batt = train_test_split(X, y_reg_batt, test_size=0.2, random_state=42)
        _, _, y_train_score, y_test_score = train_test_split(X, y_reg_score, test_size=0.2, random_state=42)

        # 1. Random Forest Classifier for Task Success
        self.clf_success = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
        self.clf_success.fit(X_train, y_train_cls)
        y_pred_cls = self.clf_success.predict(X_test)

        acc = accuracy_score(y_test_cls, y_pred_cls)
        prec = precision_score(y_test_cls, y_pred_cls, zero_division=0)
        rec = recall_score(y_test_cls, y_pred_cls, zero_division=0)
        f1 = f1_score(y_test_cls, y_pred_cls, zero_division=0)

        # 2. Gradient Boosting Regressor for Battery Consumption
        self.reg_battery = GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=42)
        self.reg_battery.fit(X_train, y_train_batt)
        y_pred_batt = self.reg_battery.predict(X_test)

        mae_batt = mean_absolute_error(y_test_batt, y_pred_batt)
        rmse_batt = root_mean_squared_error(y_test_batt, y_pred_batt)
        r2_batt = r2_score(y_test_batt, y_pred_batt)

        # 3. Random Forest Regressor for Performance Score
        self.reg_score = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
        self.reg_score.fit(X_train, y_train_score)
        y_pred_score = self.reg_score.predict(X_test)

        mae_score = mean_absolute_error(y_test_score, y_pred_score)
        rmse_score = root_mean_squared_error(y_test_score, y_pred_score)
        r2_score_val = r2_score(y_test_score, y_pred_score)

        self.metrics = {
            "classification": {
                "accuracy": round(float(acc), 4),
                "precision": round(float(prec), 4),
                "recall": round(float(rec), 4),
                "f1_score": round(float(f1), 4)
            },
            "battery_regression": {
                "mae": round(float(mae_batt), 4),
                "rmse": round(float(rmse_batt), 4),
                "r2_score": round(float(r2_batt), 4)
            },
            "performance_regression": {
                "mae": round(float(mae_score), 4),
                "rmse": round(float(rmse_score), 4),
                "r2_score": round(float(r2_score_val), 4)
            },
            "dataset_info": {
                "total_samples": len(df),
                "features_count": len(features),
                "train_samples": len(X_train),
                "test_samples": len(X_test)
            }
        }

        os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
        joblib.dump({
            'clf_success': self.clf_success,
            'reg_battery': self.reg_battery,
            'reg_score': self.reg_score,
            'metrics': self.metrics
        }, MODEL_SAVE_PATH)

        print("[ML Pipeline] Training complete. Saved model to:", MODEL_SAVE_PATH)

    def predict(self, input_features: Dict[str, float]) -> Dict[str, Any]:
        """Predicts task success probability, expected battery consumption, and overall performance score."""
        features_order = [
            'robot_weight', 'motor_torque', 'motor_rpm', 'battery_capacity',
            'sensor_range', 'sensor_accuracy', 'has_camera', 'has_lidar',
            'env_size', 'obstacle_density_val', 'surface_friction', 'lighting_val',
            'task_distance', 'payload'
        ]

        vec = np.array([[input_features.get(f, 1.0) for f in features_order]])

        pred_cls = self.clf_success.predict(vec)[0]
        pred_prob_cls = self.clf_success.predict_proba(vec)[0][1] if hasattr(self.clf_success, 'predict_proba') else float(pred_cls)
        pred_batt = float(self.reg_battery.predict(vec)[0])
        pred_score = float(self.reg_score.predict(vec)[0])

        return {
            "predicted_task_success": int(pred_cls),
            "task_success_probability_pct": round(float(pred_prob_cls) * 100.0, 1),
            "predicted_battery_consumption_pct": round(min(100.0, max(1.0, pred_batt)), 1),
            "predicted_performance_score": round(min(99.0, max(10.0, pred_score)), 1),
            "model_evaluation_metrics": self.metrics
        }

ml_pipeline = MLPipeline()
