import pandas as pd


def validate_raw_data(data: dict[str, pd.DataFrame]) -> None:
    """Validate source data and raise ValueError with actionable details."""
    errors = []

    stores = data["stores"]
    products = data["products"]
    sales = data["sales"]
    items = data["sale_items"]

    # Required values
    for table_name, df in data.items():
        if df.empty:
            errors.append(f"{table_name}: file contains no data rows")

        null_columns = df.columns[df.isna().any()].tolist()
        if null_columns:
            errors.append(
                f"{table_name}: null values in columns "
                f"{', '.join(null_columns)}"
            )

    # Business keys
    if stores["store_code"].duplicated().any():
        errors.append("stores: store_code must be unique")

    if products["sku"].duplicated().any():
        errors.append("products: sku must be unique")

    sale_key = ["store_code", "source_system", "external_sale_id"]
    if sales.duplicated(subset=sale_key).any():
        errors.append(
            "sales: duplicate store_code/source_system/external_sale_id"
        )

    item_key = [
        "store_code", "source_system", "external_sale_id", "line_number"
    ]
    if items.duplicated(subset=item_key).any():
        errors.append("sale_items: duplicate sale key and line_number")

    # Foreign key checks
    known_stores = set(stores["store_code"])
    known_products = set(products["sku"])

    unknown_sales_stores = set(sales["store_code"]) - known_stores
    if unknown_sales_stores:
        errors.append("sales: references unknown store_code")

    unknown_item_stores = set(items["store_code"]) - known_stores
    if unknown_item_stores:
        errors.append("sale_items: references unknown store_code")

    unknown_products = set(items["sku"]) - known_products
    if unknown_products:
        errors.append("sale_items: references unknown sku")

    sales_keys = set(map(tuple, sales[sale_key].itertuples(index=False, name=None)))
    item_sales_keys = set(
        map(tuple, items[sale_key].itertuples(index=False, name=None))
    )
    if item_sales_keys - sales_keys:
        errors.append("sale_items: references sales that do not exist")

    # Numeric and domain checks
    quantity = pd.to_numeric(items["quantity"], errors="coerce")
    price = pd.to_numeric(items["unit_price"], errors="coerce")
    discount = pd.to_numeric(items["discount_amount"], errors="coerce")
    line_total = quantity * price

    if quantity.isna().any() or (quantity <= 0).any():
        errors.append("sale_items: quantity must be numeric and positive")

    if price.isna().any() or (price < 0).any():
        errors.append("sale_items: unit_price must be numeric and non-negative")

    if discount.isna().any() or (discount < 0).any():
        errors.append(
            "sale_items: discount_amount must be numeric and non-negative"
        )

    if (discount > line_total).any():
        errors.append(
            "sale_items: discount_amount cannot exceed quantity * unit_price"
        )

    line_number = pd.to_numeric(items["line_number"], errors="coerce")
    if line_number.isna().any() or (line_number <= 0).any():
        errors.append("sale_items: line_number must be a positive integer")
    elif (line_number % 1 != 0).any():
        errors.append("sale_items: line_number must be an integer")

    # Dates and currency
    parsed_dates = pd.to_datetime(sales["sold_at"], errors="coerce", utc=True)
    if parsed_dates.isna().any():
        errors.append("sales: sold_at contains invalid timestamps")

    currency = sales["currency"].astype(str)
    if not currency.str.fullmatch(r"[A-Za-z]{3}").all():
        errors.append("sales: currency must contain 3 letters")

    if errors:
        raise ValueError("Data validation failed:\n- " + "\n- ".join(errors))
