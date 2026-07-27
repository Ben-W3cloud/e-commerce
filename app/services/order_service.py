from collections import defaultdict
from decimal import Decimal

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import APIError
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.models.transaction import Transaction, TransactionStatus
from app.models.user import User
from app.schemas.order import CheckoutRequest


class OrderService:
    @staticmethod
    async def checkout(db: AsyncSession, user: User, payload: CheckoutRequest) -> Order:
        quantities: dict[int, int] = defaultdict(int)
        for item in payload.items:
            quantities[item.product_id] += item.quantity

        product_ids = list(quantities.keys())
        async with db.begin():
            result = await db.execute(
                select(Product).where(Product.id.in_(product_ids)).with_for_update()
            )
            products = {product.id: product for product in result.scalars().all()}
            if len(products) != len(product_ids):
                raise APIError("not_found", "One or more products not found", status.HTTP_404_NOT_FOUND)

            total = Decimal("0.00")
            for product_id, quantity in quantities.items():
                product = products[product_id]
                if product.stock_quantity < quantity:
                    raise APIError(
                        "insufficient_stock",
                        f"Insufficient stock for product {product.id}",
                        status.HTTP_409_CONFLICT,
                    )
                product.stock_quantity -= quantity
                total += product.price * quantity

            order = Order(user_id=user.id, total_amount=total)
            db.add(order)
            await db.flush()

            for product_id, quantity in quantities.items():
                product = products[product_id]
                db.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=product.price,
                    )
                )

            db.add(Transaction(order_id=order.id, status=TransactionStatus.PENDING))

        result = await db.execute(
            select(Order)
            .where(Order.id == order.id)
            .options(selectinload(Order.items), selectinload(Order.transaction))
        )
        created_order = result.scalar_one()
        return created_order

    @staticmethod
    async def list_orders_for_user(db: AsyncSession, user_id: int) -> list[Order]:
        result = await db.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items), selectinload(Order.transaction))
            .order_by(Order.id.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def cancel_order(db: AsyncSession, order_id: int, user_id: int) -> Order | None:
        result = await db.execute(
            select(Order)
            .where(Order.id == order_id, Order.user_id == user_id)
            .options(selectinload(Order.items))
        )
        order = result.scalar_one_or_none()
        if not order:
            return None

        if order.status != OrderStatus.PENDING:
            raise APIError(
                "invalid_operation",
                "Only pending orders can be cancelled",
                status.HTTP_400_BAD_REQUEST,
            )

        # Restore stock quantities
        for item in order.items:
            product_result = await db.execute(select(Product).where(Product.id == item.product_id))
            product = product_result.scalar_one_or_none()
            if product:
                product.stock_quantity += item.quantity

        # Update order status
        order.status = OrderStatus.CANCELLED

        # Update transaction status if exists
        if order.transaction:
            order.transaction.status = TransactionStatus.FAILED

        await db.commit()
        await db.refresh(order)
        return order
