from sqlalchemy import text

from src.database.connection import engine, Base
from src.database import models


def init_db():

    with engine.begin() as conn:
        conn.execute(
            text("CREATE EXTENSION IF NOT EXISTS vector")
        )

    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully")


if __name__ == "__main__":
    init_db()