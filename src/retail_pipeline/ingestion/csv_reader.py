from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "stores": {
        "store_code", "name", "city", "country", "timezone"
    },
    "products": {
        "sku", "name", "category", "is_active"
    },
    "sales": {
        "store_code", "external_sale_id", "source_system",
        "sold_at", "currency"
    },
    "sale_items": {
        "store_code", "source_system", "external_sale_id",
        "sku", "line_number", "quantity", "unit_price",
        "discount_amount"
    },
}


def load_raw_data(data_dir: str | Path) -> dict[str, pd.DataFrame]:
    """Read the four source CSV files from the raw data directory."""
    data_dir = Path(data_dir)

    data = {}
    for table_name, required_columns in REQUIRED_COLUMNS.items():
        file_path = data_dir / f"{table_name}.csv"

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Required source file not found: {file_path}"
            )

        df = pd.read_csv(file_path)

        missing_columns = required_columns - set(df.columns)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(
                f"{file_path.name} is missing required columns: {missing}"
            )

        data[table_name] = df

    return data
