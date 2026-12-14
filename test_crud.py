from decimal import Decimal
from sqlalchemy import func, select
from db import SessionLocal
from models import Order, OrderItem, Product
from repository import (
    create_customer,
    create_order,
    create_product,
    delete_order,
    get_customer_by_email,
    update_price,
)

# 1. Створюємо 3 клієнтів
c1 = create_customer("Yurii Shuplat", "yurii@example.com")
c2 = create_customer("Olena Bondar", "olena@example.com")
c3 = create_customer("Maksym Kovalenko", "maksym@example.com")

found = get_customer_by_email("andrii@example.com")
print("Found by email:", found.id, found.full_name)

# 2. Створюємо 5 товарів (залишок по 20 шт.)
p1 = create_product("Sport-100 Helmet", Decimal("35.00"), 20)
p2 = create_product("Road Frame", Decimal("485.00"), 20)
p3 = create_product("Cycling Gloves", Decimal("25.00"), 20)
p4 = create_product("Air Pump", Decimal("40.00"), 20)
p5 = create_product("Bike Chain", Decimal("30.00"), 20)

# 3. Створюємо 2 замовлення
o1 = create_order(c1, [(p1, 1), (p2, 1)])               # сума 520.00
o2 = create_order(c2, [(p2, 1), (p3, 3), (p4, 1)])

# 4. Змінюємо ціну шолома з 35.00 до 39.00
update_price(p1, Decimal("39.00"))

with SessionLocal() as session:
    hist_price = session.scalar(
        select(OrderItem.unit_price).where(
            OrderItem.order_id == o1, OrderItem.product_id == p1
        )
    )
    new_price = session.get(Product, p1).price
print(f"Two orders: {o1} {o2} | Historical price: {hist_price} | New price: {new_price}")

# 5. Видаляємо друге замовлення (позиції видаляться каскадно)
delete_order(o2)

# 6. Спроба створити замовлення на 500 шт. товару 5 -> очікуємо відкат
try:
    create_order(c3, [(p1, 1), (p5, 500)])
except ValueError as e:
    print("Rollback:", e)

# 7. Перевіряємо, що нічого із 3-го замовлення не збереглося
with SessionLocal() as session:
    orders_cnt = session.scalar(select(func.count(Order.id)))
    items_cnt = session.scalar(select(func.count(OrderItem.order_id)))
    stocks = tuple(session.scalars(select(Product.stock).order_by(Product.id)).all())

print("Unchanged orders, lines, stock:", (orders_cnt, items_cnt, stocks))