-- =============================================================================
-- Database Schema: db_deteksi_harga_mobil (PostgreSQL)
-- IS411-A Data Modelling Final Project (UAS) - Kelompok 6
-- =============================================================================

CREATE TABLE IF NOT EXISTS vehicle_catalog (
    id SERIAL PRIMARY KEY,
    model VARCHAR(80) NOT NULL UNIQUE,
    company VARCHAR(60) NOT NULL,
    brand_tier VARCHAR(40) NOT NULL,
    body_style VARCHAR(40) NOT NULL,
    engine VARCHAR(60) NOT NULL,
    powertrain_type VARCHAR(30) NOT NULL,
    transmission VARCHAR(30) NOT NULL,
    price_idr BIGINT NOT NULL,
    total_sales INT NOT NULL,
    credit_share DECIMAL(6,4) NOT NULL,
    avg_dp_credit BIGINT NOT NULL,
    avg_installment_credit BIGINT NOT NULL,
    avg_delivery_days DECIMAL(5,1) NOT NULL,
    avg_satisfaction DECIMAL(4,2) NOT NULL,
    top_color VARCHAR(30) NOT NULL
);

CREATE TABLE IF NOT EXISTS regional_market_stats (
    id SERIAL PRIMARY KEY,
    province VARCHAR(80) NOT NULL,
    city VARCHAR(80) NOT NULL UNIQUE,
    total_transactions INT NOT NULL,
    median_income_idr BIGINT NOT NULL,
    avg_vehicle_price_idr BIGINT NOT NULL,
    credit_share DECIMAL(6,4) NOT NULL,
    top_brand VARCHAR(60) NOT NULL,
    top_model VARCHAR(80) NOT NULL,
    top_body_style VARCHAR(40) NOT NULL,
    primary_dealer VARCHAR(100) NOT NULL,
    avg_delivery_days DECIMAL(5,1) NOT NULL
);

CREATE TABLE IF NOT EXISTS detection_logs (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    customer_name VARCHAR(120) NOT NULL,
    customer_age INT NOT NULL,
    gender VARCHAR(20) NOT NULL,
    marital_status VARCHAR(30) NOT NULL,
    education_level VARCHAR(40) NOT NULL,
    occupation VARCHAR(60) NOT NULL,
    annual_income_idr BIGINT NOT NULL,
    province VARCHAR(80) NOT NULL,
    city VARCHAR(80) NOT NULL,
    preferred_body_style VARCHAR(40) NOT NULL,
    preferred_transmission VARCHAR(30) NOT NULL,
    purchase_type VARCHAR(40) NOT NULL,
    trade_in VARCHAR(10) NOT NULL,
    dp_percent INT NOT NULL,
    tenor_months INT NOT NULL,
    detected_optimal_price_idr BIGINT NOT NULL,
    detected_min_price_idr BIGINT NOT NULL,
    detected_max_price_idr BIGINT NOT NULL,
    kmeans_persona VARCHAR(100) NOT NULL,
    recommended_model VARCHAR(80) NOT NULL,
    recommended_company VARCHAR(60) NOT NULL,
    recommended_tier VARCHAR(40) NOT NULL,
    catboost_credit_prob DECIMAL(6,4) NOT NULL,
    xgboost_credit_prob DECIMAL(6,4) NOT NULL,
    rf_credit_prob DECIMAL(6,4) NOT NULL,
    lr_credit_prob DECIMAL(6,4) NOT NULL,
    recommended_payment_method VARCHAR(30) NOT NULL,
    estimated_monthly_installment_idr BIGINT NOT NULL,
    dsr_percentage DECIMAL(6,2) NOT NULL
);
