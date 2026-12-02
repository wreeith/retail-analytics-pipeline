
import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

STORES = [
    {
        "store_code": "STORE_001",
        "name": "Central Market",
        "city": "Amsterdam",
        "country": "Netherlands",
        "timezone": "Europe/Amsterdam",
    },
    {
        "store_code": "STORE_002",
        "name": "North Market",
        "city": "Rotterdam",
        "country": "Netherlands",
        "timezone": "Europe/Amsterdam",
    },
    {
        "store_code": "STORE_003",
        "name": "West Market",
        "city": "Berlin",
        "country": "Germany",
        "timezone": "Europe/Berlin",
    },
    {
        "store_code": "STORE_004",
        "name": "South Market",
        "city": "Paris",
        "country": "France",
        "timezone": "Europe/Paris",
    },
    {
        "store_code": "STORE_005",
        "name": "East Market",
        "city": "Vienna",
        "country": "Austria",
        "timezone": "Europe/Vienna",
    },
]

PRODUCTS = [
    ("SKU_001", "Coffee", "Beverages", 8.50),
    ("SKU_002", "Tea", "Beverages", 5.20),
    ("SKU_003", "Orange Juice", "Beverages", 3.50),
    ("SKU_004", "Water", "Beverages", 1.50),
    ("SKU_005", "Milk", "Dairy", 2.20),
    ("SKU_006", "Cheese", "Dairy", 6.80),
    ("SKU_007", "Butter", "Dairy", 3.40),
    ("SKU_008", "Yogurt", "Dairy", 1.80),
    ("SKU_009", "Bread", "Bakery", 2.50),
    ("SKU_010", "Croissant", "Bakery", 1.70),
    ("SKU_011", "Baguette", "Bakery", 2.00),
    ("SKU_012", "Muffin", "Bakery", 2.80),
    ("SKU_013", "Apple", "Fruits", 0.80),
    ("SKU_014", "Banana", "Fruits", 0.60),
    ("SKU_015", "Orange", "Fruits", 0.90),
    ("SKU_016", "Strawberry", "Fruits", 4.50),
    ("SKU_017", "Tomato", "Vegetables", 2.20),
    ("SKU_018", "Potato", "Vegetables", 1.50),
    ("SKU_019", "Carrot", "Vegetables", 1.30),
    ("SKU_020", "Cucumber", "Vegetables", 1.70),
    ("SKU_021", "Chicken", "Meat", 9.50),
    ("SKU_022", "Beef", "Meat", 13.80),
    ("SKU_023", "Salmon", "Seafood", 15.50),
    ("SKU_024", "Tuna", "Seafood", 8.90),
    ("SKU_025", "Rice", "Groceries", 3.20),
    ("SKU_026", "Pasta", "Groceries", 2.40),
    ("SKU_027", "Olive Oil", "Groceries", 7.50),
    ("SKU_028", "Chocolate", "Sweets", 2.90),
    ("SKU_029", "Cookies", "Sweets", 3.10),
    ("SKU_030", "Ice Cream", "Sweets", 4.20),
]


def write_csv(file_path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    """Write a list of dictionaries to a CSV file."""
    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_stores() -> list[dict]:
    """Return store records."""
    return [store.copy() for store in STORES]


def generate_products() -> list[dict]:
    """Return product records."""
    return [
        {
            "sku": sku,
            "name": name,
            "category": category,
            "is_active": True,
        }
        for sku, name, category, price in PRODUCTS
    ]


def generate_sales(count: int, rng: random.Random) -> list[dict]:
    """Generate sales with references to existing stores."""
    sales = []

    reference_date = datetime(2026, 12, 3, tzinfo=timezone.utc)
    start_date = reference_date - timedelta(days=90)

    for number in range(1, count + 1):
        store = rng.choice(STORES)
        timezone_info = ZoneInfo(store["timezone"])

        random_seconds = rng.randint(0, 90 * 24 * 60 * 60)
        sold_at = (start_date + timedelta(seconds=random_seconds)).astimezone(
            timezone_info
        )

        sales.append(
            {
                "store_code": store["store_code"],
                "external_sale_id": f"SALE_{number:06d}",
                "source_system": "POS",
                "sold_at": sold_at.isoformat(),
                "currency": "EUR",
            }
        )

    return sales


def generate_sale_items(
    sales: list[dict],
    rng: random.Random,
) -> list[dict]:
    """Generate sale items referencing existing sales and products."""
    sale_items = []

    product_skus = [product[0] for product in PRODUCTS]
    product_prices = {
        product[0]: product[3]
        for product in PRODUCTS
    }

    for sale in sales:
        item_count = rng.randint(1, 5)

        selected_products = rng.sample(
            product_skus,
            k=item_count,
        )

        for line_number, sku in enumerate(selected_products, start=1):
            quantity = rng.randint(1, 5)
            unit_price = product_prices[sku]

            total_price = quantity * unit_price

            discount = (
                round(total_price * rng.uniform(0, 0.15), 2)
                if rng.random() < 0.25
                else 0
            )

            sale_items.append(
                {
                    "store_code": sale["store_code"],
                    "source_system": sale["source_system"],
                    "external_sale_id": sale["external_sale_id"],
                    "sku": sku,
                    "line_number": line_number,
                    "quantity": f"{quantity:.3f}",
                    "unit_price": f"{unit_price:.2f}",
                    "discount_amount": f"{discount:.2f}",
                }
            )

    return sale_items


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate synthetic retail sales data."
    )
    parser.add_argument(
        "--sales-count",
        type=int,
        default=500,
        help="Number of sales to generate (default: 500).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible data (default: 42).",
    )

    args = parser.parse_args()

    if args.sales_count <= 0:
        parser.error("--sales-count must be greater than zero")

    rng = random.Random(args.seed)

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    stores = generate_stores()
    products = generate_products()
    sales = generate_sales(args.sales_count, rng)
    sale_items = generate_sale_items(sales, rng)

    write_csv(
        RAW_DATA_DIR / "stores.csv",
        ["store_code", "name", "city", "country", "timezone"],
        stores,
    )

    write_csv(
        RAW_DATA_DIR / "products.csv",
        ["sku", "name", "category", "is_active"],
        products,
    )

    write_csv(
        RAW_DATA_DIR / "sales.csv",
        [
            "store_code",
            "external_sale_id",
            "source_system",
            "sold_at",
            "currency",
        ],
        sales,
    )

    write_csv(
        RAW_DATA_DIR / "sale_items.csv",
        [
            "store_code",
            "source_system",
            "external_sale_id",
            "sku",
            "line_number",
            "quantity",
            "unit_price",
            "discount_amount",
        ],
        sale_items,
    )

    print("Data generation completed successfully!")
    print(f"Output directory: {RAW_DATA_DIR}")
    print(f"Stores: {len(stores)}")
    print(f"Products: {len(products)}")
    print(f"Sales: {len(sales)}")
    print(f"Sale items: {len(sale_items)}")


if __name__ == "__main__":
    main()
