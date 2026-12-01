import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score, classification_report, mean_squared_error, r2_score, f1_score
)
import joblib

def main():
    print("=" * 75)
    print("  ROBOSIM MULTI-MODEL MACHINE LEARNING EVALUATION & TRAINING PIPELINE")
    print("=" * 75)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(base_dir, "dataset", "pathfinding_robot_navigation_dataset.csv")

    if not os.path.exists(dataset_path):
        # Fallback to Downloads path if local not found
        fallback = r"C:\Users\REHAN CHOUDHARY\Downloads\pathfinding_robot_navigation_dataset.csv"
        if os.path.exists(fallback):
            dataset_path = fallback
        else:
            print(f"Error: Dataset not found at {dataset_path} or {fallback}")
            return

    print(f"Loading navigation dataset from: {dataset_path}")
    df = pd.read_csv(dataset_path)
    print(f"Dataset Shape: {df.shape[0]} rows, {df.shape[1]} columns\n")

    feature_cols = [
        'Start Position (X)', 'Start Position (Y)',
        'Destination Position (X)', 'Destination Position (Y)',
        'Static Object Count', 'Dynamic Object Count',
        'Path Length (m)', 'Obstacle Height (m)', 'Obstacle Width (m)', 'Obstacle Depth (m)',
        'Computation Time (ms)'
    ]

    target_cls = 'Pathfinding Success'
    target_reg = 'Energy Efficiency (%)'

    clean_df = df.dropna(subset=feature_cols + [target_cls, target_reg])
    X = clean_df[feature_cols]
    y_cls = clean_df[target_cls].astype(int)
    y_reg = clean_df[target_reg].astype(float)

    X_train, X_test, y_train_cls, y_test_cls = train_test_split(
        X, y_cls, test_size=0.20, random_state=42, stratify=y_cls
    )
    _, _, y_train_reg, y_test_reg = train_test_split(
        X, y_reg, test_size=0.20, random_state=42
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print("=" * 75)
    print("  1. EVALUATING CLASSIFICATION MODELS (Target: Pathfinding Success)")
    print("=" * 75)

    cls_models = {
        "Random Forest Classifier": RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42),
        "Gradient Boosting Classifier": GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=4, random_state=42),
        "Decision Tree Classifier": DecisionTreeClassifier(max_depth=6, random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42)
    }

    cls_benchmarks = []
    trained_cls = {}
    for name, model in cls_models.items():
        xtr = X_train_scaled if name == "Logistic Regression" else X_train
        xte = X_test_scaled if name == "Logistic Regression" else X_test
        model.fit(xtr, y_train_cls)
        preds = model.predict(xte)
        acc = accuracy_score(y_test_cls, preds)
        f1 = f1_score(y_test_cls, preds, zero_division=0)
        cls_benchmarks.append({"Model": name, "Accuracy (%)": round(acc * 100, 2), "F1-Score": round(f1, 4)})
        trained_cls[name] = model

    cls_df = pd.DataFrame(cls_benchmarks).sort_values(by="F1-Score", ascending=False)
    print(cls_df.to_string(index=False))

    print("\n" + "=" * 75)
    print("  2. EVALUATING REGRESSION MODELS (Target: Energy Efficiency %)")
    print("=" * 75)

    reg_models = {
        "Gradient Boosting Regressor": GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=4, random_state=42),
        "Random Forest Regressor": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
        "Ridge Regression": Ridge(alpha=1.0, random_state=42),
        "Decision Tree Regressor": DecisionTreeRegressor(max_depth=6, random_state=42)
    }

    reg_benchmarks = []
    trained_reg = {}
    for name, model in reg_models.items():
        xtr = X_train_scaled if name == "Ridge Regression" else X_train
        xte = X_test_scaled if name == "Ridge Regression" else X_test
        model.fit(xtr, y_train_reg)
        preds = model.predict(xte)
        mse = mean_squared_error(y_test_reg, preds)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test_reg, preds)
        reg_benchmarks.append({"Model": name, "RMSE": round(rmse, 3), "R2-Score": round(r2, 4)})
        trained_reg[name] = model

    reg_df = pd.DataFrame(reg_benchmarks).sort_values(by="R2-Score", ascending=False)
    print(reg_df.to_string(index=False))

    # Save artifacts
    save_dir = os.path.join(base_dir, "models", "trained")
    os.makedirs(save_dir, exist_ok=True)
    bundle_path = os.path.join(save_dir, "evaluated_models_bundle.pkl")
    joblib.dump({
        "cls_models": trained_cls,
        "reg_models": trained_reg,
        "scaler": scaler,
        "feature_cols": feature_cols
    }, bundle_path)

    print(f"\n[SUCCESS] Saved all trained models and scalers into: {bundle_path}")

if __name__ == "__main__":
    main()
