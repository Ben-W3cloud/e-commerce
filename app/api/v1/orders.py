from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.order import Order
from app.models.user import User
from app.schemas.order import CheckoutRequest, OrderRead
from app.services.order_service import OrderService

router = APIRouter()


def _to_order_read(order: Order) -> OrderRead:
    return OrderRead(
        id=order.id,
        user_id=order.user_id,
        total_amount=order.total_amount,
        items=order.items,
        transaction_status=order.transaction.status,
    )


@router.post("/checkout", response_model=OrderRead, status_code=201)
async def checkout(
    payload: CheckoutRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    order = await OrderService.checkout(db, current_user, payload)
    return _to_order_read(order)


@router.get("/me", response_model=list[OrderRead])
async def my_orders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[OrderRead]:
    orders = await OrderService.list_orders_for_user(db, current_user.id)
    return [_to_order_read(order) for order in orders]
