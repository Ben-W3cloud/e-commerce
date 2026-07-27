import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.security import hash_password
from app.database import get_db
from app.main import app
from app.models.base import Base
from app.models.category import Category
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.transaction import Transaction, TransactionStatus
from app.models.user import User, UserRole


# Use SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an event loop for the entire test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Drop all tables after tests
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a new database session for each test."""
    async_session = sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Start a transaction
        await session.begin()
        
        yield session
        
        # Rollback the transaction after test
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[TestClient, None]:
    """Create a test client with overridden database dependency."""
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        email="test@example.com",
        hashed_password=hash_password("test1"),
        role=UserRole.USER,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def admin_user(db_session: AsyncSession) -> User:
    """Create an admin test user."""
    user = User(
        email="admin@example.com",
        hashed_password=hash_password("admin1"),
        role=UserRole.ADMIN,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_category(db_session: AsyncSession) -> Category:
    """Create a test category."""
    # Check if category already exists to avoid unique constraint violation
    result = await db_session.execute(select(Category).where(Category.name == "Electronics"))
    existing = result.scalar_one_or_none()
    if existing:
        return existing
    
    category = Category(
        name="Electronics",
        description="Electronic devices and gadgets",
    )
    db_session.add(category)
    await db_session.commit()
    await db_session.refresh(category)
    return category


@pytest_asyncio.fixture
async def test_product(db_session: AsyncSession, test_category: Category, test_user: User) -> Product:
    """Create a test product."""
    product = Product(
        name="Test Product",
        description="A test product",
        price=99.99,
        stock_quantity=10,
        low_stock_threshold=5,
        owner_id=test_user.id,
        category_id=test_category.id,
    )
    db_session.add(product)
    await db_session.commit()
    await db_session.refresh(product)
    return product


@pytest_asyncio.fixture
async def test_order(db_session: AsyncSession, test_user: User, test_product: Product) -> Order:
    """Create a test order."""
    order = Order(
        user_id=test_user.id,
        total_amount=99.99,
    )
    db_session.add(order)
    await db_session.flush()
    
    # Add order item
    order_item = OrderItem(
        order_id=order.id,
        product_id=test_product.id,
        quantity=1,
        unit_price=99.99,
    )
    db_session.add(order_item)
    
    # Add transaction
    transaction = Transaction(
        order_id=order.id,
        status=TransactionStatus.PENDING,
    )
    db_session.add(transaction)
    
    await db_session.commit()
    await db_session.refresh(order)
    return order


def get_auth_header(user: User) -> dict[str, str]:
    """Helper to get authorization header for a user."""
    from app.core.security import create_access_token
    token = create_access_token(subject=str(user.id))
    return {"Authorization": f"Bearer {token}"}