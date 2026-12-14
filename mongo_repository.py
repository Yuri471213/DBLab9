import os
from pymongo import MongoClient
from pymongo.errors import WriteError

client = MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017"))
db = client["lab9"]
orders = db["orders"]


def get_order(order_number: str) -> dict | None:
    return orders.find_one({"order_number": order_number}, {"_id": 0})


def get_customer_orders(customer_id: int, date_from: str, date_to: str) -> list[dict]:
    cursor = orders.find(
        {
            "customer.id": customer_id,
            "order_date": {"$gte": date_from, "$lte": date_to},
        },
        {"_id": 0, "order_number": 1, "order_date": 1, "total_due": 1},
    ).sort("order_date", 1)
    return list(cursor)


def add_order_item(order_number: str, item: dict) -> bool:
    delta = round(item["qty"] * item["unit_price"], 4)
    result = orders.update_one(
        {"order_number": order_number},
        {"$push": {"items": item}, "$inc": {"total_due": delta}},
    )
    return result.modified_count == 1


def cancel_order(order_number: str) -> bool:
    result = orders.update_one(
        {"order_number": order_number},
        {"$set": {"status": "cancelled"}},
    )
    return result.modified_count == 1


def get_top_products(limit: int = 5) -> list[dict]:
    return list(orders.aggregate([
        {"$unwind": "$items"},
        {"$group": {"_id": "$items.product_id", "total_qty": {"$sum": "$items.qty"}}},
        {"$sort": {"total_qty": -1}},
        {"$limit": limit},
    ]))


if __name__ == "__main__":
    # 1. Пошук за номером
    o = get_order("SO43659")
    print("1. get_order('SO43659'):", o["order_number"], "| total_due:", o["total_due"])

    # 2. Замовлення клієнта за період
    cust_orders = get_customer_orders(29825, "2011-01-01", "2012-12-31")
    print("2. get_customer_orders(29825, 2011..2012):", len(cust_orders), "orders ->", cust_orders[:2])

    # 3. Додавання позиції ($push + перерахунок total_due)
    old_total = o["total_due"]
    add_order_item("SO43659", {"product_id": 999, "name": "Test Item", "qty": 2, "unit_price": 15.5})
    new_total = get_order("SO43659")["total_due"]
    print(f"3. add_order_item: old={old_total:.4f} -> new={new_total:.4f} (delta={new_total - old_total:.4f})")

    # 4. Скасування замовлення
    cancel_order("SO43659")
    print("4. cancel_order('SO43659') -> status:", get_order("SO43659").get("status"))

    # 5. Агрегація із завдання 14
    print("5. get_top_products(5):", get_top_products(5))

    # Опційно: додаємо валідатор $jsonSchema і перевіряємо відхилення неповного документа
    db.command({
        "collMod": "orders",
        "validator": {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["order_number", "order_date", "customer", "items", "total_due"],
                "properties": {
                    "order_number": {"bsonType": "string"},
                    "order_date": {"bsonType": "string"},
                    "customer": {"bsonType": "object"},
                    "items": {"bsonType": "array"},
                    "total_due": {"bsonType": ["double", "int", "decimal"]},
                },
            }
        },
    })

    try:
        orders.insert_one({"order_number": "INVALID_DOC"})
    except WriteError as e:
        print(f"6. $jsonSchema rejected invalid document -> code {e.code} ({e.details.get('errmsg')})")