import os
from collections import defaultdict
from pymongo import MongoClient
from sqlalchemy import create_engine, text

AW_URL = os.getenv(
    "AW_DATABASE_URL",
    "mssql+pyodbc://@localhost/AdventureWorks2025"
    "?driver=ODBC+Driver+18+for+SQL+Server"
    "&Trusted_Connection=yes"
    "&TrustServerCertificate=yes",
)
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

aw_engine = create_engine(AW_URL)
client = MongoClient(MONGO_URL)
db = client["lab9"]
orders_col = db["orders"]

# --- Завдання 13: імпорт замовлень з SQL Server у MongoDB ---
headers_sql = text("""
    SELECT
        h.SalesOrderID,
        h.SalesOrderNumber,
        CONVERT(varchar(10), h.OrderDate, 23) AS OrderDate,
        h.CustomerID,
        COALESCE(NULLIF(LTRIM(RTRIM(ISNULL(p.FirstName, '') + ' ' + ISNULL(p.LastName, ''))), ''),
                 'Customer #' + CAST(h.CustomerID AS varchar(20))) AS CustomerName,
        COALESCE(t.Name, 'N/A') AS TerritoryName,
        CAST(h.TotalDue AS float) AS TotalDue
    FROM Sales.SalesOrderHeader AS h
    JOIN Sales.Customer AS c ON h.CustomerID = c.CustomerID
    LEFT JOIN Person.Person AS p ON c.PersonID = p.BusinessEntityID
    LEFT JOIN Sales.SalesTerritory AS t ON h.TerritoryID = t.TerritoryID
""")

details_sql = text("""
    SELECT
        d.SalesOrderID,
        d.ProductID,
        pr.Name AS ProductName,
        d.OrderQty,
        CAST(d.UnitPrice AS float) AS UnitPrice
    FROM Sales.SalesOrderDetail AS d
    JOIN Production.Product AS pr ON d.ProductID = pr.ProductID
""")

with aw_engine.connect() as conn:
    headers = conn.execute(headers_sql).mappings().all()
    details = conn.execute(details_sql).mappings().all()

items_by_order = defaultdict(list)
for d in details:
    items_by_order[d["SalesOrderID"]].append({
        "product_id": int(d["ProductID"]),
        "name": d["ProductName"],
        "qty": int(d["OrderQty"]),
        "unit_price": float(d["UnitPrice"]),
    })

docs = []
for h in headers:
    docs.append({
        "order_number": h["SalesOrderNumber"],
        "order_date": h["OrderDate"],
        "customer": {
            "id": int(h["CustomerID"]),
            "name": h["CustomerName"],
            "territory": h["TerritoryName"],
        },
        "items": items_by_order[h["SalesOrderID"]],
        "total_due": round(float(h["TotalDue"]), 4),
    })

orders_col.drop()
orders_col.insert_many(docs)

sample = orders_col.find_one({"order_number": "SO43659"}, {"_id": 0})
print(f"13 SQL orders = {len(headers)} | MongoDB documents = {orders_col.count_documents({})}")
print(f"   SQL detail rows = {len(details)} (embedded into items arrays)")
print(f"   Sample SO43659: {sample['customer']} | items={len(sample['items'])} | total_due={sample['total_due']}")

# --- Завдання 14a: Aggregation pipelines + звірка із SQL ---
top10_mongo = list(orders_col.aggregate([
    {"$unwind": "$items"},
    {"$group": {"_id": "$items.product_id", "total_qty": {"$sum": "$items.qty"}}},
    {"$sort": {"total_qty": -1, "_id": 1}},
    {"$limit": 10},
]))
top10_mongo_tuples = [(r["_id"], r["total_qty"]) for r in top10_mongo]

with aw_engine.connect() as conn:
    top10_sql = conn.execute(text("""
        SELECT TOP 10 ProductID, SUM(OrderQty) AS total_qty
        FROM Sales.SalesOrderDetail
        GROUP BY ProductID
        ORDER BY total_qty DESC, ProductID ASC
    """)).all()
    top10_sql_tuples = [(int(r[0]), int(r[1])) for r in top10_sql]

    ty_sql = conn.execute(text("""
        SELECT t.Name, YEAR(h.OrderDate) AS yr, SUM(CAST(h.TotalDue AS float)) AS total
        FROM Sales.SalesOrderHeader h
        JOIN Sales.SalesTerritory t ON h.TerritoryID = t.TerritoryID
        GROUP BY t.Name, YEAR(h.OrderDate)
    """)).all()

ty_mongo = list(orders_col.aggregate([
    {
        "$group": {
            "_id": {
                "territory": "$customer.territory",
                "year": {"$substr": ["$order_date", 0, 4]},
            },
            "total": {"$sum": "$total_due"},
        }
    },
    {"$sort": {"_id.territory": 1, "_id.year": 1}},
]))

total_mongo = sum(r["total"] for r in ty_mongo)
total_sql = sum(float(r[2]) for r in ty_sql)

print("\n14a Top 10 matches SQL:", top10_mongo_tuples == top10_sql_tuples)
print("    Top 10:", top10_mongo_tuples)
print(f"    Territory/Year groups: Mongo={len(ty_mongo)} SQL={len(ty_sql)}")
print(f"    Total sales: Mongo={total_mongo:.4f} | SQL={total_sql:.4f}")

# --- Завдання 14b: explain("executionStats") до і після створення індексу ---
def extract_stage(plan: dict) -> str:
    stage = plan.get("stage", "")
    if stage in ("COLLSCAN", "IXSCAN"):
        return stage
    if "inputStage" in plan:
        return extract_stage(plan["inputStage"])
    return stage

def explain_query():
    exp = orders_col.find({"customer.id": 29825}).explain()
    stats = exp["executionStats"]
    stage = extract_stage(exp["queryPlanner"]["winningPlan"])
    return {
        "stage": stage,
        "totalDocsExamined": stats["totalDocsExamined"],
        "nReturned": stats["nReturned"],
        "executionTimeMillis": stats["executionTimeMillis"],
    }

before = explain_query()
orders_col.create_index([("customer.id", 1), ("order_date", 1)])
after = explain_query()

print("\n14b Explain BEFORE index:", before)
print("    Explain AFTER  index:", after)