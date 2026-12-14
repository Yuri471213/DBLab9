from sqlalchemy import event, func, select
from sqlalchemy.orm import selectinload

from db import SessionLocal, engine
from models import Customer, Order, OrderItem

# 4a. Для кожного клієнта кількість замовлень і загальна сума
with SessionLocal() as session:
    stmt = (
        select(
            Customer.full_name,
            func.count(func.distinct(Order.id)).label("orders_count"),
            func.coalesce(func.sum(OrderItem.qty * OrderItem.unit_price), 0).label("total_sum"),
        )
        .outerjoin(Order, Customer.id == Order.customer_id)
        .outerjoin(OrderItem, Order.id == OrderItem.order_id)
        .group_by(Customer.id, Customer.full_name)
        .order_by(Customer.id)
    )
    totals = session.execute(stmt).all()
print("\n=== 4a. Totals ===")
print(totals)

# Лічильник SQL-запитів на рівні engine
select_count = 0


def count_selects(conn, cursor, statement, parameters, context, executemany):
    global select_count
    if statement.lstrip().upper().startswith("SELECT"):
        select_count += 1


event.listen(engine, "before_cursor_execute", count_selects)

# 4b. Проблема N+1 (lazy loading)
print("\n=== 4b. Lazy loading (N+1) ===")
select_count = 0
with SessionLocal() as session:
    lazy_res = []
    for c in session.scalars(select(Customer).order_by(Customer.id)):
        lazy_res.append((c.full_name, len(c.orders)))
print(f"lazy -> {select_count} SELECT:", lazy_res)

# 4b. Виправлення через selectinload
print("\n=== 4b. Fixed with selectinload ===")
select_count = 0
with SessionLocal() as session:
    stmt = select(Customer).options(selectinload(Customer.orders)).order_by(Customer.id)
    eager_res = []
    for c in session.scalars(stmt):
        eager_res.append((c.full_name, len(c.orders)))
print(f"selectinload -> {select_count} SELECT:", eager_res)