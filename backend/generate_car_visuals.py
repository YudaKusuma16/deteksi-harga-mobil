import os
import pandas as pd

UAS_DIR = r"c:\Users\Atila\Downloads\NAMA_Kelompok_6_IS411-A_UTS_Data_Modelling_LEC\Kelompok_6_IS411-A_UAS_Data_Modelling"
FRONTEND_PUBLIC_CARS = r"c:\Users\Atila\Downloads\NAMA_Kelompok_6_IS411-A_UTS_Data_Modelling_LEC\web-deteksi-harga-mobil\frontend\public\cars"
os.makedirs(FRONTEND_PUBLIC_CARS, exist_ok=True)

df = pd.read_csv(os.path.join(UAS_DIR, "models", "vehicle_catalog.csv"))

# Distinct studio color palettes per manufacturer / model
BRAND_PALETTES = {
    "Toyota": ("#DC2626", "#991B1B", "#FCA5A5", "#1E1B4B", "#0F172A"),
    "Honda": ("#E11D48", "#881337", "#FDA4AF", "#1F122B", "#090D16"),
    "Hyundai": ("#0284C7", "#0369A1", "#7DD3FC", "#082F49", "#071324"),
    "BYD": ("#0D9488", "#115E59", "#5EEAD4", "#042F2E", "#06141F"),
    "Mitsubishi": ("#EA580C", "#9A3412", "#FDBA74", "#27120B", "#0C0F17"),
    "Wuling": ("#2563EB", "#1E40AF", "#93C5FD", "#172554", "#091020"),
    "Suzuki": ("#4F46E5", "#3730A3", "#A5B4FC", "#1E1B4B", "#0A0E1A"),
    "Daihatsu": ("#D97706", "#92400E", "#FCD34D", "#271709", "#0C0E14")
}

MODEL_COLOR_OVERRIDES = {
    "Air EV": ("#38BDF8", "#0284C7", "#BAE6FD", "#0C2D48", "#071320"),
    "Binguo EV": ("#10B981", "#047857", "#A7F3D0", "#062C22", "#061218"),
    "Cloud EV": ("#A855F7", "#6B21A8", "#E9D5FF", "#23123B", "#0B0A18"),
    "Ioniq 5": ("#94A3B8", "#475569", "#E2E8F0", "#0F172A", "#050914"),
    "Kona Electric": ("#06B6D4", "#0E7490", "#A5F3FC", "#083344", "#06101E"),
    "Seal": ("#3B82F6", "#1D4ED8", "#BFDBFE", "#0F244A", "#050B18"),
    "Atto 3": ("#14B8A6", "#0F766E", "#99F6E4", "#072B2B", "#06111A"),
    "Dolphin": ("#EC4899", "#9D174D", "#FBCFE8", "#2D0F24", "#0D0B18"),
    "Fortuner": ("#E2E8F0", "#64748B", "#FFFFFF", "#1E293B", "#090D16"),
    "Pajero Sport": ("#CBD5E1", "#475569", "#F8FAFC", "#111827", "#070A12"),
    "Jimny": ("#84CC16", "#4D7C0F", "#D9F99D", "#1A2E05", "#091108"),
    "Accord": ("#F8FAFC", "#64748B", "#FFFFFF", "#0F172A", "#05070E"),
    "CR-V": ("#1E40AF", "#1E3A8A", "#93C5FD", "#0F172A", "#060B16"),
    "Brio": ("#F97316", "#C2410C", "#FED7AA", "#2A1208", "#0C0A12")
}

def get_car_silhouette_paths(body_style):
    if body_style == "SUV":
        return {
            "shadow": '<ellipse cx="320" cy="252" rx="235" ry="18" fill="url(#floorShadow)"/>',
            "body": '<path d="M 88 205 L 82 175 Q 82 152 108 146 L 176 138 L 235 92 Q 248 83 272 82 L 455 82 Q 485 83 504 104 L 542 142 L 560 155 Q 572 165 570 192 L 564 212 Q 560 222 542 222 L 495 222 L 155 222 L 102 222 Q 88 220 88 205 Z" fill="url(#carBodyGrad)" stroke="url(#rimHighlight)" stroke-width="1.5"/>',
            "Cladding": '<path d="M 96 218 L 555 218 L 552 224 L 100 224 Z" fill="#090D16" opacity="0.85"/>',
            "windows": '<path d="M 244 94 L 192 136 L 325 136 L 325 92 L 266 92 Q 252 92 244 94 Z M 338 92 L 338 136 L 452 136 L 432 92 Z M 445 92 L 464 136 L 518 136 L 488 100 Q 475 92 445 92 Z" fill="url(#glassGrad)" stroke="#94A3B8" stroke-width="0.8" stroke-opacity="0.45"/>',
            "roof_rail": '<path d="M 255 80 L 472 80 L 466 75 L 262 75 Z" fill="#CBD5E1" opacity="0.65"/>',
            "crease": '<path d="M 115 166 Q 310 158 548 164" stroke="url(#creaseGrad)" stroke-width="2.2" fill="none" opacity="0.75"/>',
            "headlight": '<path d="M 84 166 L 122 158 L 116 174 L 83 176 Z" fill="#E0F2FE" filter="url(#glow)"/><path d="M 552 154 L 568 160 L 566 175 L 546 170 Z" fill="#EF4444" filter="url(#glow)"/>',
            "wheels": (182, 222, 464, 222, 42)
        }
    elif body_style == "MPV":
        return {
            "shadow": '<ellipse cx="320" cy="252" rx="242" ry="17" fill="url(#floorShadow)"/>',
            "body": '<path d="M 80 208 L 76 178 Q 78 156 105 146 L 164 132 L 228 86 Q 244 77 270 76 L 485 78 Q 518 80 536 106 L 562 152 Q 570 168 566 198 L 560 216 Q 554 224 535 224 L 100 224 Q 82 222 80 208 Z" fill="url(#carBodyGrad)" stroke="url(#rimHighlight)" stroke-width="1.5"/>',
            "Cladding": '<path d="M 92 219 L 555 219 L 550 225 L 96 225 Z" fill="#090D16" opacity="0.8"/>',
            "windows": '<path d="M 235 88 L 178 130 L 312 130 L 312 86 L 258 86 Z M 324 86 L 324 130 L 438 130 L 434 86 Z M 446 86 L 450 130 L 534 130 L 516 96 Q 504 86 446 86 Z" fill="url(#glassGrad)" stroke="#94A3B8" stroke-width="0.8" stroke-opacity="0.45"/>',
            "roof_rail": '<path d="M 248 75 L 492 76" stroke="#E2E8F0" stroke-width="2.5" opacity="0.5"/>',
            "crease": '<path d="M 105 168 L 548 164" stroke="url(#creaseGrad)" stroke-width="2" fill="none" opacity="0.7"/>',
            "headlight": '<path d="M 78 166 L 118 156 L 112 172 L 77 176 Z" fill="#E0F2FE" filter="url(#glow)"/><path d="M 548 152 L 565 160 L 564 176 L 542 170 Z" fill="#EF4444" filter="url(#glow)"/>',
            "wheels": (176, 224, 468, 224, 39)
        }
    elif body_style == "Hatchback":
        return {
            "shadow": '<ellipse cx="320" cy="252" rx="215" ry="16" fill="url(#floorShadow)"/>',
            "body": '<path d="M 106 206 L 102 178 Q 104 156 130 148 L 194 136 L 254 92 Q 272 82 302 82 L 456 84 Q 492 86 514 118 L 540 162 Q 548 178 544 204 L 536 220 Q 528 224 508 224 L 124 224 Q 108 222 106 206 Z" fill="url(#carBodyGrad)" stroke="url(#rimHighlight)" stroke-width="1.5"/>',
            "Cladding": '<path d="M 118 219 L 530 219 L 526 225 L 122 225 Z" fill="#090D16" opacity="0.8"/>',
            "windows": '<path d="M 262 94 L 208 134 L 336 134 L 336 92 L 285 92 Z M 348 92 L 348 134 L 495 134 L 474 98 Q 460 92 348 92 Z" fill="url(#glassGrad)" stroke="#94A3B8" stroke-width="0.8" stroke-opacity="0.45"/>',
            "roof_rail": '<path d="M 475 84 L 502 80 L 495 90 Z" fill="url(#carBodyGrad)"/>',
            "crease": '<path d="M 128 170 Q 320 160 525 166" stroke="url(#creaseGrad)" stroke-width="2" fill="none" opacity="0.75"/>',
            "headlight": '<path d="M 104 168 L 142 158 L 135 174 L 103 177 Z" fill="#E0F2FE" filter="url(#glow)"/><path d="M 524 154 L 542 162 L 540 178 L 520 170 Z" fill="#EF4444" filter="url(#glow)"/>',
            "wheels": (190, 224, 456, 224, 38)
        }
    elif body_style == "Sedan":
        return {
            "shadow": '<ellipse cx="320" cy="252" rx="245" ry="16" fill="url(#floorShadow)"/>',
            "body": '<path d="M 74 206 L 70 180 Q 74 160 104 152 L 188 138 L 256 96 Q 278 86 312 86 L 424 88 Q 456 90 492 126 L 554 142 Q 572 150 570 182 L 564 212 Q 558 224 536 224 L 96 224 Q 76 222 74 206 Z" fill="url(#carBodyGrad)" stroke="url(#rimHighlight)" stroke-width="1.5"/>',
            "Cladding": '<path d="M 88 219 L 552 219 L 548 225 L 92 225 Z" fill="#090D16" opacity="0.8"/>',
            "windows": '<path d="M 264 98 L 202 136 L 336 136 L 336 94 L 292 94 Z M 348 94 L 348 136 L 478 136 L 435 98 Q 418 94 348 94 Z" fill="url(#glassGrad)" stroke="#94A3B8" stroke-width="0.8" stroke-opacity="0.45"/>',
            "roof_rail": '',
            "crease": '<path d="M 98 170 Q 320 158 555 162" stroke="url(#creaseGrad)" stroke-width="2" fill="none" opacity="0.8"/>',
            "headlight": '<path d="M 72 172 L 114 162 L 108 176 L 71 180 Z" fill="#E0F2FE" filter="url(#glow)"/><path d="M 548 152 L 568 158 L 566 174 L 544 168 Z" fill="#EF4444" filter="url(#glow)"/>',
            "wheels": (176, 224, 468, 224, 39)
        }
    else:  # Pickup
        return {
            "shadow": '<ellipse cx="320" cy="252" rx="245" ry="18" fill="url(#floorShadow)"/>',
            "body": '<path d="M 76 202 L 72 168 Q 74 146 102 140 L 182 132 L 234 86 Q 246 78 268 78 L 392 78 L 392 138 L 558 138 Q 570 142 568 178 L 564 210 Q 558 220 540 220 L 96 220 Q 78 218 76 202 Z" fill="url(#carBodyGrad)" stroke="url(#rimHighlight)" stroke-width="1.5"/>',
            "Cladding": '<path d="M 92 215 L 552 215 L 548 222 L 96 222 Z" fill="#090D16" opacity="0.85"/>',
            "windows": '<path d="M 242 88 L 196 130 L 308 130 L 308 86 L 260 86 Z M 320 86 L 320 130 L 380 130 L 380 86 Z" fill="url(#glassGrad)" stroke="#94A3B8" stroke-width="0.8" stroke-opacity="0.45"/>',
            "roof_rail": '<path d="M 392 92 L 425 138" stroke="#94A3B8" stroke-width="3" opacity="0.7"/>',
            "crease": '<path d="M 98 162 L 555 162" stroke="url(#creaseGrad)" stroke-width="2.2" fill="none" opacity="0.75"/>',
            "headlight": '<path d="M 74 158 L 110 150 L 106 168 L 73 170 Z" fill="#E0F2FE" filter="url(#glow)"/><path d="M 554 148 L 568 152 L 566 174 L 552 170 Z" fill="#EF4444" filter="url(#glow)"/>',
            "wheels": (176, 222, 468, 222, 43)
        }

def build_wheel_svg(cx, cy, r):
    return f"""
    <g>
      <circle cx="{cx}" cy="{cy}" r="{r+4}" fill="#050811"/>
      <circle cx="{cx}" cy="{cy}" r="{r}" fill="#111827" stroke="#334155" stroke-width="2"/>
      <circle cx="{cx}" cy="{cy}" r="{int(r*0.72)}" fill="url(#alloyGrad)" stroke="#E2E8F0" stroke-width="1.5"/>
      <circle cx="{cx}" cy="{cy}" r="{int(r*0.24)}" fill="#0F172A" stroke="#94A3B8" stroke-width="1.5"/>
      <line x1="{cx-int(r*0.68)}" y1="{cy}" x2="{cx+int(r*0.68)}" y2="{cy}" stroke="#CBD5E1" stroke-width="2.5"/>
      <line x1="{cx}" y1="{cy-int(r*0.68)}" x2="{cx}" y2="{cy+int(r*0.68)}" stroke="#CBD5E1" stroke-width="2.5"/>
      <line x1="{cx-int(r*0.48)}" y1="{cy-int(r*0.48)}" x2="{cx+int(r*0.48)}" y2="{cy+int(r*0.48)}" stroke="#94A3B8" stroke-width="2"/>
      <line x1="{cx-int(r*0.48)}" y1="{cy+int(r*0.48)}" x2="{cx+int(r*0.48)}" y2="{cy-int(r*0.48)}" stroke="#94A3B8" stroke-width="2"/>
    </g>
    """

def slugify(name):
    return name.lower().replace(" ", "-").replace("/", "-")

count = 0
for _, row in df.iterrows():
    model = row["Model"]
    company = row["Company"]
    bstyle = row["Body_Style"]
    engine = row["Engine"]
    tier = row["Brand_Market_Tier"]

    c_main, c_dark, c_light, bg_top, bg_bot = MODEL_COLOR_OVERRIDES.get(
        model, BRAND_PALETTES.get(company, ("#3B82F6", "#1D4ED8", "#93C5FD", "#0F172A", "#090D16"))
    )

    sil = get_car_silhouette_paths(bstyle)
    wx1, wy1, wx2, wy2, wr = sil["wheels"]

    is_ev = "Electric" in engine or "Hybrid" in engine
    badge_color = "#10B981" if "Electric" in engine else ("#38BDF8" if "Hybrid" in engine else "#F59E0B")
    powertrain_tag = "BEV ELECTRIC" if "Electric" in engine else ("HYBRID HEV" if "Hybrid" in engine else f"{bstyle.upper()} SERIES")

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 310" width="100%" height="100%">
  <defs>
    <linearGradient id="studioBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg_top}"/>
      <stop offset="55%" stop-color="{bg_bot}"/>
      <stop offset="100%" stop-color="#04070D"/>
    </linearGradient>
    <radialGradient id="spotLight" cx="50%" cy="32%" r="60%">
      <stop offset="0%" stop-color="{c_main}" stop-opacity="0.32"/>
      <stop offset="60%" stop-color="{c_dark}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="floorShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.85"/>
      <stop offset="70%" stop-color="#000000" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="carBodyGrad" x1="15%" y1="0%" x2="85%" y2="100%">
      <stop offset="0%" stop-color="{c_light}"/>
      <stop offset="28%" stop-color="{c_main}"/>
      <stop offset="82%" stop-color="{c_dark}"/>
      <stop offset="100%" stop-color="#090D16"/>
    </linearGradient>
    <linearGradient id="rimHighlight" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{c_light}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.25"/>
    </linearGradient>
    <linearGradient id="glassGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1E293B"/>
      <stop offset="45%" stop-color="#0F172A"/>
      <stop offset="100%" stop-color="#020617"/>
    </linearGradient>
    <linearGradient id="creaseGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="alloyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F1F5F9"/>
      <stop offset="50%" stop-color="#64748B"/>
      <stop offset="100%" stop-color="#1E293B"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feComposite in="SourceGraphic" in2="blur" operator="over"/>
    </filter>
  </defs>

  <!-- Studio Backdrop -->
  <rect width="640" height="310" fill="url(#studioBg)"/>
  <rect width="640" height="310" fill="url(#spotLight)"/>

  <!-- Subtle Showroom Grid Floor Horizon -->
  <line x1="0" y1="238" x2="640" y2="238" stroke="#334155" stroke-width="1" stroke-opacity="0.4"/>
  <path d="M 0 285 L 640 285" stroke="{c_main}" stroke-width="0.6" stroke-opacity="0.25"/>

  <!-- Watermark Typography in Studio Background -->
  <text x="34" y="64" font-family="Arial, sans-serif" font-weight="900" font-size="34" fill="#FFFFFF" fill-opacity="0.06" letter-spacing="3">{company.upper()}</text>
  <text x="36" y="92" font-family="Arial, sans-serif" font-weight="800" font-size="18" fill="{c_light}" fill-opacity="0.18" letter-spacing="1.5">{model.upper()}</text>

  <!-- Top Right Badge -->
  <rect x="488" y="22" width="128" height="24" rx="12" fill="#0F172A" fill-opacity="0.75" stroke="{badge_color}" stroke-width="1.2"/>
  <text x="552" y="38" font-family="Arial, sans-serif" font-weight="700" font-size="10" fill="{badge_color}" text-anchor="middle" letter-spacing="1">{powertrain_tag}</text>

  <!-- Vehicle Render -->
  {sil["shadow"]}
  {sil["roof_rail"]}
  {sil["body"]}
  {sil["Cladding"]}
  {sil["windows"]}
  {sil["crease"]}
  {sil["headlight"]}
  {build_wheel_svg(wx1, wy1, wr)}
  {build_wheel_svg(wx2, wy2, wr)}
</svg>"""

    fname = f"{slugify(model)}.svg"
    with open(os.path.join(FRONTEND_PUBLIC_CARS, fname), "w", encoding="utf-8") as f:
        f.write(svg_content)
    count += 1

print(f"Generated {count} custom studio vehicle SVG renders in {FRONTEND_PUBLIC_CARS}")
