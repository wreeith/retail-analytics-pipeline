import pandas as pd


def transform_data(data):
    """Normalize source data types before loading into PostgreSQL."""
    transformed = {name: df.copy() for name, df in data.items()}

    products = transformed["products"]
    products["is_active"] = (
        products["is_active"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map({"true": True, "1": True, "yes": True,
              "false": False, "0": False, "no": False})
    )

    if products["is_active"].isna().any():
        raise ValueError("products: invalid is_active values")

    sales = transformed["sales"]
    sales["sold_at"] = pd.to_datetime(
        sales["sold_at"], errors="raise", utc=True
    )
    sales["currency"] = sales["currency"].str.upper()

    items = transformed["sale_items"]
    items["line_number"] = pd.to_numeric(
        items["line_number"], errors="raise"
    ).astype(int)
    items["quantity"] = pd.to_numeric(
        items["quantity"], errors="raise"
    )
    items["unit_price"] = pd.to_numeric(
        items["unit_price"], errors="raise"
    )
    items["discount_amount"] = pd.to_numeric(
        items["discount_amount"], errors="raise"
    )

    return transformed
