from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets"
MODEL_DIR = ROOT / "models"

REQUIRED_FILES = {
    "datasets/crop_yield_clean.csv": DATA_DIR / "crop_yield_clean.csv",
    "models/best_model.joblib": MODEL_DIR / "best_model.joblib",
    "models/model_info.joblib": MODEL_DIR / "model_info.joblib",
    "models/model_scores.joblib": MODEL_DIR / "model_scores.joblib",
    "models/feature_importance.joblib": MODEL_DIR / "feature_importance.joblib",
    "models/shrink_weight.joblib": MODEL_DIR / "shrink_weight.joblib",
    "models/feature_columns.joblib": MODEL_DIR / "feature_columns.joblib",
    "models/feature_artifacts.joblib": MODEL_DIR / "feature_artifacts.joblib",
    "models/interval_calibration.joblib": MODEL_DIR / "interval_calibration.joblib",
    "models/calibration_errors.joblib": MODEL_DIR / "calibration_errors.joblib",
    "models/risk_settings.joblib": MODEL_DIR / "risk_settings.joblib",
}

KEYS = ["Crop", "State", "Season"]
HIST_COLS = ["Prev_Yield", "Prev2_Yield", "Hist_Mean_Yield", "Roll3_Mean_Yield",
             "Trend", "Years_Since_Prev", "Prev_Area_Ratio"]


def environment_problem():
    path = MODEL_DIR / "environment.json"
    if not path.exists():
        return None
    import json
    import sklearn
    saved = json.loads(path.read_text()).get("scikit-learn")
    if saved and saved != sklearn.__version__:
        return (f"The models were saved with scikit-learn {saved}, but the dashboard is running with "
                f"scikit-learn {sklearn.__version__}.")
    return None


def missing_files():
    return [name for name, path in REQUIRED_FILES.items() if not path.exists()]

# Feature building
def make_features(df, art, feature_cols):
    work = df[KEYS + ["Crop_Year", "Area", "Annual_Rainfall", "Fertilizer", "Pesticide", "Yield"]].copy()
    work["_i"] = df.index
    work = work.sort_values(KEYS + ["Crop_Year"]).reset_index(drop=True)

    work["Fertilizer_per_Area"] = work["Fertilizer"] / work["Area"]
    work["Pesticide_per_Area"] = work["Pesticide"] / work["Area"]
    work["Log_Area"] = np.log1p(work["Area"])

    group = work.groupby(KEYS)
    work["Prev_Yield"] = group["Yield"].shift(1)
    work["Prev2_Yield"] = group["Yield"].shift(2)
    work["Hist_Mean_Yield"] = group["Yield"].transform(lambda s: s.shift(1).expanding().mean())
    work["Roll3_Mean_Yield"] = group["Yield"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    work["Trend"] = work["Prev_Yield"] - work["Prev2_Yield"]
    work["Years_Since_Prev"] = work["Crop_Year"] - group["Crop_Year"].shift(1)
    work["Prev_Area_Ratio"] = (work["Area"] / group["Area"].shift(1)).replace([np.inf, -np.inf], np.nan)
    work["Prev_Area_Ratio"] = work["Prev_Area_Ratio"].clip(lower=0.1, upper=10)    # same limit as notebook 4
    work["N_History"] = group.cumcount()
    work["Rain_Anomaly"] = work["Annual_Rainfall"] - work["State"].map(art["state_rain_mean"])
    work["Rain_Anomaly"] = work["Rain_Anomaly"].fillna(0.0)

    anchor = (work["Prev_Yield"]
              .fillna(work["Hist_Mean_Yield"])
              .fillna(work["Crop"].map(art["crop_median"]))
              .fillna(art["global_median"]))

    work[HIST_COLS] = work[HIST_COLS].fillna(art["hist_fill"])

    dummies = pd.get_dummies(work[["Crop", "Season", "State"]], dtype=int)
    X = pd.concat([work.drop(columns=KEYS + ["Yield", "_i"]), dummies], axis=1)
    X = X.reindex(columns=feature_cols, fill_value=0)

    X.index = work["_i"].values
    anchor.index = work["_i"].values
    return X.loc[df.index], anchor.loc[df.index]


def predict_yield(model, weight, X, anchor):
    log_pred = weight * model.predict(X) + np.log1p(np.asarray(anchor, dtype=float))
    return np.expm1(log_pred)

# Ranges and risk
def prediction_range(pred, calibration, level=80):
    q_lo, q_hi = calibration["global"][level]
    pred = np.asarray(pred, dtype=float)
    lower = np.clip(np.expm1(np.log1p(pred) + q_lo), 0, None)
    upper = np.expm1(np.log1p(pred) + q_hi)
    return lower, upper


def risk_score(pred, threshold, sorted_errors):
    gap = np.log1p(np.asarray(threshold, dtype=float)) - np.log1p(np.asarray(pred, dtype=float))
    return np.searchsorted(sorted_errors, gap, side="right") / len(sorted_errors)


def risk_level(score, levels):
    score = np.asarray(score, dtype=float)
    out = np.full(score.shape, "Unknown", dtype=object)
    for name, (lo, hi) in levels.items():
        top = hi + 1e-9 if name == "High" else hi
        out[(score >= lo) & (score < top)] = name
    out[np.isnan(score)] = "Unknown"
    return out

# Metrics
def evaluate(actual, pred):
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    positive = actual > 0
    ss_res = ((actual - pred) ** 2).sum()
    ss_tot = ((actual - actual.mean()) ** 2).sum()
    return {
        "R2": 1 - ss_res / ss_tot,
        "RMSE": float(np.sqrt(((actual - pred) ** 2).mean())),
        "MAE": float(np.abs(actual - pred).mean()),
        "WAPE %": float(np.abs(actual - pred).sum() / actual.sum() * 100),
        "Median % error": float(np.median(np.abs(actual[positive] - pred[positive]) / actual[positive] * 100)),
    }


# Everything the app needs, built once
def build_bundle():
    missing = missing_files()
    if missing:
        raise FileNotFoundError("Missing files: " + ", ".join(missing))

    model = joblib.load(REQUIRED_FILES["models/best_model.joblib"])           # the best of the four models
    model_info = joblib.load(REQUIRED_FILES["models/model_info.joblib"])      # saved by notebook 5
    model_scores = joblib.load(REQUIRED_FILES["models/model_scores.joblib"])  # saved by notebook 6
    importance = joblib.load(REQUIRED_FILES["models/feature_importance.joblib"]).sort_values(ascending=False)
    weight = float(joblib.load(REQUIRED_FILES["models/shrink_weight.joblib"]))
    feature_cols = joblib.load(REQUIRED_FILES["models/feature_columns.joblib"])
    art = joblib.load(REQUIRED_FILES["models/feature_artifacts.joblib"])
    calibration = joblib.load(REQUIRED_FILES["models/interval_calibration.joblib"])
    errors = np.sort(joblib.load(REQUIRED_FILES["models/calibration_errors.joblib"]))
    risk_settings = joblib.load(REQUIRED_FILES["models/risk_settings.joblib"])

    df = pd.read_csv(REQUIRED_FILES["datasets/crop_yield_clean.csv"])
    for col in KEYS:
        df[col] = df[col].str.strip()
    df = df[df["Crop"] != "Coconut"].reset_index(drop=True)

    X, anchor = make_features(df, art, feature_cols)
    pred_final = predict_yield(model, weight, X, anchor)
    pred_full = predict_yield(model, 1.0, X, anchor)

    df = df.assign(Anchor=anchor.values, Predicted=pred_final, Predicted_unshrunk=pred_full)
    is_test = (df["Crop_Year"] > art["train_end"]).values

    # Risk table for the out-of-sample years
    normals = risk_settings["normals"]
    test_df = df[is_test].merge(normals, on=KEYS, how="inner")
    test_df["Threshold"] = risk_settings["low_fraction"] * test_df["Normal"]
    test_df["Risk"] = risk_score(test_df["Predicted"].values, test_df["Threshold"].values, errors)
    test_df["Risk level"] = risk_level(test_df["Risk"].values, risk_settings["levels"])
    test_df["Low"] = (test_df["Yield"] < test_df["Threshold"]).astype(int)

    bundle = {
        "df": df, "is_test": is_test, "test_df": test_df,
        "model": model, "model_name": model_info["best_name"], "model_scores": model_scores,
        "weight": weight, "feature_cols": feature_cols,
        "art": art, "calibration": calibration, "errors": errors,
        "risk_settings": risk_settings, "importance": importance,
    }
    bundle["perf"], bundle["coverage"] = performance_tables(bundle)
    bundle["reliability"] = reliability_table(bundle)
    return bundle


def performance_tables(bundle):
    df = bundle["df"][bundle["is_test"]]
    actual = df["Yield"].values
    name = bundle["model_name"]

    rows = [{"Model": "Naive (same as last year)", **evaluate(actual, df["Anchor"].values)}]
    # The four trained models, scored on the test years in notebook 6 (each model on its own)
    scores = bundle["model_scores"]
    for _, r in scores[~scores["Model"].str.startswith("Naive")].iterrows():
        rows.append({"Model": r["Model"], **{c: r[c] for c in ["R2", "RMSE", "MAE", "WAPE %", "Median % error"]}})
    rows.append({"Model": f"Final model ({name})", **evaluate(actual, df["Predicted"].values)})
    if bundle["weight"] < 0.995:      # only shown when shrinkage really changes the predictions
        rows.append({"Model": f"{name} alone (no shrinkage)", **evaluate(actual, df["Predicted_unshrunk"].values)})
    table = pd.DataFrame(rows)

    coverage = {}
    for level in (80, 90):
        lower, upper = prediction_range(df["Predicted"].values, bundle["calibration"], level)
        coverage[level] = float(((actual >= lower) & (actual <= upper)).mean() * 100)
    return table, coverage


def reliability_table(bundle):
    t = bundle["test_df"]
    out = (t.groupby("Risk level")
           .agg(Rows=("Low", "size"), Average_score=("Risk", "mean"), Real_low_yield_rate=("Low", "mean")))
    out[["Average_score", "Real_low_yield_rate"]] *= 100
    return out.reindex([lvl for lvl in ("Low", "Medium", "High") if lvl in out.index]).round(1)


# Single prediction for the Predict page
def series_options(df):
    return df.groupby(KEYS)["Crop_Year"].agg(First="min", Last="max", Years="count").reset_index()


def predict_one(bundle, crop, state, season, year, area, rainfall, fertilizer, pesticide):
    df = bundle["df"]
    art = bundle["art"]
    series = df[(df["Crop"] == crop) & (df["State"] == state) & (df["Season"] == season)]
    history = series[series["Crop_Year"] < year].sort_values("Crop_Year")

    new_row = pd.DataFrame([{
        "Crop": crop, "State": state, "Season": season, "Crop_Year": int(year),
        "Area": float(area), "Annual_Rainfall": float(rainfall),
        "Fertilizer": float(fertilizer), "Pesticide": float(pesticide), "Yield": np.nan,
    }])
    base = history[new_row.columns]
    work = pd.concat([base, new_row], ignore_index=True)

    X, anchor = make_features(work, art, bundle["feature_cols"])
    pred = float(predict_yield(bundle["model"], bundle["weight"], X.iloc[[-1]], anchor.iloc[[-1]])[0])
    last_year_value = float(anchor.iloc[-1])

    result = {
        "prediction": pred,
        "last_year": last_year_value,
        "history": history[["Crop_Year", "Yield"]].rename(columns={"Crop_Year": "Year"}),
        "n_history": len(history),
        "range": {},
    }
    for lvl in (80, 90):
        lower, upper = prediction_range([pred], bundle["calibration"], lvl)
        result["range"][lvl] = (float(lower[0]), float(upper[0]))

    # Risk
    normals = bundle["risk_settings"]["normals"]
    row = normals[(normals["Crop"] == crop) & (normals["State"] == state) & (normals["Season"] == season)]
    if len(row):
        normal = float(row["Normal"].iloc[0])
        threshold = bundle["risk_settings"]["low_fraction"] * normal
        score = float(risk_score([pred], [threshold], bundle["errors"])[0])
        result.update({
            "normal": normal, "threshold": threshold, "risk": score,
            "risk_level": str(risk_level([score], bundle["risk_settings"]["levels"])[0]),
        })
    else:
        result.update({"normal": None, "threshold": None, "risk": None, "risk_level": "Unknown"})

    actual_row = series[series["Crop_Year"] == year]
    result["actual"] = float(actual_row["Yield"].iloc[0]) if len(actual_row) else None
    return result
