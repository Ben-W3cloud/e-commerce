from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductRead
from app.services.product_service import ProductService

router = APIRouter()


@router.get("", response_model=list[ProductRead])
async def list_products(
    q: str | None = Query(default=None),
    min_price: Decimal | None = Query(default=None),
    max_price: Decimal | None = Query(default=None),
    owner_id: int | None = Query(default=None),
    in_stock: bool | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[Product]:
    return await ProductService.list_products(
        db=db,
        q=q,
        min_price=min_price,
        max_price=max_price,
        owner_id=owner_id,
        in_stock=in_stock,
        limit=limit,
        offset=offset,
    )


@router.get("/my-products", response_model=list[ProductRead])
async def my_products(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Product]:
    return await ProductService.list_products_for_owner(db, current_user.id, limit=limit, offset=offset)


@router.get("/low-stock", response_model=list[ProductRead])
async def low_stock_products(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Product]:
    return await ProductService.get_low_stock_products(db, limit=limit, offset=offset)
