import os
import json
import joblib
import psycopg2
from psycopg2.extras import RealDictCursor
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db():
    if DATABASE_URL:
        conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    else:
        conn = psycopg2.connect(
            host=os.environ.get("PGHOST", "127.0.0.1"),
            user=os.environ.get("PGUSER", "postgres"),
            password=os.environ.get("PGPASSWORD", ""),
            dbname=os.environ.get("PGDATABASE", "db_deteksi_harga_mobil"),
            port=int(os.environ.get("PGPORT", 5432)),
            cursor_factory=RealDictCursor,
        )
    conn.autocommit = True
    return conn

# Load ML Pipelines & Clustering Models once at startup
print("Loading ML Pipelines (CatBoost, XGBoost, Random Forest, Logistic Regression, K-Means)...")
rf_filename = "rf_pipeline.joblib" if os.environ.get("USE_LIGHTWEIGHT_RF", "").lower() in ("1", "true", "yes") else "rf_tuned_pipeline.joblib"
MODELS = {
    "CatBoost": joblib.load(os.path.join(MODELS_DIR, "cat_tuned_pipeline.joblib")),
    "XGBoost": joblib.load(os.path.join(MODELS_DIR, "xgb_tuned_pipeline.joblib")),
    "Random Forest": joblib.load(os.path.join(MODELS_DIR, rf_filename)),
    "Logistic Regression": joblib.load(os.path.join(MODELS_DIR, "lr_pipeline.joblib"))
}
SCALER_CLUSTER = joblib.load(os.path.join(MODELS_DIR, "scaler_cluster.joblib"))
KMEANS_MODEL = joblib.load(os.path.join(MODELS_DIR, "kmeans_model.joblib"))
PERSONA_NAMES = joblib.load(os.path.join(MODELS_DIR, "persona_names.joblib"))

with open(os.path.join(MODELS_DIR, "metrics_summary.json"), "r", encoding="utf-8") as f:
    METRICS_SUMMARY = json.load(f)

TIER_MAP_MODEL = {
    'Hyundai': 'Premium', 'BYD': 'Premium', 'Honda': 'Premium',
    'Mitsubishi': 'Mid', 'Toyota': 'Mid', 'Wuling': 'Mid',
    'Suzuki': 'Entry', 'Daihatsu': 'Entry'
}

PERSONA_DETAILS = {
    "Young Career & First-Car Seekers": {
        "code": "CLUSTER-2",
        "tagline": "Profesional Muda & Pembeli Mobil Pertama",
        "description": "Konsumen usia produktif awal (21–38 tahun) dengan kebutuhan mobilitas komuter perkotaan dan efisiensi bahan bakar/EV.",
        "recommended_scheme": "Kredit DP Ringan (20%–30%) dengan Tenor Menengah-Panjang (36–48 Bulan)",
        "target_dsr_corridor": "25% – 38% dari pendapatan bulanan"
    },
    "Established Family Value Buyers": {
        "code": "CLUSTER-0",
        "tagline": "Keluarga Mapan & Utilitas Multi-Penumpang",
        "description": "Konsumen keluarga matang (39–65 tahun) yang memprioritaskan kapasitas kabin 7-penumpang (MPV/SUV) dan nilai jual kembali (Trade-In).",
        "recommended_scheme": "Kredit Reguler + Program Trade-In Tukar Tambah (Tenor 36 Bulan)",
        "target_dsr_corridor": "22% – 35% dari pendapatan bulanan"
    },
    "High-Leverage Aspirational Upgrading": {
        "code": "CLUSTER-1",
        "tagline": "Upgrader Segmen Menengah-Atas & EV",
        "description": "Konsumen yang melakukan peningkatan kelas kendaraan ke SUV/EV Premium dengan pemanfaatan leverage pembiayaan multifinance.",
        "recommended_scheme": "Kredit Tenor Panjang (48–60 Bulan) dengan Subsidi Bunga APM",
        "target_dsr_corridor": "30% – 45% dari pendapatan bulanan"
    },
    "Affluent Executive Buyers": {
        "code": "CLUSTER-3",
        "tagline": "Eksekutif & Pemilik Bisnis Berlikuiditas Tinggi",
        "description": "Konsumen berpenghasilan tinggi (>Rp 450 Juta/tahun) yang membeli aset kendaraan untuk preservasi likuiditas modal kerja atau bayar tunai.",
        "recommended_scheme": "Paket Smart-Liquidity (Bunga Spesial 4.5% p.a., Tenor 12–24 Bulan) atau Cash Tunai",
        "target_dsr_corridor": "< 25% dari pendapatan bulanan"
    }
}

@app.route("/api/health", methods=["GET"])
def health():
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM vehicle_catalog;")
            cnt = cur.fetchone()["cnt"]
        conn.close()
        return jsonify({"status": "ok", "database": "PostgreSQL Connected", "catalog_models": cnt})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/metadata", methods=["GET"])
def get_metadata():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM regional_market_stats ORDER BY province, city;")
        regions = cur.fetchall()
        cur.execute("SELECT DISTINCT company, brand_tier FROM vehicle_catalog ORDER BY company;")
        brands = cur.fetchall()
    conn.close()

    for r in regions:
        r["credit_share"] = float(r["credit_share"])
        r["avg_delivery_days"] = float(r["avg_delivery_days"])

    provinces_map = {}
    for r in regions:
        p = r["province"]
        if p not in provinces_map:
            provinces_map[p] = []
        provinces_map[p].append(r)

    return jsonify({
        "provinces_map": provinces_map,
        "regions": regions,
        "brands": brands,
        "occupations": [
            "Accountant", "Architect", "Business Owner", "Civil Servant", "Doctor",
            "Driver", "Engineer", "Farmer", "Lecturer", "Manager",
            "Military Officer", "Police Officer", "Programmer", "Sales", "Teacher"
        ],
        "education_levels": ["High School", "Diploma", "Bachelor", "Master", "Doctorate"],
        "marital_statuses": ["Single", "Married", "Divorced"],
        "genders": ["Male", "Female"],
        "body_styles": ["SUV", "MPV", "Hatchback", "Sedan", "Pickup"],
        "transmissions": ["Automatic", "Manual"],
        "powertrain_types": ["All", "ICE Petrol", "ICE Diesel", "HEV (Hybrid)", "BEV (Full Electric)"],
        "purchase_types": ["Personal", "Family", "Business"],
        "insurance_types": ["All Risk", "TLO", "None"]
    })

@app.route("/api/catalog", methods=["GET"])
def get_catalog():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM vehicle_catalog ORDER BY price_idr ASC;")
        rows = cur.fetchall()
    conn.close()
    for r in rows:
        r["credit_share"] = float(r["credit_share"])
        r["avg_delivery_days"] = float(r["avg_delivery_days"])
        r["avg_satisfaction"] = float(r["avg_satisfaction"])
    return jsonify({"catalog": rows})

@app.route("/api/analytics", methods=["GET"])
def get_analytics():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM regional_market_stats ORDER BY total_transactions DESC;")
        regions = cur.fetchall()
        cur.execute("SELECT * FROM detection_logs ORDER BY id DESC LIMIT 15;")
        recent_logs = cur.fetchall()
        cur.execute("SELECT COUNT(*) AS total_logs, AVG(detected_optimal_price_idr) AS avg_det_price, AVG(dsr_percentage) AS avg_dsr FROM detection_logs;")
        agg_logs = cur.fetchone()
    conn.close()

    for r in regions:
        r["credit_share"] = float(r["credit_share"])
        r["avg_delivery_days"] = float(r["avg_delivery_days"])
    for l in recent_logs:
        l["catboost_credit_prob"] = float(l["catboost_credit_prob"])
        l["xgboost_credit_prob"] = float(l["xgboost_credit_prob"])
        l["rf_credit_prob"] = float(l["rf_credit_prob"])
        l["lr_credit_prob"] = float(l["lr_credit_prob"])
        l["dsr_percentage"] = float(l["dsr_percentage"])
        l["created_at"] = str(l["created_at"])

    return jsonify({
        "metrics_summary": METRICS_SUMMARY,
        "regional_stats": regions,
        "recent_logs": recent_logs,
        "log_summary": {
            "total_logs": int(agg_logs["total_logs"] or 0),
            "avg_detected_price": int(agg_logs["avg_det_price"] or 0),
            "avg_dsr": round(float(agg_logs["avg_dsr"] or 0), 2)
        }
    })

@app.route("/api/detect-and-recommend", methods=["POST"])
def detect_and_recommend():
    data = request.get_json(force=True)

    customer_name = (data.get("customer_name") or "Calon Konsumen Showroom").strip()
    customer_age = int(data.get("customer_age", 34))
    gender = data.get("gender", "Male")
    marital_status = data.get("marital_status", "Married")
    education_level = data.get("education_level", "Bachelor")
    occupation = data.get("occupation", "Engineer")
    annual_income_idr = int(float(data.get("annual_income_idr", 240_000_000)))
    province = data.get("province", "DKI Jakarta")
    city = data.get("city", "Jakarta")
    preferred_body_style = data.get("preferred_body_style", "SUV")
    preferred_transmission = data.get("preferred_transmission", "Automatic")
    preferred_powertrain = data.get("preferred_powertrain", "All")
    preferred_brand = data.get("preferred_brand", "All")
    purchase_type = data.get("purchase_type", "Family")
    insurance_type = data.get("insurance_type", "All Risk")
    trade_in = data.get("trade_in", "No")
    dp_percent = int(data.get("dp_percent", 30))
    tenor_months = int(data.get("tenor_months", 36))

    monthly_income_idr = max(annual_income_idr / 12.0, 3_500_000.0)

    # 1. Fetch Vehicle Catalog & Regional Market Benchmark from MySQL
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM vehicle_catalog ORDER BY price_idr ASC;")
        catalog = cur.fetchall()
        cur.execute("SELECT * FROM regional_market_stats WHERE province = %s AND city = %s LIMIT 1;", (province, city))
        region_stat = cur.fetchone()
        if not region_stat:
            cur.execute("SELECT * FROM regional_market_stats WHERE province = %s LIMIT 1;", (province,))
            region_stat = cur.fetchone()

    # 2. Detect Optimal Vehicle Price Band based on Income, DSR Safe Capacity, Age, Trade-In, DP%, and Tenor
    # Safe monthly installment capacity: 32% of monthly income (optimal), 20% (conservative min), 45% (stretch max)
    annual_interest_rate = 0.045 if annual_income_idr >= 450_000_000 else (0.055 if dp_percent >= 30 else 0.065)
    total_interest_factor = 1.0 + annual_interest_rate * (tenor_months / 12.0)
    loan_to_value = max(1.0 - (dp_percent / 100.0), 0.15)
    trade_in_bonus_factor = 1.12 if trade_in == "Yes" else 1.0

    # Max vehicle price formula derived from DSR equation:
    # Installment = (Price * LTV * InterestFactor) / Tenor  =>  Price = (Installment * Tenor) / (LTV * InterestFactor)
    def dsr_to_vehicle_price(target_dsr):
        target_inst = monthly_income_idr * target_dsr
        raw_p = (target_inst * tenor_months) / (loan_to_value * total_interest_factor)
        return raw_p * trade_in_bonus_factor

    detected_min_price = int(np.clip(dsr_to_vehicle_price(0.20), 170_000_000, 750_000_000))
    detected_optimal_price = int(np.clip(dsr_to_vehicle_price(0.32), 170_000_000, 970_000_000))
    detected_max_price = int(np.clip(dsr_to_vehicle_price(0.45), 190_000_000, 970_000_000))
    if detected_min_price > detected_optimal_price:
        detected_min_price = int(detected_optimal_price * 0.8)
    if detected_max_price < detected_optimal_price:
        detected_max_price = int(min(970_000_000, detected_optimal_price * 1.25))

    # 3. K-Means Customer Persona Classification
    pir_optimal = detected_optimal_price / (annual_income_idr + 1e-5)
    clust_vec = np.array([[
        customer_age,
        np.clip(annual_income_idr, 60_000_000, 3_500_000_000),
        detected_optimal_price,
        np.clip(pir_optimal, 0.01, 10.0)
    ]])
    cluster_id = int(KMEANS_MODEL.predict(SCALER_CLUSTER.transform(clust_vec))[0])
    persona_name = PERSONA_NAMES.get(cluster_id, "Established Family Value Buyers")
    persona_info = PERSONA_DETAILS.get(persona_name, PERSONA_DETAILS["Established Family Value Buyers"])

    # 4. Score All 46 Models in Catalog for Multi-Factor Personalized Match
    scored_models = []
    for item in catalog:
        m_price = int(item["price_idr"])
        dp_idr = int(m_price * (dp_percent / 100.0))
        loan_principal = m_price - dp_idr
        total_loan_pay = loan_principal * total_interest_factor
        monthly_inst_idr = int(total_loan_pay / tenor_months)
        model_dsr_pct = round((monthly_inst_idr / monthly_income_idr) * 100.0, 1)
        model_pir = round(m_price / (annual_income_idr + 1e-5), 2)

        # Calculate Multi-Criterion Match Score (0 - 99.5)
        # (a) Price proximity to detected optimal price band (up to 40 pts)
        rel_price_diff = abs(m_price - detected_optimal_price) / max(detected_optimal_price, 170_000_000)
        price_fit_score = max(0.0, 40.0 * (1.0 - rel_price_diff * 0.95))

        # (b) Body style preference match (up to 25 pts)
        if preferred_body_style == "All" or item["body_style"] == preferred_body_style:
            body_score = 25.0
        elif (preferred_body_style in ["SUV", "MPV"] and item["body_style"] in ["SUV", "MPV"]):
            body_score = 16.0
        else:
            body_score = 8.0

        # (c) Transmission match (up to 12 pts)
        trans_score = 12.0 if (preferred_transmission == "All" or item["transmission"] == preferred_transmission) else 5.0

        # (d) Powertrain & Brand preference match (up to 13 pts)
        pt_score = 7.0 if (preferred_powertrain == "All" or item["powertrain_type"] == preferred_powertrain) else 2.0
        br_score = 6.0 if (preferred_brand == "All" or item["company"] == preferred_brand) else 2.0

        # (e) DSR safety bonus & customer satisfaction (up to 10 pts)
        dsr_bonus = 7.0 if model_dsr_pct <= 35.0 else (4.0 if model_dsr_pct <= 48.0 else 0.5)
        sat_bonus = float(item["avg_satisfaction"]) * 0.6

        total_match_score = round(min(99.6, price_fit_score + body_score + trans_score + pt_score + br_score + dsr_bonus + sat_bonus), 1)

        if model_dsr_pct <= 32.0:
            affordability_badge = "Sangat Ideal (DSR Aman)"
            badge_type = "ideal"
        elif model_dsr_pct <= 45.0:
            affordability_badge = "Moderat (Sesuai Plafon)"
            badge_type = "moderate"
        else:
            affordability_badge = "Beban Tinggi (Perlu Tenor/DP+)"
            badge_type = "stretch"

        scored_models.append({
            "id": item["id"],
            "model": item["model"],
            "company": item["company"],
            "brand_tier": item["brand_tier"],
            "body_style": item["body_style"],
            "engine": item["engine"],
            "powertrain_type": item["powertrain_type"],
            "transmission": item["transmission"],
            "price_idr": m_price,
            "total_sales": item["total_sales"],
            "avg_satisfaction": float(item["avg_satisfaction"]),
            "top_color": item["top_color"],
            "dp_idr": dp_idr,
            "loan_principal_idr": loan_principal,
            "monthly_installment_idr": monthly_inst_idr,
            "dsr_percentage": model_dsr_pct,
            "price_to_income_ratio": model_pir,
            "match_score": total_match_score,
            "affordability_badge": affordability_badge,
            "badge_type": badge_type
        })

    scored_models.sort(key=lambda x: (x["match_score"], -abs(x["price_idr"] - detected_optimal_price), x["total_sales"]), reverse=True)
    top_recommendations = scored_models[:6]
    best_car = top_recommendations[0]

    # 5. Run 4 Trained ML Algorithms on the #1 Recommended Vehicle + Customer Profile
    std_est_loan = (best_car["price_idr"] * 0.70 * 1.18) / 36.0
    std_dsr = std_est_loan / monthly_income_idr

    ml_input_df = pd.DataFrame([{
        "Customer_Age": customer_age,
        "Annual Income": annual_income_idr,
        "Price (IDR)": float(best_car["price_idr"]),
        "Price_to_Income_Ratio": float(best_car["price_to_income_ratio"]),
        "Debt_Service_Ratio": float(std_dsr),
        "Gender": gender,
        "Marital_Status": marital_status,
        "Education_Level": education_level,
        "Occupation": occupation,
        "Province": province,
        "Company": best_car["company"],
        "Body Style": best_car["body_style"],
        "Transmission": best_car["transmission"],
        "Engine": best_car["engine"],
        "Trade_In": trade_in,
        "Brand_Market_Tier": TIER_MAP_MODEL.get(best_car["company"], "Mid")
    }])

    model_predictions = {}
    for m_name, pipe in MODELS.items():
        prob_cred = float(pipe.predict_proba(ml_input_df)[0, 1])
        model_predictions[m_name] = {
            "credit_prob": round(prob_cred * 100.0, 2),
            "cash_prob": round((1.0 - prob_cred) * 100.0, 2),
            "decision": "Credit Financing" if prob_cred >= 0.50 else "Direct Cash"
        }

    # Determine recommended financing scheme based on ensemble consensus & DSR/PIR profile
    avg_ensemble_credit = (
        model_predictions["CatBoost"]["credit_prob"] +
        model_predictions["XGBoost"]["credit_prob"] +
        model_predictions["Random Forest"]["credit_prob"]
    ) / 3.0

    if best_car["price_to_income_ratio"] < 0.75 and annual_income_idr >= 500_000_000:
        recommended_payment_method = "Smart-Liquidity / Cash"
    elif avg_ensemble_credit >= 50.0:
        recommended_payment_method = "Credit Financing"
    else:
        recommended_payment_method = "Cash"

    # 6. Multi-Tenor Financing Simulation Table for the #1 Recommended Car
    tenor_simulations = []
    for t_m in [12, 24, 36, 48, 60]:
        rate_t = 0.042 if t_m <= 24 else (0.055 if t_m == 36 else 0.064)
        tot_pay = best_car["loan_principal_idr"] * (1.0 + rate_t * (t_m / 12.0))
        m_inst = int(tot_pay / t_m)
        t_dsr = round((m_inst / monthly_income_idr) * 100.0, 1)
        tenor_simulations.append({
            "tenor_months": t_m,
            "interest_rate_pa": round(rate_t * 100.0, 2),
            "monthly_installment_idr": m_inst,
            "total_loan_payment_idr": int(tot_pay),
            "dsr_percentage": t_dsr,
            "status": "Direkomendasikan" if t_m == tenor_months else ("Aman (<35%)" if t_dsr <= 35.0 else ("Moderat" if t_dsr <= 48.0 else "Tinggi"))
        })

    # 7. Save detection log to PostgreSQL
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO detection_logs
            (customer_name, customer_age, gender, marital_status, education_level, occupation,
             annual_income_idr, province, city, preferred_body_style, preferred_transmission,
             purchase_type, trade_in, dp_percent, tenor_months, detected_optimal_price_idr,
             detected_min_price_idr, detected_max_price_idr, kmeans_persona, recommended_model,
             recommended_company, recommended_tier, catboost_credit_prob, xgboost_credit_prob,
             rf_credit_prob, lr_credit_prob, recommended_payment_method,
             estimated_monthly_installment_idr, dsr_percentage)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (
            customer_name, customer_age, gender, marital_status, education_level, occupation,
            annual_income_idr, province, city, preferred_body_style, preferred_transmission,
            purchase_type, trade_in, dp_percent, tenor_months, detected_optimal_price,
            detected_min_price, detected_max_price, persona_name, best_car["model"],
            best_car["company"], best_car["brand_tier"],
            model_predictions["CatBoost"]["credit_prob"] / 100.0,
            model_predictions["XGBoost"]["credit_prob"] / 100.0,
            model_predictions["Random Forest"]["credit_prob"] / 100.0,
            model_predictions["Logistic Regression"]["credit_prob"] / 100.0,
            recommended_payment_method,
            best_car["monthly_installment_idr"],
            best_car["dsr_percentage"]
        ))
        log_id = cur.fetchone()["id"]
    conn.close()

    if region_stat:
        region_stat["credit_share"] = float(region_stat["credit_share"])
        region_stat["avg_delivery_days"] = float(region_stat["avg_delivery_days"])

    # 8. Feature Contribution Breakdown (Explainable AI Decision Factors)
    decision_factors = [
        {
            "feature": "Perbandingan Harga & Gaji Setahun",
            "value": f"{best_car['price_to_income_ratio']}x Gaji Tahunan",
            "impact": "Pengaruh Paling Besar (#1)",
            "direction": "Credit" if best_car["price_to_income_ratio"] >= 1.5 else "Smart-Liquidity",
            "explanation": "Mengukur apakah harga mobil masih sebanding dengan total penghasilan Anda dalam setahun."
        },
        {
            "feature": "Beban Cicilan per Bulan",
            "value": f"{best_car['dsr_percentage']}% dari Gaji Bulanan",
            "impact": "Pengaruh Terbesar (#2)",
            "direction": "Safe Corridor (<35%)" if best_car["dsr_percentage"] <= 35 else "Moderate Leverage",
            "explanation": "Memastikan cicilan bulanan tetap ringan dan tidak mengganggu kebutuhan sehari-hari (batas aman di bawah 35%)."
        },
        {
            "feature": f"Kelas & Harga Merek ({best_car['company']} — {best_car['brand_tier']})",
            "value": f"Harga Rp {best_car['price_idr']:,.0f}",
            "impact": "Pengaruh Sedang (Kelas Harga)",
            "direction": best_car["brand_tier"],
            "explanation": "Menyesuaikan pilihan merek dan segmen harga mobil agar pas dengan anggaran yang Anda miliki."
        },
        {
            "feature": f"Usia & Pekerjaan ({customer_age} Th • {occupation})",
            "value": persona_info["tagline"],
            "impact": "Pengaruh Cukup Besar (Profil Pembeli)",
            "direction": persona_info["code"],
            "explanation": persona_info["description"]
        }
    ]

    return jsonify({
        "log_id": log_id,
        "customer_summary": {
            "customer_name": customer_name,
            "customer_age": customer_age,
            "occupation": occupation,
            "annual_income_idr": annual_income_idr,
            "monthly_income_idr": int(monthly_income_idr),
            "province": province,
            "city": city,
            "purchase_type": purchase_type,
            "trade_in": trade_in,
            "insurance_type": insurance_type
        },
        "price_detection": {
            "detected_min_price_idr": detected_min_price,
            "detected_optimal_price_idr": detected_optimal_price,
            "detected_max_price_idr": detected_max_price,
            "annual_interest_rate_pct": round(annual_interest_rate * 100.0, 2),
            "dp_percent": dp_percent,
            "tenor_months": tenor_months
        },
        "persona": {
            "name": persona_name,
            **persona_info
        },
        "regional_context": region_stat,
        "best_recommendation": best_car,
        "top_recommendations": top_recommendations,
        "model_predictions": model_predictions,
        "recommended_payment_method": recommended_payment_method,
        "tenor_simulations": tenor_simulations,
        "decision_factors": decision_factors
    })

@app.route("/api/logs", methods=["GET"])
def get_logs():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM detection_logs ORDER BY id DESC LIMIT 30;")
        rows = cur.fetchall()
    conn.close()
    for r in rows:
        r["catboost_credit_prob"] = float(r["catboost_credit_prob"])
        r["xgboost_credit_prob"] = float(r["xgboost_credit_prob"])
        r["rf_credit_prob"] = float(r["rf_credit_prob"])
        r["lr_credit_prob"] = float(r["lr_credit_prob"])
        r["dsr_percentage"] = float(r["dsr_percentage"])
        r["created_at"] = str(r["created_at"])
    return jsonify({"logs": rows})

@app.route("/api/logs/<int:log_id>", methods=["DELETE"])
def delete_log(log_id):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM detection_logs WHERE id = %s;", (log_id,))
    conn.close()
    return jsonify({"status": "deleted", "id": log_id})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
