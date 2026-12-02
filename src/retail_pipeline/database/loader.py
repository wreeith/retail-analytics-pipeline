from sqlalchemy import create_engine, text

from retail_pipeline.config import get_database_url


def load_data(data):
    """Load transformed data into PostgreSQL in a single transaction."""
    engine = create_engine(get_database_url())

    stores_sql = text("""
        INSERT INTO stores (store_code, name, city, country, timezone)
        VALUES (:store_code, :name, :city, :country, :timezone)
        ON CONFLICT (store_code) DO UPDATE SET
            name = EXCLUDED.name,
            city = EXCLUDED.city,
            country = EXCLUDED.country,
            timezone = EXCLUDED.timezone
    """)

    products_sql = text("""
        INSERT INTO products (sku, name, category, is_active)
        VALUES (:sku, :name, :category, :is_active)
        ON CONFLICT (sku) DO UPDATE SET
            name = EXCLUDED.name,
            category = EXCLUDED.category,
            is_active = EXCLUDED.is_active
    """)

    sales_sql = text("""
        INSERT INTO sales (
            store_id, external_sale_id, source_system, sold_at, currency
        )
        SELECT st.store_id, :external_sale_id, :source_system,
               :sold_at, :currency
        FROM stores st
        WHERE st.store_code = :store_code
        ON CONFLICT (store_id, source_system, external_sale_id)
        DO UPDATE SET
            sold_at = EXCLUDED.sold_at,
            currency = EXCLUDED.currency
    """)

    items_sql = text("""
        INSERT INTO sale_items (
            sale_id, product_id, line_number,
            quantity, unit_price, discount_amount
        )
        SELECT s.sale_id, p.product_id, :line_number,
               :quantity, :unit_price, :discount_amount
        FROM sales s
        JOIN stores st ON st.store_id = s.store_id
        JOIN products p ON p.sku = :sku
        WHERE st.store_code = :store_code
          AND s.source_system = :source_system
          AND s.external_sale_id = :external_sale_id
        ON CONFLICT (sale_id, line_number)
        DO UPDATE SET
            product_id = EXCLUDED.product_id,
            quantity = EXCLUDED.quantity,
            unit_price = EXCLUDED.unit_price,
            discount_amount = EXCLUDED.discount_amount
    """)

    try:
        with engine.begin() as connection:
            connection.execute(
                stores_sql, data["stores"].to_dict(orient="records")
            )
            connection.execute(
                products_sql, data["products"].to_dict(orient="records")
            )
            connection.execute(
                sales_sql, data["sales"].to_dict(orient="records")
            )
            connection.execute(
                items_sql, data["sale_items"].to_dict(orient="records")
            )

            counts = connection.execute(text("""
                SELECT
                    (SELECT COUNT(*) FROM stores),
                    (SELECT COUNT(*) FROM products),
                    (SELECT COUNT(*) FROM sales),
                    (SELECT COUNT(*) FROM sale_items)
            """)).one()

        return {
            "stores": counts[0],
            "products": counts[1],
            "sales": counts[2],
            "sale_items": counts[3],
        }
    finally:
        engine.dispose()
