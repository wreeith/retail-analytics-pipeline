import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()


def get_database_url():
    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "retail_user"),
        password=os.getenv("DB_PASSWORD", "retail_password"),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        database=os.getenv("DB_NAME", "retail_analytics"),
    )
