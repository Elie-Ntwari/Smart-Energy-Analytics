"""One-shot generator for architecture_globale.png (Phase 1 documentation)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1100
img = Image.new("RGB", (W, H), "#F7F9FC")
draw = ImageDraw.Draw(img)


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


f_title = font(34, True)
f_box = font(19, True)
f_small = font(14, False)
f_tiny = font(12, False)

draw.rectangle((0, 0, W, 90), fill="#0B3A5C")
draw.text((40, 16), "Smart Energy Analytics — Architecture globale", fill="white", font=f_title)
draw.text(
    (40, 56),
    "UPC-FASI · Master 1 Big Data Analytics · Groupe 4 · 2026  |  "
    "Terrain expérimental : London SmartMeter  |  Orientation métier : gestion de la demande (réf. SNEL / RDC)",
    fill="#B8D4E8",
    font=f_tiny,
)

flow = [
    (
        120,
        140,
        700,
        230,
        "#E8F1F8",
        "#0B3A5C",
        "Source de données",
        "London Datastore — SmartMeter Energy\n"
        "Consumption (UK Power Networks)\n"
        "~167 M lignes · 5 567 ménages · pas 30 min",
    ),
    (
        120,
        280,
        700,
        370,
        "#FDEDEC",
        "#922B21",
        "Ingestion batch",
        "Extraction CSV → validation minimale\n"
        "Conversion / chargement Parquet\n"
        "Orchestration Kestra (idempotente)",
    ),
    (
        120,
        420,
        700,
        510,
        "#F5EEF8",
        "#4A235A",
        "Bronze (Lake)",
        "Object storage cloud GCS/S3\nFormat colonnaire Parquet",
    ),
    (
        120,
        560,
        700,
        650,
        "#FEF5E7",
        "#9A7B0A",
        "Silver (Warehouse)",
        "BigQuery — nettoyage, typage, dédoublonnage\n"
        "Modèles dbt staging / intermediate",
    ),
    (
        120,
        700,
        700,
        790,
        "#E9F7EF",
        "#1E8449",
        "Gold (Marts)",
        "Star schema — faits & dimensions\nKPIs demande / pointes / profils",
    ),
    (
        120,
        840,
        700,
        930,
        "#EBF5FB",
        "#1A5276",
        "Aide à la décision",
        "Dashboard Streamlit\n"
        "Planification & gestion de la demande\n"
        "(orientation stratégique RDC / SNEL)",
    ),
]

for x1, y1, x2, y2, fill, stroke, title, body in flow:
    draw.rounded_rectangle((x1, y1, x2, y2), radius=14, fill=fill, outline=stroke, width=3)
    draw.text((x1 + 20, y1 + 12), title, fill=stroke, font=f_box)
    draw.multiline_text((x1 + 20, y1 + 42), body, fill="#2C3E50", font=f_small, spacing=3)


def arrow(y_from: int, y_to: int) -> None:
    x = 410
    draw.line((x, y_from, x, y_to), fill="#0B3A5C", width=3)
    draw.polygon([(x - 8, y_to - 12), (x + 8, y_to - 12), (x, y_to)], fill="#0B3A5C")


for a, b in [(230, 280), (370, 420), (510, 560), (650, 700), (790, 840)]:
    arrow(a, b)

layers = [
    (
        "Couche 6 — Restitution décisionnelle",
        "Streamlit  ·  KPIs demande, pointes, profils, aide à la planification",
        "#1B6CA8",
        (980, 130, 1480, 230),
    ),
    (
        "Couche 5 — Analytics Engineering",
        "dbt  ·  staging → intermediate → marts (faits & dimensions)",
        "#2E8B57",
        (980, 260, 1480, 360),
    ),
    (
        "Couche 4 — Data Warehouse",
        "BigQuery  ·  Silver / Gold  ·  partitionnement & clustering",
        "#C47A11",
        (980, 390, 1480, 490),
    ),
    (
        "Couche 3 — Data Lake Bronze",
        "GCS (ou S3)  ·  Apache Parquet",
        "#6B4C9A",
        (980, 520, 1480, 620),
    ),
    (
        "Couche 2 — Ingestion & Orchestration",
        "Kestra (ou Airflow)  ·  Python / Pandas  ·  option Kafka/Redpanda",
        "#B03A2E",
        (980, 650, 1480, 750),
    ),
    (
        "Couche 1 — IaC & Environnement",
        "Terraform  ·  Docker Compose",
        "#34495E",
        (980, 780, 1480, 880),
    ),
]

for title, body, color, box in layers:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle((x1, y1, x2, y2), radius=12, fill=color)
    draw.text((x1 + 18, y1 + 18), title, fill="white", font=f_box)
    draw.text((x1 + 18, y1 + 55), body, fill="#F4F6F7", font=f_small)

pairs = [(185, 180), (325, 310), (465, 450), (605, 570), (745, 710), (885, 830)]
for ly, ry in pairs:
    mid = (ly + ry) // 2
    for x in range(710, 970, 12):
        draw.ellipse((x, mid - 1, x + 4, mid + 3), fill="#95A5A6")

draw.rectangle((0, 980, W, H), fill="#EEF2F6")
draw.text(
    (40, 1000),
    "Note académique : les données sont britanniques (Londres). Elles constituent un terrain expérimental "
    "pour une approche analytique adaptable à la RDC avec des données locales.",
    fill="#1C2833",
    font=f_small,
)
draw.text(
    (40, 1035),
    "Schéma de cadrage Phase 1 — aucun pipeline opérationnel n’est revendiqué ici.  |  "
    "Smart Energy Analytics · Groupe 4",
    fill="#5D6D7E",
    font=f_tiny,
)

out = Path(__file__).resolve().parent / "architecture_globale.png"
img.save(out, "PNG", optimize=True)
print(f"saved {out} ({out.stat().st_size} bytes)")
