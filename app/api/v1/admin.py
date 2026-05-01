from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_admin
from app.database import get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter()


@router.post("/products", response_model=ProductRead, status_code=201)
async def create_product(
    payload: ProductCreate,
    _: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> Product:
    return await ProductService.create_product(db, payload)


@router.patch("/products/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    _: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> Product:
    return await ProductService.update_product(db, product_id, payload)


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    _: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    await ProductService.delete_product(db, product_id)
