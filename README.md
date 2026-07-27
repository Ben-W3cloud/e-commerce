# E-Commerce API

A modern, async FastAPI-based e-commerce backend with PostgreSQL, JWT authentication, and clean layered architecture.

## Features

- **User Authentication & Authorization**
  - JWT-based authentication with role-based access (Admin/User)
  - Email verification
  - Password reset functionality

- **Product Management**
  - Product catalog with search and filtering
  - Product categories
  - Admin-only product CRUD operations
  - Stock management with low stock alerts

- **Order Management**
  - Shopping cart checkout
  - Order history
  - Order cancellation with stock restoration
  - Transaction tracking

- **Inventory Management**
  - Real-time stock tracking
  - Stock validation during checkout
  - Automatic stock deduction/restoration

## Tech Stack

- **Framework**: FastAPI 0.115+
- **Database**: PostgreSQL with asyncpg
- **ORM**: SQLAlchemy 2.0+ (async)
- **Authentication**: JWT (python-jose) + bcrypt (passlib)
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Testing**: pytest + pytest-asyncio

## Prerequisites

- Python 3.9 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Ben-W3cloud/e-commerce.git
cd e-commerce
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables

Create a `.env` file in the root directory:

```env
# Application
APP_NAME=ECommerce API
APP_ENV=development
DEBUG=True

# Security (Generate a secure random key!)
SECRET_KEY=your-secret-key-here-generate-with-openssl-rand-hex-32
ACCESS_TOKEN_EXPIRE_MINUTES=60
ALGORITHM=HS256

# Database
DATABASE_URL=postgresql+asyncpg://username:password@localhost/ecommerce_db
```

**Generate a secret key:**
```bash
# Windows (PowerShell)
[System.Guid]::NewGuid().ToString("N")

# Mac/Linux
openssl rand -hex 32
```

### 5. Create PostgreSQL Database

```bash
# Login to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE ecommerce_db;

# (Optional) Create user
CREATE USER ecommerce_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ecommerce_db TO ecommerce_user;
\q
```

### 6. Run Database Migrations

```bash
# Generate initial migration (if needed)
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### 7. Start the Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## API Documentation

Once the server is running, access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API Endpoints

### Public Endpoints
- `POST /api/v1/users/signup` - Register new user
- `POST /api/v1/users/login` - Login and get JWT token
- `POST /api/v1/users/verify-email` - Verify email address
- `POST /api/v1/users/resend-verification` - Resend verification email
- `POST /api/v1/users/forgot-password` - Request password reset
- `POST /api/v1/users/reset-password` - Reset password with token
- `GET /health` - Health check

### Authenticated Endpoints
- `GET /api/v1/users/me` - Get current user profile
- `GET /api/v1/products` - List all products (with filters)
- `GET /api/v1/products/my-products` - List current user's products
- `POST /api/v1/orders/checkout` - Create order from cart
- `GET /api/v1/orders/me` - Get current user's orders
- `POST /api/v1/orders/{order_id}/cancel` - Cancel an order

### Admin-Only Endpoints
- `POST /api/v1/admin/products` - Create product
- `PATCH /api/v1/admin/products/{id}` - Update product
- `DELETE /api/v1/admin/products/{id}` - Delete product
- `POST /api/v1/admin/categories` - Create category
- `PATCH /api/v1/admin/categories/{id}` - Update category
- `DELETE /api/v1/admin/categories/{id}` - Delete category

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

## Project Structure

```
e-commerce/
├── alembic/              # Database migrations
├── app/
│   ├── api/
│   │   └── v1/          # API version 1 routes
│   │       ├── admin.py
│   │       ├── categories.py
│   │       ├── orders.py
│   │       ├── products.py
│   │       └── users.py
│   ├── core/            # Core utilities
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── exceptions.py
│   │   └── security.py
│   ├── models/          # SQLAlchemy ORM models
│   │   ├── base.py
│   │   ├── category.py
│   │   ├── order.py
│   │   ├── product.py
│   │   ├── transaction.py
│   │   └── user.py
│   ├── schemas/         # Pydantic schemas
│   │   ├── auth.py
│   │   ├── category.py
│   │   ├── common.py
│   │   ├── order.py
│   │   ├── product.py
│   │   └── user.py
│   ├── services/        # Business logic
│   │   ├── auth_service.py
│   │   ├── category_service.py
│   │   ├── order_service.py
│   │   └── product_service.py
│   ├── database.py
│   └── main.py
├── tests/               # Test files
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_categories.py
│   ├── test_orders.py
│   └── test_products.py
├── .env                 # Environment variables (not in git)
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

## Development

### Running with Docker (Optional)

```bash
# Build image
docker build -t ecommerce-api .

# Run container
docker run -p 8000:8000 --env-file .env ecommerce-api
```

### Code Style

This project follows PEP 8 guidelines. Use a linter like `flake8` or `ruff`:

```bash
# Install ruff
pip install ruff

# Run linter
ruff check app/

# Auto-fix issues
ruff check app/ --fix
```

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Yes | - | JWT secret key (generate secure random string) |
| `DATABASE_URL` | Yes | - | PostgreSQL async connection string |
| `APP_NAME` | No | ECommerce API | Application name |
| `APP_ENV` | No | development | Environment (development/production) |
| `DEBUG` | No | True | Enable debug mode |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | 60 | JWT token expiration time |
| `ALGORITHM` | No | HS256 | JWT signing algorithm |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Notes

- Email verification and password reset use console logging for development (no external email service configured)
- This is a personal project - not production-ready without additional security hardening
- Payment provider integration is not included (transaction model exists for future integration)