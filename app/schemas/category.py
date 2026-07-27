from pydantic import BaseModel

from app.schemas.common import ORMModel


class CategoryCreate(BaseModel):
    name: str
    description: str | None = None


class CategoryUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class CategoryRead(ORMModel):
    id: int
    name: str
    description: str | None