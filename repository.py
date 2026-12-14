from decimal import Decimal
from sqlalchemy import select
from db import SessionLocal
from models import Customer, Order, OrderItem, Product


def create_customer(full_name: str, email: str) -> int:
    with SessionLocal() as session, session.begin():
        customer = Customer(full_name=full_name, email=email)
        session.add(customer)
        session.flush()
        return customer.id


def get_customer_by_email(email: str) -> Customer | None:
    with SessionLocal() as session:
        stmt = select(Customer).where(Customer.email == email)
        return session.scalars(stmt).first()


def create_product(name: str, price: Decimal, stock: int) -> int:
    with SessionLocal() as session, session.begin():
        product = Product(name=name, price=price, stock=stock)
        session.add(product)
        session.flush()
        return product.id


def create_order(customer_id: int, items: list[tuple[int, int]]) -> int:
    with SessionLocal() as session, session.begin():
        order = Order(customer_id=customer_id)
        session.add(order)
        session.flush()
        for product_id, qty in items:
            product = session.get(Product, product_id)
            if product is None or product.stock < qty:
                raise ValueError(f"Insufficient stock for product {product_id}")
            product.stock -= qty
            order.items.append(
                OrderItem(product_id=product_id, qty=qty, unit_price=product.price)
            )
        return order.id


def update_price(product_id: int, new_price: Decimal) -> None:
    with SessionLocal() as session, session.begin():
        product = session.get(Product, product_id)
        if product is not None:
            product.price = new_price


def delete_order(order_id: int) -> None:
    with SessionLocal() as session, session.begin():
        order = session.get(Order, order_id)
        if order is not None:
            session.delete(order)