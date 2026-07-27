from decimal import Decimal

from fastapi import status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import APIError
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    @staticmethod
    async def list_products(
        db: AsyncSession,
        q: str | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
        owner_id: int | None = None,
        in_stock: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Product]:
        stmt = select(Product)
        if q:
            search = f"%{q.strip()}%"
            stmt = stmt.where(or_(Product.name.ilike(search), Product.description.ilike(search)))
        if min_price is not None:
            stmt = stmt.where(Product.price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Product.price <= max_price)
        if owner_id is not None:
            stmt = stmt.where(Product.owner_id == owner_id)
        if in_stock is True:
            stmt = stmt.where(Product.stock_quantity > 0)
        if in_stock is False:
            stmt = stmt.where(Product.stock_quantity <= 0)

        stmt = stmt.order_by(Product.id.desc()).limit(limit).offset(offset)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def list_products_for_owner(db: AsyncSession, user_id: int, limit: int = 20, offset: int = 0) -> list[Product]:
        stmt = (
            select(Product)
            .where(Product.owner_id == user_id)
            .order_by(Product.id.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def create_product(db: AsyncSession, payload: ProductCreate) -> Product:
        product = Product(**payload.model_dump())
        db.add(product)
        await db.commit()
        await db.refresh(product)
        return product

    @staticmethod
    async def update_product(db: AsyncSession, product_id: int, payload: ProductUpdate) -> Product:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise APIError("not_found", "Product not found", status.HTTP_404_NOT_FOUND)

        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(product, field, value)

        await db.commit()
        await db.refresh(product)
        return product

    @staticmethod
    async def delete_product(db: AsyncSession, product_id: int) -> None:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise APIError("not_found", "Product not found", status.HTTP_404_NOT_FOUND)
        await db.delete(product)
        await db.commit()

    @staticmethod
    async def get_low_stock_products(db: AsyncSession, limit: int = 20, offset: int = 0) -> list[Product]:
        stmt = (
            select(Product)
            .where(Product.stock_quantity <= Product.low_stock_threshold)
            .order_by(Product.stock_quantity.asc())
            .limit(limit)
            .offset(offset)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())
