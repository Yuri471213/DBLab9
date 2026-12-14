import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DEFAULT_URL = (
    "mssql+pyodbc://@localhost/Lab9"
    "?driver=ODBC+Driver+18+for+SQL+Server"
    "&Trusted_Connection=yes"
    "&TrustServerCertificate=yes"
)


DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_URL)

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)

if __name__ == "__main__":
    with engine.connect() as conn:
        print("Database:", conn.execute(text("SELECT DB_NAME()")).scalar())
        print("Version:", conn.execute(text("SELECT @@VERSION")).scalar())