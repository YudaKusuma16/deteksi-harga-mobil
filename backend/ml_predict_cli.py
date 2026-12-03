import sys
import os
import json
import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

def main():
    raw_in = sys.stdin.read()
    data = json.loads(raw_in) if raw_in else {}

    models = {
        "CatBoost": joblib.load(os.path.join(MODELS_DIR, "cat_tuned_pipeline.joblib")),
        "XGBoost": joblib.load(os.path.join(MODELS_DIR, "xgb_tuned_pipeline.joblib")),
        "Random Forest": joblib.load(os.path.join(MODELS_DIR, "rf_tuned_pipeline.joblib")),
        "Logistic Regression": joblib.load(os.path.join(MODELS_DIR, "lr_pipeline.joblib"))
    }
    scaler_cluster = joblib.load(os.path.join(MODELS_DIR, "scaler_cluster.joblib"))
    kmeans_model = joblib.load(os.path.join(MODELS_DIR, "kmeans_model.joblib"))
    persona_names = joblib.load(os.path.join(MODELS_DIR, "persona_names.joblib"))

    customer_age = int(data.get("customer_age", 34))
    annual_income_idr = float(data.get("annual_income_idr", 240_000_000))
    price_idr = float(data.get("price_idr", 350_000_000))
    pir = price_idr / (annual_income_idr + 1e-5)
    monthly_inc = max(annual_income_idr / 12.0, 3_500_000.0)
    std_dsr = ((price_idr * 0.70 * 1.18) / 36.0) / monthly_inc

    clust_vec = np.array([[
        customer_age,
        np.clip(annual_income_idr, 60_000_000, 3_500_000_000),
        price_idr,
        np.clip(pir, 0.01, 10.0)
    ]])
    cid = int(kmeans_model.predict(scaler_cluster.transform(clust_vec))[0])
    persona_name = persona_names.get(cid, "Established Family Value Buyers")

    input_df = pd.DataFrame([{
        "Customer_Age": customer_age,
        "Annual Income": annual_income_idr,
        "Price (IDR)": price_idr,
        "Price_to_Income_Ratio": pir,
        "Debt_Service_Ratio": std_dsr,
        "Gender": data.get("gender", "Male"),
        "Marital_Status": data.get("marital_status", "Married"),
        "Education_Level": data.get("education_level", "Bachelor"),
        "Occupation": data.get("occupation", "Engineer"),
        "Province": data.get("province", "DKI Jakarta"),
        "Company": data.get("company", "Toyota"),
        "Body Style": data.get("body_style", "SUV"),
        "Transmission": data.get("transmission", "Automatic"),
        "Engine": data.get("engine", "1.5L NAT"),
        "Trade_In": data.get("trade_in", "No"),
        "Brand_Market_Tier": data.get("brand_market_tier", "Mid")
    }])

    preds = {}
    for name, pipe in models.items():
        p_cred = float(pipe.predict_proba(input_df)[0, 1])
        preds[name] = {
            "credit_prob": round(p_cred * 100.0, 2),
            "cash_prob": round((1.0 - p_cred) * 100.0, 2),
            "decision": "Credit Financing" if p_cred >= 0.50 else "Direct Cash"
        }

    print(json.dumps({"persona_name": persona_name, "model_predictions": preds}))

if __name__ == "__main__":
    main()
