from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_admin
from app.database import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.services.category_service import CategoryService

router = APIRouter()


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    _: Category = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> Category:
    return await CategoryService.create_category(db, payload)


@router.get("", response_model=list[CategoryRead])
async def list_categories(db: AsyncSession = Depends(get_db)) -> list[Category]:
    return await CategoryService.list_categories(db)


@router.get("/{category_id}", response_model=CategoryRead)
async def get_category(category_id: int, db: AsyncSession = Depends(get_db)) -> Category:
    category = await CategoryService.get_category(db, category_id)
    if not category:
        from app.core.exceptions import APIError
        raise APIError(error="not_found", detail="Category not found", status_code=404)
    return category


@router.patch("/{category_id}", response_model=CategoryRead)
async def update_category(
    category_id: int,
    payload: CategoryUpdate,
    _: Category = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> Category:
    category = await CategoryService.update_category(db, category_id, payload)
    if not category:
        from app.core.exceptions import APIError
        raise APIError(error="not_found", detail="Category not found", status_code=404)
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    _: Category = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    success = await CategoryService.delete_category(db, category_id)
    if not success:
        from app.core.exceptions import APIError
        raise APIError(error="not_found", detail="Category not found", status_code=404)