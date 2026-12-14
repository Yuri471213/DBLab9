import os
from decimal import Decimal
from sqlalchemy import ForeignKey, Numeric, String, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

AW_URL = os.getenv(
    "AW_DATABASE_URL",
    "mssql+pyodbc://@localhost/AdventureWorks2025"
    "?driver=ODBC+Driver+18+for+SQL+Server"
    "&Trusted_Connection=yes"
    "&TrustServerCertificate=yes",
)

aw_engine = create_engine(AW_URL)


class AWBase(DeclarativeBase):
    pass


class ProductSubcategory(AWBase):
    __tablename__ = "ProductSubcategory"
    __table_args__ = {"schema": "Production"}

    ProductSubcategoryID: Mapped[int] = mapped_column(primary_key=True)
    Name: Mapped[str] = mapped_column(String(50))


class AWProduct(AWBase):
    __tablename__ = "Product"
    __table_args__ = {"schema": "Production"}

    ProductID: Mapped[int] = mapped_column(primary_key=True)
    Name: Mapped[str] = mapped_column(String(50))
    ListPrice: Mapped[Decimal] = mapped_column(Numeric(19, 4))
    ProductSubcategoryID: Mapped[int | None] = mapped_column(
        ForeignKey("Production.ProductSubcategory.ProductSubcategoryID")
    )
    subcategory: Mapped[ProductSubcategory | None] = relationship()


# 5a. Топ-10 найдорожчих товарів через ORM
with Session(aw_engine) as session:
    stmt = (
        select(AWProduct.Name, ProductSubcategory.Name, AWProduct.ListPrice)
        .join(ProductSubcategory, AWProduct.ProductSubcategoryID == ProductSubcategory.ProductSubcategoryID)
        .where(AWProduct.ListPrice >= 500)
        .order_by(AWProduct.ListPrice.desc(), AWProduct.ProductID.asc())
        .limit(10)
    )
    orm_rows = session.execute(stmt).all()

# 5b. Той самий запит через text() з параметром :min_price
safe_sql = text("""
    SELECT TOP 10 p.Name, s.Name AS SubcategoryName, p.ListPrice
    FROM Production.Product AS p
    JOIN Production.ProductSubcategory AS s
      ON p.ProductSubcategoryID = s.ProductSubcategoryID
    WHERE p.ListPrice >= :min_price
    ORDER BY p.ListPrice DESC, p.ProductID ASC
""")

with aw_engine.connect() as conn:
    sql_rows = conn.execute(safe_sql, {"min_price": 500}).all()

print("ORM and SQL match:", orm_rows == sql_rows)
for name, subcat, price in orm_rows:
    print(f"{name} | {subcat} | {price:.4f}")

# Демонстрація небезпеки f-рядка (SQL-ін'єкція)
user_input = "999999 OR 1=1"
print("\n--- SQL injection demo ---")
unsafe_sql = (
    "SELECT TOP 3 p.Name, p.ListPrice FROM Production.Product p "
    f"WHERE p.ListPrice >= {user_input}"
)
with aw_engine.connect() as conn:
    injected = conn.execute(text(unsafe_sql)).all()
    print("Unsafe f-string (bypassed price>=999999!):", len(injected), "rows ->", injected[0])

    try:
        conn.execute(safe_sql, {"min_price": user_input}).all()
    except Exception as e:
        print("Safe :min_price parameter blocked injection:", type(e).__name__)