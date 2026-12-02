from pathlib import Path
import shutil

import pytest

from retail_pipeline.ingestion.csv_reader import load_raw_data
from retail_pipeline.validation.data_quality import validate_raw_data


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def test_load_raw_data_reads_all_source_files():
    data = load_raw_data(RAW_DATA_DIR)

    assert set(data) == {"stores", "products", "sales", "sale_items"}
    assert len(data["stores"]) == 5
    assert len(data["products"]) == 30
    assert len(data["sales"]) == 500
    assert len(data["sale_items"]) == 1529


def test_generated_data_passes_validation():
    data = load_raw_data(RAW_DATA_DIR)

    validate_raw_data(data)


def test_missing_file_raises_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="stores.csv"):
        load_raw_data(tmp_path)


def test_missing_required_column_is_detected(tmp_path):
    for file_path in RAW_DATA_DIR.glob("*.csv"):
        shutil.copy(file_path, tmp_path / file_path.name)

    products_path = tmp_path / "products.csv"
    products = products_path.read_text()
    products_path.write_text(
        products.replace("sku,name,category,is_active", "sku,name,is_active", 1)
    )

    with pytest.raises(ValueError, match="category"):
        load_raw_data(tmp_path)
