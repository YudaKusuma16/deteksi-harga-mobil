import os
import pymysql
from download_real_car_photos import download_one_car

conn = pymysql.connect(host='127.0.0.1', user='root', password='', database='db_deteksi_harga_mobil', autocommit=True)
cur = conn.cursor()

# 1. Fix transmissions on existing models in vehicle_catalog so EVs/Hybrids and modern AT SUVs/Sedans have accurate transmission
auto_models = [
    'Accord', 'Air EV', 'Almaz', 'Atto 3', 'Avanza', 'Baleno', 'Binguo EV', 'Brio',
    'CR-V', 'City Hatchback', 'Cloud EV', 'Creta', 'Dolphin', 'Fortuner', 'HR-V',
    'Hilux', 'Ignis', 'Innova Reborn', 'Innova Zenix', 'Ioniq 5', 'Kona Electric',
    'M6', 'Pajero Sport', 'Raize', 'Rocky', 'Rush', 'Santa Fe', 'Seal', 'Stargazer',
    'Veloz', 'WR-V', 'XL7', 'Xforce', 'Xpander', 'Xpander Cross', 'Yaris'
]
for m in auto_models:
    cur.execute("UPDATE vehicle_catalog SET transmission = 'Automatic' WHERE model = %s", (m,))

# Keep manual models for explicit Manual (MT) filter: Agya, Ayla, Alvez, Ertiga, Jimny, S-Presso, Sigra, Terios, Triton, Xenia
manual_models = ['Agya', 'Ayla', 'Alvez', 'Ertiga', 'Jimny', 'S-Presso', 'Sigra', 'Terios', 'Triton', 'Xenia']
for m in manual_models:
    cur.execute("UPDATE vehicle_catalog SET transmission = 'Manual' WHERE model = %s", (m,))

# Fix Ertiga & XL7 powertrain to HEV (Hybrid) so Hybrid filter has entry/mid options alongside Innova Zenix
cur.execute("UPDATE vehicle_catalog SET engine = '1.5L Hybrid', powertrain_type = 'HEV (Hybrid)' WHERE model IN ('Ertiga', 'XL7')")

# 2. Add complete Sedan & Pickup & Hybrid lineup so every Body Style & Powertrain has rich options across price brackets
additional_models = [
    # Sedans
    ('Vios', 'Toyota', 'Mid-Market', 'Sedan', '1.5L Dual VVT-i', 'ICE Petrol', 'Automatic', 365000000, 1420, 0.7480, 109500000, 8150000, 28.5, 3.04, 'Black'),
    ('City Sedan', 'Honda', 'Premium', 'Sedan', '1.5L i-VTEC', 'ICE Petrol', 'Automatic', 402000000, 1380, 0.7520, 120600000, 8950000, 29.0, 3.05, 'White'),
    ('Corolla Altis', 'Toyota', 'Mid-Market', 'Sedan', '1.8L Hybrid', 'HEV (Hybrid)', 'Automatic', 575000000, 1190, 0.7350, 172500000, 12800000, 31.0, 3.07, 'Black'),
    ('Civic RS', 'Honda', 'Premium', 'Sedan', '1.5L VTEC Turbo', 'ICE Petrol', 'Automatic', 616000000, 1540, 0.7490, 184800000, 13750000, 30.2, 3.08, 'Red'),
    ('Ioniq 6', 'Hyundai', 'Premium', 'Sedan', 'Electric Motor', 'BEV (Full Electric)', 'Automatic', 785000000, 980, 0.7410, 235500000, 17400000, 32.0, 3.06, 'Silver'),
    # Pickups
    ('Carry Pickup', 'Suzuki', 'Entry-Level', 'Pickup', '1.5L K15B-C', 'ICE Petrol', 'Manual', 172000000, 3450, 0.7820, 51600000, 3850000, 24.0, 3.03, 'White'),
    ('Gran Max PU', 'Daihatsu', 'Entry-Level', 'Pickup', '1.5L Dual VVT-i', 'ICE Petrol', 'Manual', 176000000, 3390, 0.7790, 52800000, 3940000, 24.5, 3.02, 'White'),
    ('L300', 'Mitsubishi', 'Mid-Market', 'Pickup', '2.2L Euro4 Diesel', 'ICE Diesel', 'Manual', 235000000, 2890, 0.7680, 70500000, 5250000, 26.0, 3.04, 'Black'),
    ('Hilux Rangga', 'Toyota', 'Mid-Market', 'Pickup', '2.4L Diesel', 'ICE Diesel', 'Automatic', 295000000, 2150, 0.7590, 88500000, 6580000, 27.5, 3.06, 'White'),
    # Additional Hybrid SUVs
    ('Yaris Cross Hybrid', 'Toyota', 'Mid-Market', 'SUV', '1.5L Hybrid', 'HEV (Hybrid)', 'Automatic', 440000000, 1890, 0.7510, 132000000, 9820000, 28.0, 3.07, 'White')
]

for row in additional_models:
    cur.execute("""
        INSERT INTO vehicle_catalog
        (model, company, brand_tier, body_style, engine, powertrain_type, transmission,
         price_idr, total_sales, credit_share, avg_dp_credit, avg_installment_credit,
         avg_delivery_days, avg_satisfaction, top_color)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        body_style=VALUES(body_style), engine=VALUES(engine), powertrain_type=VALUES(powertrain_type),
        transmission=VALUES(transmission), price_idr=VALUES(price_idr)
    """, row)

cur.execute("SELECT body_style, COUNT(*) FROM vehicle_catalog GROUP BY body_style")
print("Catalog counts by body_style:", cur.fetchall())
cur.execute("SELECT powertrain_type, COUNT(*) FROM vehicle_catalog GROUP BY powertrain_type")
print("Catalog counts by powertrain_type:", cur.fetchall())
conn.close()

# Download real photos for the 10 new models
new_photo_queries = {
    "vios": ["2023 Toyota Vios front", "Toyota Yaris Ativ AC100 front"],
    "city-sedan": ["Honda City GN2 sedan front", "2021 Honda City sedan front"],
    "corolla-altis": ["Toyota Corolla Altis E210 Hybrid front", "2020 Toyota Corolla Altis front"],
    "civic-rs": ["Honda Civic FE RS front", "2022 Honda Civic sedan front"],
    "ioniq-6": ["Hyundai Ioniq 6 CE front", "2023 Hyundai Ioniq 6 front"],
    "carry-pickup": ["Suzuki Carry DF64T front", "2019 Suzuki Carry pickup"],
    "gran-max-pu": ["Daihatsu Gran Max truck front", "Daihatsu Gran Max pickup"],
    "l300": ["Mitsubishi Colt L300 front", "Mitsubishi Delica truck Indonesia"],
    "hilux-rangga": ["Toyota Hilux Champ front", "Toyota Rangga front"],
    "yaris-cross-hybrid": ["Toyota Yaris Cross AC200 front", "2023 Toyota Yaris Cross Indonesia"]
}

for slug, qs in new_photo_queries.items():
    res = download_one_car(slug, qs)
    print("Photo:", res[0], res[1], res[3])

