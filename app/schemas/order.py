from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.order import OrderStatus
from app.models.transaction import TransactionStatus
from app.schemas.common import ORMModel


class CheckoutItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class CheckoutRequest(BaseModel):
    items: list[CheckoutItem] = Field(min_length=1)


class OrderItemRead(ORMModel):
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal


class OrderRead(ORMModel):
    id: int
    user_id: int
    total_amount: Decimal
    status: OrderStatus
    items: list[OrderItemRead]
    transaction_status: TransactionStatus
