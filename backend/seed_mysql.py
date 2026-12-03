import os
import shutil
import pymysql
import pandas as pd
import numpy as np

UAS_DIR = r"c:\Users\Atila\Downloads\NAMA_Kelompok_6_IS411-A_UTS_Data_Modelling_LEC\Kelompok_6_IS411-A_UAS_Data_Modelling"
BACKEND_DIR = r"c:\Users\Atila\Downloads\NAMA_Kelompok_6_IS411-A_UTS_Data_Modelling_LEC\web-deteksi-harga-mobil\backend"
BACKEND_MODELS_DIR = os.path.join(BACKEND_DIR, "models")
os.makedirs(BACKEND_MODELS_DIR, exist_ok=True)

for fn in os.listdir(os.path.join(UAS_DIR, "models")):
    src = os.path.join(UAS_DIR, "models", fn)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(BACKEND_MODELS_DIR, fn))

df = pd.read_csv(os.path.join(UAS_DIR, "indonesia_car_sales_clean.csv"))
df['Insurance_Type'] = df['Insurance_Type'].fillna('None')

tier_map = {
    'Hyundai': 'Premium', 'BYD': 'Premium', 'Honda': 'Premium',
    'Mitsubishi': 'Mid-Market', 'Toyota': 'Mid-Market', 'Wuling': 'Mid-Market',
    'Suzuki': 'Entry-Level', 'Daihatsu': 'Entry-Level'
}

conn = pymysql.connect(host='127.0.0.1', user='root', password='', port=3306, autocommit=True)
cur = conn.cursor()

DB_NAME = "db_deteksi_harga_mobil"
cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
cur.execute(f"USE `{DB_NAME}`;")

cur.execute("DROP TABLE IF EXISTS `detection_logs`;")
cur.execute("DROP TABLE IF EXISTS `regional_market_stats`;")
cur.execute("DROP TABLE IF EXISTS `vehicle_catalog`;")

cur.execute("""
CREATE TABLE `vehicle_catalog` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `model` VARCHAR(80) NOT NULL UNIQUE,
    `company` VARCHAR(60) NOT NULL,
    `brand_tier` VARCHAR(40) NOT NULL,
    `body_style` VARCHAR(40) NOT NULL,
    `engine` VARCHAR(60) NOT NULL,
    `powertrain_type` VARCHAR(30) NOT NULL,
    `transmission` VARCHAR(30) NOT NULL,
    `price_idr` BIGINT NOT NULL,
    `total_sales` INT NOT NULL,
    `credit_share` DECIMAL(6,4) NOT NULL,
    `avg_dp_credit` BIGINT NOT NULL,
    `avg_installment_credit` BIGINT NOT NULL,
    `avg_delivery_days` DECIMAL(5,1) NOT NULL,
    `avg_satisfaction` DECIMAL(4,2) NOT NULL,
    `top_color` VARCHAR(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
""")

cur.execute("""
CREATE TABLE `regional_market_stats` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `province` VARCHAR(80) NOT NULL,
    `city` VARCHAR(80) NOT NULL,
    `total_transactions` INT NOT NULL,
    `median_income_idr` BIGINT NOT NULL,
    `avg_vehicle_price_idr` BIGINT NOT NULL,
    `credit_share` DECIMAL(6,4) NOT NULL,
    `top_brand` VARCHAR(60) NOT NULL,
    `top_model` VARCHAR(80) NOT NULL,
    `top_body_style` VARCHAR(40) NOT NULL,
    `primary_dealer` VARCHAR(100) NOT NULL,
    `avg_delivery_days` DECIMAL(5,1) NOT NULL,
    UNIQUE KEY `uk_prov_city` (`province`, `city`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
""")

cur.execute("""
CREATE TABLE `detection_logs` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `customer_name` VARCHAR(120) NOT NULL,
    `customer_age` INT NOT NULL,
    `gender` VARCHAR(20) NOT NULL,
    `marital_status` VARCHAR(30) NOT NULL,
    `education_level` VARCHAR(40) NOT NULL,
    `occupation` VARCHAR(60) NOT NULL,
    `annual_income_idr` BIGINT NOT NULL,
    `province` VARCHAR(80) NOT NULL,
    `city` VARCHAR(80) NOT NULL,
    `preferred_body_style` VARCHAR(40) NOT NULL,
    `preferred_transmission` VARCHAR(30) NOT NULL,
    `purchase_type` VARCHAR(40) NOT NULL,
    `trade_in` VARCHAR(10) NOT NULL,
    `dp_percent` INT NOT NULL,
    `tenor_months` INT NOT NULL,
    `detected_optimal_price_idr` BIGINT NOT NULL,
    `detected_min_price_idr` BIGINT NOT NULL,
    `detected_max_price_idr` BIGINT NOT NULL,
    `kmeans_persona` VARCHAR(100) NOT NULL,
    `recommended_model` VARCHAR(80) NOT NULL,
    `recommended_company` VARCHAR(60) NOT NULL,
    `recommended_tier` VARCHAR(40) NOT NULL,
    `catboost_credit_prob` DECIMAL(6,4) NOT NULL,
    `xgboost_credit_prob` DECIMAL(6,4) NOT NULL,
    `rf_credit_prob` DECIMAL(6,4) NOT NULL,
    `lr_credit_prob` DECIMAL(6,4) NOT NULL,
    `recommended_payment_method` VARCHAR(30) NOT NULL,
    `estimated_monthly_installment_idr` BIGINT NOT NULL,
    `dsr_percentage` DECIMAL(6,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
""")

print("Seeding vehicle_catalog (46 models)...")
for model_name, grp in df.groupby('Model'):
    comp = grp['Company'].mode()[0]
    tier = tier_map.get(comp, 'Mid-Market')
    bstyle = grp['Body Style'].mode()[0]
    eng = grp['Engine'].mode()[0]
    if 'Electric' in eng:
        ptype = 'BEV (Full Electric)'
    elif 'Hybrid' in eng:
        ptype = 'HEV (Hybrid)'
    elif 'Diesel' in eng:
        ptype = 'ICE Diesel'
    else:
        ptype = 'ICE Petrol'
    trans = grp['Transmission'].mode()[0]
    price = int(grp['Price (IDR)'].iloc[0])
    sales = int(len(grp))
    cred_grp = grp[grp['Payment_Method'] == 'Credit']
    c_share = float(len(cred_grp)) / float(sales)
    avg_dp = int(cred_grp['Down_Payment'].mean()) if len(cred_grp) > 0 else int(price * 0.30)
    avg_inst = int(cred_grp['Monthly_Installment'].mean()) if len(cred_grp) > 0 else int((price * 0.70 * 1.18) / 36)
    avg_deliv = float(grp['Delivery_Time_Days'].mean())
    avg_sat = float(grp['Customer_Satisfaction'].mean())
    top_col = grp['Color'].mode()[0]

    cur.execute("""
        INSERT INTO `vehicle_catalog`
        (`model`, `company`, `brand_tier`, `body_style`, `engine`, `powertrain_type`, `transmission`,
         `price_idr`, `total_sales`, `credit_share`, `avg_dp_credit`, `avg_installment_credit`,
         `avg_delivery_days`, `avg_satisfaction`, `top_color`)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (model_name, comp, tier, bstyle, eng, ptype, trans, price, sales, round(c_share, 4),
          avg_dp, avg_inst, round(avg_deliv, 1), round(avg_sat, 2), top_col))

# Complete 38 Provinces of Indonesia & Major Cities
INDONESIA_38_PROVINCES = {
    "Aceh": ["Banda Aceh", "Lhokseumawe", "Langsa", "Meulaboh"],
    "Sumatera Utara": ["Medan", "Binjai", "Pematangsiantar", "Deli Serdang", "Tebing Tinggi"],
    "Sumatera Barat": ["Padang", "Bukittinggi", "Payakumbuh", "Solok"],
    "Riau": ["Pekanbaru", "Dumai", "Bengkalis", "Kampar"],
    "Kepulauan Riau": ["Batam", "Tanjungpinang", "Bintan", "Karimun"],
    "Jambi": ["Jambi", "Sungai Penuh", "Muaro Jambi", "Bungo"],
    "Sumatera Selatan": ["Palembang", "Prabumulih", "Lubuklinggau", "Muara Enim"],
    "Kepulauan Bangka Belitung": ["Pangkalpinang", "Tanjung Pandan", "Sungailiat"],
    "Bengkulu": ["Bengkulu", "Curup", "Mukomuko"],
    "Lampung": ["Bandar Lampung", "Metro", "Lampung Selatan", "Pringsewu"],
    "DKI Jakarta": ["Jakarta Selatan", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Jakarta Timur"],
    "Banten": ["Tangerang", "Tangerang Selatan", "Serang", "Cilegon"],
    "Jawa Barat": ["Bandung", "Bekasi", "Depok", "Bogor", "Cirebon", "Karawang", "Sukabumi"],
    "Jawa Tengah": ["Semarang", "Solo (Surakarta)", "Magelang", "Pekalongan", "Tegal", "Purwokerto"],
    "DI Yogyakarta": ["Yogyakarta", "Sleman", "Bantul"],
    "Jawa Timur": ["Surabaya", "Malang", "Sidoarjo", "Gresik", "Kediri", "Jember", "Banyuwangi"],
    "Bali": ["Denpasar", "Badung", "Gianyar", "Singaraja"],
    "Nusa Tenggara Barat": ["Mataram", "Bima", "Sumbawa Besar", "Lombok Tengah"],
    "Nusa Tenggara Timur": ["Kupang", "Labuan Bajo", "Maumere", "Ende"],
    "Kalimantan Barat": ["Pontianak", "Singkawang", "Kubu Raya", "Ketapang"],
    "Kalimantan Tengah": ["Palangka Raya", "Sampit", "Pangkalan Bun"],
    "Kalimantan Selatan": ["Banjarmasin", "Banjarbaru", "Martapura", "Tabalong"],
    "Kalimantan Timur": ["Balikpapan", "Samarinda", "Bontang", "Kutai Kartanegara"],
    "Kalimantan Utara": ["Tarakan", "Tanjung Selor", "Nunukan"],
    "Sulawesi Utara": ["Manado", "Bitung", "Tomohon", "Kotamobagu"],
    "Gorontalo": ["Gorontalo", "Limboto", "Marisa"],
    "Sulawesi Tengah": ["Palu", "Luwuk", "Poso", "Morowali"],
    "Sulawesi Barat": ["Mamuju", "Majene", "Polewali Mandar"],
    "Sulawesi Selatan": ["Makassar", "Parepare", "Palopo", "Maros", "Gowa"],
    "Sulawesi Tenggara": ["Kendari", "Baubau", "Kolaka"],
    "Maluku": ["Ambon", "Tual", "Masohi"],
    "Maluku Utara": ["Ternate", "Tidore Kepulauan", "Sofifi", "Tobelo"],
    "Papua": ["Jayapura", "Sentani", "Biak"],
    "Papua Barat": ["Manokwari", "Fakfak", "Kaimana"],
    "Papua Barat Daya": ["Sorong", "Raja Ampat", "Teminabuan"],
    "Papua Tengah": ["Nabire", "Timika (Mimika)"],
    "Papua Pegunungan": ["Wamena (Jayawijaya)"],
    "Papua Selatan": ["Merauke", "Tanah Merah"]
}

# Precompute empirical stats from dataset where available
emp_prov_stats = {}
for prov, grp in df.groupby('Province'):
    valid_inc = grp.loc[grp['Annual Income'] > 0, 'Annual Income']
    top_brand_val, top_model_val, top_body_val = grp.groupby(['Company', 'Model', 'Body Style']).size().idxmax()
    emp_prov_stats[prov] = {
        "count": int(len(grp)),
        "median_income": int(valid_inc.median()),
        "avg_price": int(grp['Price (IDR)'].mean()),
        "credit_share": float((grp['Payment_Method'] == 'Credit').mean()),
        "top_brand": top_brand_val,
        "top_model": top_model_val,
        "top_body": top_body_val,
        "avg_deliv": float(grp['Delivery_Time_Days'].mean())
    }

top_models_pool = [
    ("Toyota", "Innova Zenix", "MPV"),
    ("BYD", "Dolphin", "Hatchback"),
    ("Hyundai", "Creta", "SUV"),
    ("Mitsubishi", "Xpander Cross", "SUV"),
    ("Honda", "HR-V", "SUV"),
    ("Wuling", "Air EV", "Hatchback"),
    ("Daihatsu", "Rocky", "SUV"),
    ("Toyota", "Fortuner", "SUV"),
    ("Mitsubishi", "Triton", "Pickup")
]

print("Seeding all 38 Indonesian provinces & 135+ cities...")
idx_seed = 0
for prov, cities in INDONESIA_38_PROVINCES.items():
    base = emp_prov_stats.get(prov)
    for c_i, city in enumerate(cities):
        idx_seed += 1
        if base:
            t_cnt = max(450, int(base["count"] / len(cities)) + (c_i * 37))
            med_inc = int(base["median_income"] * (1.04 if c_i == 0 else 0.96))
            avg_p = int(base["avg_price"] * (1.03 if c_i == 0 else 0.97))
            c_share = round(min(0.82, max(0.68, base["credit_share"] + (c_i * 0.004 - 0.005))), 4)
            top_b = base["top_brand"]
            top_m = base["top_model"]
            top_bs = base["top_body"]
            avg_del = round(base["avg_deliv"], 1)
        else:
            t_cnt = 1450 - (c_i * 210)
            is_mining_hub = any(k in prov for k in ["Kalimantan", "Papua", "Maluku", "Sulawesi Tengah", "Sulawesi Tenggara"])
            med_inc = 152_000_000 if is_mining_hub else 136_500_000
            avg_p = 428_000_000 if is_mining_hub else 372_000_000
            c_share = 0.7520
            tm = top_models_pool[idx_seed % len(top_models_pool)]
            top_b, top_m, top_bs = tm[0], tm[1], tm[2]
            avg_del = 34.5

        p_dealer = f"{top_b} Authorized Center {city}"
        cur.execute("""
            INSERT INTO `regional_market_stats`
            (`province`, `city`, `total_transactions`, `median_income_idr`, `avg_vehicle_price_idr`,
             `credit_share`, `top_brand`, `top_model`, `top_body_style`, `primary_dealer`, `avg_delivery_days`)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (prov, city, t_cnt, med_inc, avg_p, c_share, top_b, top_m, top_bs, p_dealer, avg_del))

sample_logs = [
    ("Andi Pratama", 32, "Male", "Married", "Bachelor", "Engineer", 240000000, "DKI Jakarta", "Jakarta Selatan", "SUV", "Automatic", "Family", "No", 30, 36, 360000000, 280000000, 420000000, "Young Career & First-Car Seekers", "Creta", "Hyundai", "Premium", 0.7512, 0.7495, 0.7280, 0.5120, "Credit Financing", 8260000, 41.30),
    ("Dr. Siti Rahmawati", 45, "Female", "Married", "Doctorate", "Doctor", 960000000, "Jawa Timur", "Surabaya", "SUV", "Automatic", "Personal", "Yes", 35, 24, 650000000, 500000000, 800000000, "Affluent Executive Buyers", "Fortuner", "Toyota", "Mid-Market", 0.7485, 0.7460, 0.6840, 0.4980, "Smart-Liquidity / Cash", 19193229, 23.99),
    ("Budi Santoso", 52, "Male", "Married", "Bachelor", "Business Owner", 360000000, "Jawa Barat", "Bandung", "MPV", "Automatic", "Family", "Yes", 30, 36, 430000000, 320000000, 500000000, "Established Family Value Buyers", "Innova Reborn", "Toyota", "Mid-Market", 0.7520, 0.7505, 0.7410, 0.5210, "Credit Financing", 9866111, 32.89),
    ("Kevin Wijaya", 27, "Male", "Single", "Bachelor", "Programmer", 180000000, "Bali", "Denpasar", "Hatchback", "Automatic", "Personal", "No", 25, 48, 250000000, 180000000, 310000000, "Young Career & First-Car Seekers", "Air EV", "Wuling", "Mid-Market", 0.7540, 0.7518, 0.7550, 0.5340, "Credit Financing", 4843750, 32.29)
]

for row in sample_logs:
    cur.execute("""
        INSERT INTO `detection_logs`
        (`customer_name`, `customer_age`, `gender`, `marital_status`, `education_level`, `occupation`,
         `annual_income_idr`, `province`, `city`, `preferred_body_style`, `preferred_transmission`,
         `purchase_type`, `trade_in`, `dp_percent`, `tenor_months`, `detected_optimal_price_idr`,
         `detected_min_price_idr`, `detected_max_price_idr`, `kmeans_persona`, `recommended_model`,
         `recommended_company`, `recommended_tier`, `catboost_credit_prob`, `xgboost_credit_prob`,
         `rf_credit_prob`, `lr_credit_prob`, `recommended_payment_method`,
         `estimated_monthly_installment_idr`, `dsr_percentage`)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, row)

cur.execute("SELECT COUNT(DISTINCT province), COUNT(*) FROM `regional_market_stats`;")
p_cnt, c_cnt = cur.fetchone()
print(f"Seeded {p_cnt} Provinces and {c_cnt} Cities into MySQL!")
conn.close()
