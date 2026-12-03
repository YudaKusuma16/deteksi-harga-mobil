import os
import json
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

FRONTEND_PUBLIC_CARS = r"c:\Users\Atila\Downloads\NAMA_Kelompok_6_IS411-A_UTS_Data_Modelling_LEC\web-deteksi-harga-mobil\frontend\public\cars"
os.makedirs(FRONTEND_PUBLIC_CARS, exist_ok=True)

# 46 Models mapped to specific Wikimedia Commons search queries for clean exterior photographs
CAR_SEARCH_QUERIES = {
    "accord": ["Honda Accord 11th generation front", "Honda Accord CV1 front"],
    "agya": ["Toyota Agya A350 front", "Toyota Agya GR Sport front"],
    "air-ev": ["Wuling Air ev front", "Wuling Air EV Indonesia"],
    "almaz": ["Wuling Almaz RS front", "Wuling Almaz Indonesia"],
    "alvez": ["Wuling Alvez front", "Wuling Xingchi front"],
    "atto-3": ["BYD Atto 3 front", "BYD Yuan Plus front"],
    "avanza": ["Toyota Avanza W100 front", "2022 Toyota Avanza front"],
    "ayla": ["Daihatsu Ayla A350 front", "2023 Daihatsu Ayla front"],
    "baleno": ["Suzuki Baleno WB front", "2022 Suzuki Baleno front"],
    "binguo-ev": ["Wuling Binguo EV front", "Wuling Bingo front"],
    "brio": ["Honda Brio RS DD1 front", "2023 Honda Brio front"],
    "cr-v": ["Honda CR-V RS sixth generation front", "2023 Honda CR-V front"],
    "city-hatchback": ["Honda City Hatchback RS GN5 front", "Honda City Hatchback front"],
    "cloud-ev": ["Wuling Cloud EV front", "Baojun Yunduo front"],
    "creta": ["Hyundai Creta SU2id Indonesia front", "2022 Hyundai Creta front"],
    "dolphin": ["BYD Dolphin front", "2023 BYD Dolphin"],
    "ertiga": ["Suzuki Ertiga NC front", "Suzuki Ertiga Hybrid front"],
    "fortuner": ["Toyota Fortuner GR Sport AN160 front", "2021 Toyota Fortuner front"],
    "hr-v": ["Honda HR-V RV third generation front", "2022 Honda HR-V RS front"],
    "hilux": ["Toyota Hilux AN120 Double Cab front", "2021 Toyota Hilux front"],
    "ignis": ["Suzuki Ignis MF front", "2020 Suzuki Ignis front"],
    "innova-reborn": ["Toyota Kijang Innova AN140 front", "2021 Toyota Kijang Innova front"],
    "innova-zenix": ["Toyota Kijang Innova Zenix AG10 front", "Toyota Innova Zenix Hybrid front"],
    "ioniq-5": ["Hyundai Ioniq 5 NE front", "2022 Hyundai Ioniq 5 front"],
    "jimny": ["Suzuki Jimny JB74 front", "2019 Suzuki Jimny front"],
    "kona-electric": ["Hyundai Kona Electric SX2 front", "2024 Hyundai Kona Electric front"],
    "m6": ["BYD M6 2024 front", "BYD Song Max front"],
    "pajero-sport": ["Mitsubishi Pajero Sport QF facelift front", "2021 Mitsubishi Pajero Sport front"],
    "raize": ["Toyota Raize A250 front", "2021 Toyota Raize GR Sport"],
    "rocky": ["Daihatsu Rocky A250 front", "2021 Daihatsu Rocky Indonesia"],
    "rush": ["Toyota Rush F800 GR Sport front", "2018 Toyota Rush front"],
    "s-presso": ["Suzuki S-Presso front", "2022 Suzuki S-Presso"],
    "santa-fe": ["Hyundai Santa Fe TM facelift front", "Hyundai Santa Fe MX5 front"],
    "seal": ["BYD Seal front", "2023 BYD Seal"],
    "sigra": ["Daihatsu Sigra B400 facelift front", "2022 Daihatsu Sigra front"],
    "stargazer": ["Hyundai Stargazer KS front", "2022 Hyundai Stargazer"],
    "terios": ["Daihatsu Terios F800 front", "2018 Daihatsu Terios Indonesia"],
    "triton": ["Mitsubishi Triton LC2T front", "2024 Mitsubishi Triton front"],
    "veloz": ["Toyota Veloz W100 front", "2022 Toyota Veloz Q"],
    "wr-v": ["Honda WR-V DG4 front", "2022 Honda WR-V RS Indonesia"],
    "xl7": ["Suzuki XL7 NC front", "2020 Suzuki XL7 Indonesia"],
    "xenia": ["Daihatsu Xenia W100 front", "2022 Daihatsu Xenia"],
    "xforce": ["Mitsubishi Xforce front", "2023 Mitsubishi Xforce"],
    "xpander": ["Mitsubishi Xpander NC facelift front", "2022 Mitsubishi Xpander"],
    "xpander-cross": ["Mitsubishi Xpander Cross facelift front", "2022 Mitsubishi Xpander Cross"],
    "yaris": ["Toyota Yaris XP150 GR Sport front", "2021 Toyota Yaris Indonesia"]
}

HEADERS = {
    "User-Agent": "OtoNusantaraUniversityProject/1.0 (https://umn.ac.id; data-modelling-is411@umn.ac.id)"
}

def fetch_commons_photo_url(query):
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": 5,
        "prop": "imageinfo",
        "iiprop": "url|dimensions",
        "iiurlwidth": 800,
        "format": "json"
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    pages = data.get("query", {}).get("pages", {})
    if not pages:
        return None
    # Sort by search index
    sorted_pages = sorted(pages.values(), key=lambda p: p.get("index", 999))
    for page in sorted_pages:
        title = page.get("title", "").lower()
        if any(bad in title for bad in ["interior", "dashboard", "engine", "logo", "rear", "back", "cockpit", "wheel", "badge"]):
            continue
        ii_list = page.get("imageinfo", [])
        if ii_list:
            thumb_url = ii_list[0].get("thumburl") or ii_list[0].get("url")
            if thumb_url and (thumb_url.lower().endswith(".jpg") or thumb_url.lower().endswith(".jpeg") or thumb_url.lower().endswith(".png")):
                return thumb_url
    # Fallback to first result if all filtered
    first_ii = sorted_pages[0].get("imageinfo", [])
    if first_ii:
        return first_ii[0].get("thumburl") or first_ii[0].get("url")
    return None

def download_one_car(slug, queries):
    out_path = os.path.join(FRONTEND_PUBLIC_CARS, f"{slug}.jpg")
    for q in queries:
        try:
            img_url = fetch_commons_photo_url(q)
            if img_url:
                req = urllib.request.Request(img_url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=20) as resp:
                    img_bytes = resp.read()
                if len(img_bytes) > 5000:
                    with open(out_path, "wb") as f:
                        f.write(img_bytes)
                    return slug, True, img_url, len(img_bytes)
        except Exception as e:
            continue
    return slug, False, None, 0

def main():
    results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures = {ex.submit(download_one_car, slug, qs): slug for slug, qs in CAR_SEARCH_QUERIES.items()}
        for fut in as_completed(futures):
            slug, ok, url, size = fut.result()
            results.append((slug, ok, size))
            print(f"[{'OK' if ok else 'FAIL'}] {slug}.jpg ({size} bytes)")

    ok_count = sum(1 for _, ok, _ in results if ok)
    print(f"\nDownloaded {ok_count}/{len(CAR_SEARCH_QUERIES)} real car photos.")

if __name__ == "__main__":
    main()
