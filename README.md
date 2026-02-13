# Orders Management API

Lightweight REST API for creating and managing orders built with FastAPI and SQLAlchemy.

**Project Summary**: This project implements basic order management with full CRUD, pagination, filtering, validation, and tests. It uses SQLite for persistence and provides a small test suite using pytest and FastAPI's TestClient.

**Key Features**
- **CRUD**: Create, read (single + list), update, and delete orders.
- **Pagination**: Paginated list endpoint with `page` and `limit` controls.
- **Filtering**: Filter orders by `status`, `min_amount`, `max_amount`, `start_date`, and `end_date`.
- **Validation**: Pydantic schemas validate input (lengths, positive amounts, enums, dates).
- **Tests**: pytest suite with in-memory SQLite fixtures and TestClient.

**Tech Stack**
- **Language**: Python
- **Framework**: FastAPI
- **ORM**: SQLAlchemy
- **Database**: SQLite (file-based `orders.db` in development, in-memory for tests)
- **Testing**: pytest, httpx (via TestClient)

**Requirements**
- Python 3.10+ (recommended; note compatibility issues may arise on Python 3.14 with some SQLAlchemy versions)
- See `requirements.txt` for pinned package versions

**Project Structure**
- **src/**: Application source code
	- `main.py` - FastAPI app, endpoints
	- `models.py` - SQLAlchemy models (Order, OrderStatus)
	- `schemas.py` - Pydantic request/response schemas
	- `database.py` - Engine, session and `get_db` dependency
	- `seed.py` - Helper script to seed sample data
- **tests/**: pytest test suite
  - `conftest.py` - Pytest configuration and shared fixtures (test_db, client, sample_order_data, cleanup)
  - `test_orders.py` - Test classes and test-specific fixtures (sample_orders)
- `requirements.txt` - Python dependencies
- `README.md` - Project documentation

**Installation**
1. Create and activate a virtual environment (Windows example):

```powershell
python -m venv .venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

**Seeding the Database (50 Sample Orders)**
1. Run the seed script which populates the local SQLite file `orders.db` with sample orders:

```bash
python seed.py
```

2. The script will create `orders.db` in the project root and insert 50 sample orders. You can also open `src/seed.py` to customize the seed data.

**Running the App**
1. Start the FastAPI app locally (development):

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

2. Open the interactive API docs at `http://127.0.0.1:8000/docs` (Swagger UI) or the alternative docs at `/redoc`.

**API Endpoints**

- **Create Order**: `POST /orders`
	- Request JSON:
		```json
		{
			"customer_name": "John Doe",
			"product_name": "Widget",
			"amount": 199.99,
			"status": "pending",
			"order_date": "2026-02-09"
		}
		```
	- Response: `201 Created` and the created order object with `id`, `created_at`, `updated_at`.

- **List Orders**: `GET /orders`
	- Query params: `page` (default 1), `limit` (default 10, max 100), `status`, `min_amount`, `max_amount`, `start_date`, `end_date`.
	- Response: paginated list with metadata `{ "items": [...], "total": X, "page": Y, "limit": Z }`.
	
	**Query Parameters:**
	- `page` (int, optional): Page number (default: 1, minimum: 1)
	- `limit` (int, optional): Number of items per page (default: 10, minimum: 1, maximum: 100)
	- `status` (string, optional): Filter by order status (`pending`, `processing`, `completed`, `cancelled`)
	- `min_amount` (float, optional): Filter orders with amount >= min_amount (minimum: 0)
	- `max_amount` (float, optional): Filter orders with amount <= max_amount (minimum: 0)
	- `start_date` (date, optional): Filter orders from this date (inclusive, format: YYYY-MM-DD)
	- `end_date` (date, optional): Filter orders until this date (inclusive, format: YYYY-MM-DD)
	
	**Response Format:**
	```json
	{
		"items": [
			{
				"id": 1,
				"customer_name": "John Doe",
				"product_name": "Widget",
				"amount": 199.99,
				"status": "pending",
				"order_date": "2026-02-09",
				"created_at": "2026-02-09T10:00:00",
				"updated_at": "2026-02-09T10:00:00"
			}
		],
		"total": 50,
		"page": 1,
		"limit": 10
	}
	```
	
	**Examples:**
	
	1. **Default Pagination** (page=1, limit=10):
	```bash
	GET /orders
	```
	Response:
	```json
	{
		"items": [...],  // First 10 orders
		"total": 50,
		"page": 1,
		"limit": 10
	}
	```
	
	2. **Custom Page and Limit**:
	```bash
	GET /orders?page=2&limit=5
	```
	Response:
	```json
	{
		"items": [...],  // Orders 6-10
		"total": 50,
		"page": 2,
		"limit": 5
	}
	```
	
	3. **Filter by Status**:
	```bash
	GET /orders?status=completed
	```
	Response:
	```json
	{
		"items": [
			{
				"id": 1,
				"customer_name": "Alice Johnson",
				"product_name": "Laptop",
				"amount": 1500.00,
				"status": "completed",
				"order_date": "2026-02-13",
				"created_at": "2026-02-13T10:00:00",
				"updated_at": "2026-02-13T10:00:00"
			}
		],
		"total": 15,  // Total completed orders
		"page": 1,
		"limit": 10
	}
	```
	
	4. **Filter by Amount Range**:
	```bash
	GET /orders?min_amount=100&max_amount=500
	```
	Response:
	```json
	{
		"items": [
			{
				"id": 3,
				"customer_name": "Charlie Brown",
				"product_name": "Keyboard",
				"amount": 150.00,
				"status": "processing",
				"order_date": "2026-02-12",
				"created_at": "2026-02-12T10:00:00",
				"updated_at": "2026-02-12T10:00:00"
			}
		],
		"total": 8,  // Orders with amount between 100 and 500
		"page": 1,
		"limit": 10
	}
	```
	
	5. **Filter by Date Range**:
	```bash
	GET /orders?start_date=2026-02-10&end_date=2026-02-13
	```
	Response:
	```json
	{
		"items": [
			{
				"id": 1,
				"customer_name": "Alice Johnson",
				"product_name": "Laptop",
				"amount": 1500.00,
				"status": "completed",
				"order_date": "2026-02-13",
				"created_at": "2026-02-13T10:00:00",
				"updated_at": "2026-02-13T10:00:00"
			}
		],
		"total": 12,  // Orders placed between Feb 10-13
		"page": 1,
		"limit": 10
	}
	```
	
	6. **Combined Filters** (status + amount + pagination):
	```bash
	GET /orders?status=completed&min_amount=300&page=1&limit=5
	```
	Response:
	```json
	{
		"items": [
			{
				"id": 1,
				"customer_name": "Alice Johnson",
				"product_name": "Laptop",
				"amount": 1500.00,
				"status": "completed",
				"order_date": "2026-02-13",
				"created_at": "2026-02-13T10:00:00",
				"updated_at": "2026-02-13T10:00:00"
			}
		],
		"total": 7,  // Completed orders with amount >= 300
		"page": 1,
		"limit": 5
	}
	```
	
	**Error Responses:**
	- `422 Unprocessable Entity`: Invalid query parameters (e.g., `page=0`, `limit=101`, `limit=0`)
	- `200 OK` with empty `items`: Valid request but no matching results

- **Get Order by ID**: `GET /orders/{id}`
	- Response: `200 OK` with single order, or `404 Not Found` if missing.

- **Update Order**: `PUT /orders/{id}`
	- Accepts partial update fields. Response: updated order.

- **Delete Order**: `DELETE /orders/{id}`
	- Response: `204 No Content` on success, `404` if missing.

- **Health Check**: `GET /health` returns `{ "status": "healthy" }`.

**Testing**

Tests use in-memory SQLite database with proper isolation via `conftest.py` fixtures:
- Each test gets a fresh database via the `test_db` fixture
- **conftest.py** provides: `test_db`, `client`, `sample_order_data`, and `cleanup` (session-scoped auto-cleanup)
- **test_orders.py** contains test classes and the `sample_orders` fixture for multi-order tests

1. Run tests locally:

```bash
pytest -v
```

2. Generate coverage report:

```bash
pytest --cov=src --cov-report=html
# Open htmlcov/index.html in browser
```

3. Run specific test class:

```bash
pytest tests/test_orders.py::TestCreateOrder -v
```

**Seeding Script Example**
See `seed.py` for how sample orders are generated (uses Faker for names/products). To run programmatically:

```python
from src import seed
seed.run(50)
```

**Development Tips**
- Use `uvicorn` with `--reload` during development.
- Use the interactive Swagger UI at `/docs` to test endpoints quickly.
- To inspect the SQLite DB, use `sqlite3 orders.db` or a GUI like DB Browser for SQLite.

**GitHub Copilot Note**
This project was developed with assistance from GitHub Copilot (GPT-based pair programmer). Copilot helped by suggesting endpoint implementations, Pydantic schemas, and test patterns, which were reviewed and adjusted to meet project requirements.

If you want me to add more examples, CI configuration, or a Dockerfile, tell me which one and I will scaffold it.

