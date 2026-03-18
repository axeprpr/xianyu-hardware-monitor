"""Hardware catalog seed data.

Contains a comprehensive catalog of hardware products (CPUs, GPUs,
motherboards, RAM, storage, laptops) with search keywords and
reference prices for the Xianyu hardware price monitor.

Run as: python -m app.seeds.hardware_catalog
"""

from __future__ import annotations

import logging
import sys

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Base
from app.models.category import Category
from app.models.product import Product

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Catalog data
# ---------------------------------------------------------------------------

CATEGORIES = [
    {"slug": "cpu", "name": "CPU / 处理器", "icon": "cpu", "sort_order": 1},
    {"slug": "gpu", "name": "GPU / 显卡", "icon": "gpu", "sort_order": 2},
    {"slug": "motherboard", "name": "主板", "icon": "motherboard", "sort_order": 3},
    {"slug": "ram", "name": "内存", "icon": "ram", "sort_order": 4},
    {"slug": "storage", "name": "存储", "icon": "storage", "sort_order": 5},
    {"slug": "laptop", "name": "笔记本电脑", "icon": "laptop", "sort_order": 6},
]

PRODUCTS: dict[str, list[dict]] = {
    # ---- CPU - Intel ----
    "cpu": [
        {
            "brand": "Intel",
            "model": "Core i9-14900K",
            "series": "14th Gen Raptor Lake",
            "search_keywords": ["i9 14900K", "14900K", "i9-14900K"],
            "reference_price": 350000,
        },
        {
            "brand": "Intel",
            "model": "Core i9-14900KF",
            "series": "14th Gen Raptor Lake",
            "search_keywords": ["i9 14900KF", "14900KF"],
            "reference_price": 330000,
        },
        {
            "brand": "Intel",
            "model": "Core i7-14700K",
            "series": "14th Gen Raptor Lake",
            "search_keywords": ["i7 14700K", "14700K", "i7-14700K"],
            "reference_price": 250000,
        },
        {
            "brand": "Intel",
            "model": "Core i7-14700KF",
            "series": "14th Gen Raptor Lake",
            "search_keywords": ["i7 14700KF", "14700KF"],
            "reference_price": 230000,
        },
        {
            "brand": "Intel",
            "model": "Core i5-14600K",
            "series": "14th Gen Raptor Lake",
            "search_keywords": ["i5 14600K", "14600K", "i5-14600K"],
            "reference_price": 170000,
        },
        {
            "brand": "Intel",
            "model": "Core i5-14600KF",
            "series": "14th Gen Raptor Lake",
            "search_keywords": ["i5 14600KF", "14600KF"],
            "reference_price": 155000,
        },
        {
            "brand": "Intel",
            "model": "Core i9-13900K",
            "series": "13th Gen Raptor Lake",
            "search_keywords": ["i9 13900K", "13900K", "i9-13900K"],
            "reference_price": 280000,
        },
        {
            "brand": "Intel",
            "model": "Core i7-13700K",
            "series": "13th Gen Raptor Lake",
            "search_keywords": ["i7 13700K", "13700K", "i7-13700K"],
            "reference_price": 200000,
        },
        {
            "brand": "Intel",
            "model": "Core i5-13600K",
            "series": "13th Gen Raptor Lake",
            "search_keywords": ["i5 13600K", "13600K", "i5-13600K"],
            "reference_price": 150000,
        },
        {
            "brand": "Intel",
            "model": "Core i9-12900K",
            "series": "12th Gen Alder Lake",
            "search_keywords": ["i9 12900K", "12900K"],
            "reference_price": 200000,
        },
        {
            "brand": "Intel",
            "model": "Core i7-12700K",
            "series": "12th Gen Alder Lake",
            "search_keywords": ["i7 12700K", "12700K"],
            "reference_price": 150000,
        },
        {
            "brand": "Intel",
            "model": "Core i5-12600K",
            "series": "12th Gen Alder Lake",
            "search_keywords": ["i5 12600K", "12600K"],
            "reference_price": 100000,
        },
        # ---- CPU - AMD ----
        {
            "brand": "AMD",
            "model": "Ryzen 9 7950X",
            "series": "Zen 4",
            "search_keywords": ["R9 7950X", "7950X", "Ryzen 9 7950X"],
            "reference_price": 350000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 9 7950X3D",
            "series": "Zen 4",
            "search_keywords": ["R9 7950X3D", "7950X3D"],
            "reference_price": 420000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 9 7900X",
            "series": "Zen 4",
            "search_keywords": ["R9 7900X", "7900X", "Ryzen 9 7900X"],
            "reference_price": 280000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 7 7800X3D",
            "series": "Zen 4",
            "search_keywords": ["R7 7800X3D", "7800X3D", "Ryzen 7 7800X3D"],
            "reference_price": 280000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 7 7700X",
            "series": "Zen 4",
            "search_keywords": ["R7 7700X", "7700X", "Ryzen 7 7700X"],
            "reference_price": 180000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 5 7600X",
            "series": "Zen 4",
            "search_keywords": ["R5 7600X", "7600X", "Ryzen 5 7600X"],
            "reference_price": 130000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 9 5950X",
            "series": "Zen 3",
            "search_keywords": ["R9 5950X", "5950X"],
            "reference_price": 180000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 9 5900X",
            "series": "Zen 3",
            "search_keywords": ["R9 5900X", "5900X"],
            "reference_price": 150000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 7 5800X3D",
            "series": "Zen 3",
            "search_keywords": ["R7 5800X3D", "5800X3D"],
            "reference_price": 150000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 7 5800X",
            "series": "Zen 3",
            "search_keywords": ["R7 5800X", "5800X"],
            "reference_price": 100000,
        },
        {
            "brand": "AMD",
            "model": "Ryzen 5 5600X",
            "series": "Zen 3",
            "search_keywords": ["R5 5600X", "5600X"],
            "reference_price": 70000,
        },
    ],
    # ---- GPU - NVIDIA ----
    "gpu": [
        {
            "brand": "NVIDIA",
            "model": "RTX 4090",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4090", "4090显卡"],
            "reference_price": 1200000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4080 SUPER",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4080 SUPER", "4080S"],
            "reference_price": 700000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4080",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4080", "4080显卡"],
            "reference_price": 650000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4070 Ti SUPER",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4070 Ti SUPER", "4070TiS"],
            "reference_price": 550000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4070 Ti",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4070 Ti", "4070Ti"],
            "reference_price": 480000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4070 SUPER",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4070 SUPER", "4070S"],
            "reference_price": 400000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4070",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4070", "4070显卡"],
            "reference_price": 350000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4060 Ti",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4060 Ti", "4060Ti"],
            "reference_price": 280000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 4060",
            "series": "Ada Lovelace",
            "search_keywords": ["RTX 4060", "4060显卡"],
            "reference_price": 220000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3090 Ti",
            "series": "Ampere",
            "search_keywords": ["RTX 3090 Ti", "3090Ti"],
            "reference_price": 500000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3090",
            "series": "Ampere",
            "search_keywords": ["RTX 3090", "3090显卡"],
            "reference_price": 400000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3080 Ti",
            "series": "Ampere",
            "search_keywords": ["RTX 3080 Ti", "3080Ti"],
            "reference_price": 300000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3080",
            "series": "Ampere",
            "search_keywords": ["RTX 3080", "3080显卡"],
            "reference_price": 250000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3070 Ti",
            "series": "Ampere",
            "search_keywords": ["RTX 3070 Ti", "3070Ti"],
            "reference_price": 200000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3070",
            "series": "Ampere",
            "search_keywords": ["RTX 3070", "3070显卡"],
            "reference_price": 180000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3060 Ti",
            "series": "Ampere",
            "search_keywords": ["RTX 3060 Ti", "3060Ti"],
            "reference_price": 150000,
        },
        {
            "brand": "NVIDIA",
            "model": "RTX 3060",
            "series": "Ampere",
            "search_keywords": ["RTX 3060", "3060显卡"],
            "reference_price": 120000,
        },
        # ---- GPU - AMD ----
        {
            "brand": "AMD",
            "model": "RX 7900 XTX",
            "series": "RDNA 3",
            "search_keywords": ["RX 7900 XTX", "7900XTX"],
            "reference_price": 550000,
        },
        {
            "brand": "AMD",
            "model": "RX 7900 XT",
            "series": "RDNA 3",
            "search_keywords": ["RX 7900 XT", "7900XT"],
            "reference_price": 450000,
        },
        {
            "brand": "AMD",
            "model": "RX 7800 XT",
            "series": "RDNA 3",
            "search_keywords": ["RX 7800 XT", "7800XT"],
            "reference_price": 300000,
        },
        {
            "brand": "AMD",
            "model": "RX 7600",
            "series": "RDNA 3",
            "search_keywords": ["RX 7600", "7600显卡"],
            "reference_price": 170000,
        },
        {
            "brand": "AMD",
            "model": "RX 6950 XT",
            "series": "RDNA 2",
            "search_keywords": ["RX 6950 XT", "6950XT"],
            "reference_price": 280000,
        },
        {
            "brand": "AMD",
            "model": "RX 6800 XT",
            "series": "RDNA 2",
            "search_keywords": ["RX 6800 XT", "6800XT"],
            "reference_price": 200000,
        },
        {
            "brand": "AMD",
            "model": "RX 6700 XT",
            "series": "RDNA 2",
            "search_keywords": ["RX 6700 XT", "6700XT"],
            "reference_price": 130000,
        },
    ],
    # ---- Motherboard ----
    "motherboard": [
        {
            "brand": "ASUS",
            "model": "ROG MAXIMUS Z790 HERO",
            "series": "Z790",
            "search_keywords": ["Z790 HERO", "ROG MAXIMUS Z790"],
            "reference_price": 350000,
        },
        {
            "brand": "ASUS",
            "model": "ROG STRIX Z790-E",
            "series": "Z790",
            "search_keywords": ["Z790-E", "ROG STRIX Z790"],
            "reference_price": 280000,
        },
        {
            "brand": "MSI",
            "model": "MEG Z790 ACE",
            "series": "Z790",
            "search_keywords": ["Z790 ACE", "MEG Z790"],
            "reference_price": 300000,
        },
        {
            "brand": "MSI",
            "model": "MPG Z790 CARBON WIFI",
            "series": "Z790",
            "search_keywords": ["Z790 CARBON", "MPG Z790"],
            "reference_price": 200000,
        },
        {
            "brand": "GIGABYTE",
            "model": "Z790 AORUS MASTER",
            "series": "Z790",
            "search_keywords": ["Z790 AORUS MASTER"],
            "reference_price": 280000,
        },
        {
            "brand": "ASUS",
            "model": "ROG CROSSHAIR X670E HERO",
            "series": "X670E",
            "search_keywords": ["X670E HERO", "ROG CROSSHAIR X670E"],
            "reference_price": 400000,
        },
        {
            "brand": "MSI",
            "model": "MEG X670E ACE",
            "series": "X670E",
            "search_keywords": ["X670E ACE", "MEG X670E"],
            "reference_price": 320000,
        },
        {
            "brand": "GIGABYTE",
            "model": "X670E AORUS MASTER",
            "series": "X670E",
            "search_keywords": ["X670E AORUS MASTER"],
            "reference_price": 300000,
        },
        {
            "brand": "ASUS",
            "model": "ROG STRIX B650E-E",
            "series": "B650E",
            "search_keywords": ["B650E-E", "ROG STRIX B650E"],
            "reference_price": 180000,
        },
        {
            "brand": "MSI",
            "model": "MAG B650 TOMAHAWK WIFI",
            "series": "B650",
            "search_keywords": ["B650 TOMAHAWK", "MAG B650"],
            "reference_price": 120000,
        },
    ],
    # ---- RAM ----
    "ram": [
        {
            "brand": "G.SKILL",
            "model": "Trident Z5 RGB DDR5-6000 32GB(2x16GB)",
            "series": "DDR5",
            "search_keywords": ["芝奇 Z5 DDR5 6000 32G", "Trident Z5 DDR5 6000"],
            "reference_price": 80000,
        },
        {
            "brand": "G.SKILL",
            "model": "Trident Z5 RGB DDR5-6400 32GB(2x16GB)",
            "series": "DDR5",
            "search_keywords": ["芝奇 Z5 DDR5 6400 32G"],
            "reference_price": 100000,
        },
        {
            "brand": "CORSAIR",
            "model": "Dominator Platinum DDR5-6000 32GB(2x16GB)",
            "series": "DDR5",
            "search_keywords": ["海盗船 统治者 DDR5 6000", "Dominator DDR5 6000"],
            "reference_price": 90000,
        },
        {
            "brand": "Kingston",
            "model": "FURY Beast DDR5-5600 32GB(2x16GB)",
            "series": "DDR5",
            "search_keywords": ["金士顿 野兽 DDR5 5600 32G", "FURY Beast DDR5"],
            "reference_price": 50000,
        },
        {
            "brand": "G.SKILL",
            "model": "Trident Z Neo DDR4-3600 32GB(2x16GB)",
            "series": "DDR4",
            "search_keywords": ["芝奇 焰光戟 DDR4 3600 32G"],
            "reference_price": 45000,
        },
        {
            "brand": "CORSAIR",
            "model": "Vengeance DDR4-3200 32GB(2x16GB)",
            "series": "DDR4",
            "search_keywords": ["海盗船 复仇者 DDR4 3200 32G"],
            "reference_price": 35000,
        },
    ],
    # ---- Storage ----
    "storage": [
        {
            "brand": "Samsung",
            "model": "990 PRO 2TB",
            "series": "NVMe SSD",
            "search_keywords": ["三星 990 PRO 2T", "Samsung 990 PRO 2TB"],
            "reference_price": 100000,
        },
        {
            "brand": "Samsung",
            "model": "990 PRO 1TB",
            "series": "NVMe SSD",
            "search_keywords": ["三星 990 PRO 1T", "Samsung 990 PRO 1TB"],
            "reference_price": 60000,
        },
        {
            "brand": "Samsung",
            "model": "980 PRO 2TB",
            "series": "NVMe SSD",
            "search_keywords": ["三星 980 PRO 2T"],
            "reference_price": 80000,
        },
        {
            "brand": "Samsung",
            "model": "980 PRO 1TB",
            "series": "NVMe SSD",
            "search_keywords": ["三星 980 PRO 1T"],
            "reference_price": 45000,
        },
        {
            "brand": "WD",
            "model": "SN850X 2TB",
            "series": "NVMe SSD",
            "search_keywords": ["西数 SN850X 2T", "WD SN850X 2TB"],
            "reference_price": 90000,
        },
        {
            "brand": "WD",
            "model": "SN850X 1TB",
            "series": "NVMe SSD",
            "search_keywords": ["西数 SN850X 1T", "WD SN850X 1TB"],
            "reference_price": 50000,
        },
        {
            "brand": "Crucial",
            "model": "T700 2TB",
            "series": "NVMe SSD",
            "search_keywords": ["英睿达 T700 2T", "Crucial T700 2TB"],
            "reference_price": 120000,
        },
    ],
    # ---- Laptop ----
    "laptop": [
        {
            "brand": "Apple",
            "model": "MacBook Pro 14 M3 Pro",
            "series": "MacBook Pro",
            "search_keywords": ["MacBook Pro 14 M3 Pro", "MBP14 M3 Pro"],
            "reference_price": 1200000,
        },
        {
            "brand": "Apple",
            "model": "MacBook Pro 16 M3 Max",
            "series": "MacBook Pro",
            "search_keywords": ["MacBook Pro 16 M3 Max", "MBP16 M3 Max"],
            "reference_price": 2000000,
        },
        {
            "brand": "Apple",
            "model": "MacBook Air 15 M3",
            "series": "MacBook Air",
            "search_keywords": ["MacBook Air 15 M3", "MBA15 M3"],
            "reference_price": 800000,
        },
        {
            "brand": "Apple",
            "model": "MacBook Air 13 M3",
            "series": "MacBook Air",
            "search_keywords": ["MacBook Air 13 M3", "MBA13 M3"],
            "reference_price": 650000,
        },
        {
            "brand": "Lenovo",
            "model": "Legion Y9000P 2024 RTX4060",
            "series": "Legion",
            "search_keywords": ["拯救者 Y9000P 2024 4060", "Y9000P 2024"],
            "reference_price": 700000,
        },
        {
            "brand": "Lenovo",
            "model": "Legion Y9000P 2024 RTX4070",
            "series": "Legion",
            "search_keywords": ["拯救者 Y9000P 2024 4070"],
            "reference_price": 850000,
        },
        {
            "brand": "ASUS",
            "model": "ROG Zephyrus G16 2024",
            "series": "ROG",
            "search_keywords": ["ROG 幻16 2024", "Zephyrus G16 2024"],
            "reference_price": 1000000,
        },
        {
            "brand": "Lenovo",
            "model": "ThinkPad X1 Carbon Gen 12",
            "series": "ThinkPad",
            "search_keywords": ["ThinkPad X1 Carbon 12代", "X1C Gen12"],
            "reference_price": 900000,
        },
    ],
}


def _get_sync_database_url() -> str:
    """Build a synchronous database URL from settings."""
    settings = get_settings()
    return (
        f"postgresql+psycopg2://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )


def main() -> None:
    """Seed the database with hardware categories and products.

    Idempotent: skips categories and products that already exist
    (matched by slug for categories, by brand+model for products).
    """
    db_url = _get_sync_database_url()
    engine = create_engine(db_url, echo=False)

    # Ensure tables exist
    Base.metadata.create_all(engine, checkfirst=True)

    with Session(engine) as session:
        # 1. Seed categories
        category_map: dict[str, int] = {}
        for cat_data in CATEGORIES:
            existing = session.execute(
                select(Category).where(Category.slug == cat_data["slug"])
            ).scalar_one_or_none()

            if existing:
                logger.info("Category '%s' already exists (id=%d)", cat_data["slug"], existing.id)
                category_map[cat_data["slug"]] = existing.id
            else:
                cat = Category(**cat_data)
                session.add(cat)
                session.flush()
                category_map[cat_data["slug"]] = cat.id
                logger.info("Created category '%s' (id=%d)", cat_data["slug"], cat.id)

        # 2. Seed products
        created_count = 0
        skipped_count = 0

        for category_slug, products_list in PRODUCTS.items():
            category_id = category_map.get(category_slug)
            if category_id is None:
                logger.error("Category '%s' not found, skipping its products", category_slug)
                continue

            for prod_data in products_list:
                existing = session.execute(
                    select(Product).where(
                        Product.brand == prod_data["brand"],
                        Product.model == prod_data["model"],
                    )
                ).scalar_one_or_none()

                if existing:
                    skipped_count += 1
                    continue

                product = Product(
                    category_id=category_id,
                    brand=prod_data["brand"],
                    model=prod_data["model"],
                    series=prod_data.get("series"),
                    search_keywords=prod_data.get("search_keywords"),
                    reference_price=prod_data.get("reference_price"),
                    is_active=True,
                )
                session.add(product)
                created_count += 1

        session.commit()

    logger.info(
        "Seed complete: %d products created, %d skipped (already exist)",
        created_count,
        skipped_count,
    )
    engine.dispose()


if __name__ == "__main__":
    main()
