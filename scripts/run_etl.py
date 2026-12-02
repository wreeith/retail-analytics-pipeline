from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from retail_pipeline.ingestion.csv_reader import load_raw_data
from retail_pipeline.validation.data_quality import validate_raw_data
from retail_pipeline.transformation import transform_data
from retail_pipeline.database.loader import load_data


def main():
    raw_dir = PROJECT_ROOT / "data" / "raw"

    print("Starting retail ETL pipeline...")
    data = load_raw_data(raw_dir)
    print("CSV ingestion completed.")

    validate_raw_data(data)
    print("Data validation passed.")

    transformed = transform_data(data)
    print("Transformation completed.")

    counts = load_data(transformed)
    print("Data loaded successfully:")
    for table, count in counts.items():
        print(f"  {table}: {count}")

    print("ETL pipeline completed successfully.")


if __name__ == "__main__":
    main()
