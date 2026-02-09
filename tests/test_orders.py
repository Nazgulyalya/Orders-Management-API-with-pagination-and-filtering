import pytest
from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from src.main import app, get_db
from src.database import Base
from src.models import Order, OrderStatus


# Create test database engine (module scope)
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def test_db():
    """Create a test database using SQLite in-memory"""
    Base.metadata.create_all(bind=test_engine)
    
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    db = TestingSessionLocal()
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_db):
    """Create a TestClient with the test database"""
    return TestClient(app)


@pytest.fixture
def sample_orders(test_db):
    """Create sample orders for testing"""
    orders = [
        Order(
            customer_name="Alice Johnson",
            product_name="Laptop",
            amount=1500.00,
            status=OrderStatus.COMPLETED,
            order_date=date.today(),
        ),
        Order(
            customer_name="Bob Smith",
            product_name="Mouse",
            amount=25.50,
            status=OrderStatus.PENDING,
            order_date=date.today(),
        ),
        Order(
            customer_name="Charlie Brown",
            product_name="Keyboard",
            amount=150.00,
            status=OrderStatus.PROCESSING,
            order_date=date.today() - timedelta(days=1),
        ),
        Order(
            customer_name="Diana Prince",
            product_name="Monitor",
            amount=400.00,
            status=OrderStatus.COMPLETED,
            order_date=date.today() - timedelta(days=2),
        ),
        Order(
            customer_name="Eve Wilson",
            product_name="USB Cable",
            amount=12.99,
            status=OrderStatus.CANCELLED,
            order_date=date.today() - timedelta(days=5),
        ),
        Order(
            customer_name="Frank Miller",
            product_name="Headphones",
            amount=200.00,
            status=OrderStatus.PENDING,
            order_date=date.today() - timedelta(days=10),
        ),
        Order(
            customer_name="Grace Lee",
            product_name="Webcam",
            amount=75.00,
            status=OrderStatus.PROCESSING,
            order_date=date.today() - timedelta(days=15),
        ),
        Order(
            customer_name="Henry Clark",
            product_name="Speaker",
            amount=300.00,
            status=OrderStatus.COMPLETED,
            order_date=date.today() - timedelta(days=20),
        ),
    ]
    test_db.add_all(orders)
    test_db.commit()
    return orders


class TestCreateOrder:
    """Tests for POST /orders endpoint"""

    def test_create_order_success(self, client):
        """Test successfully creating an order"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "Tablet",
            "amount": 500.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["customer_name"] == "John Doe"
        assert data["product_name"] == "Tablet"
        assert data["amount"] == 500.00
        assert data["status"] == "pending"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_order_with_completed_status(self, client):
        """Test creating order with different statuses"""
        for status in ["pending", "processing", "completed", "cancelled"]:
            order_data = {
                "customer_name": f"Customer {status}",
                "product_name": "Product",
                "amount": 100.00,
                "status": status,
                "order_date": str(date.today()),
            }
            response = client.post("/orders", json=order_data)
            assert response.status_code == 201
            assert response.json()["status"] == status

    def test_create_order_negative_amount(self, client):
        """Test validation error for negative amount"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "Tablet",
            "amount": -100.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_zero_amount(self, client):
        """Test validation error for zero amount"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "Tablet",
            "amount": 0,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_missing_customer_name(self, client):
        """Test validation error for missing customer name"""
        order_data = {
            "product_name": "Tablet",
            "amount": 500.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_missing_product_name(self, client):
        """Test validation error for missing product name"""
        order_data = {
            "customer_name": "John Doe",
            "amount": 500.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_missing_amount(self, client):
        """Test validation error for missing amount"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "Tablet",
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_empty_customer_name(self, client):
        """Test validation error for empty customer name"""
        order_data = {
            "customer_name": "",
            "product_name": "Tablet",
            "amount": 500.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_empty_product_name(self, client):
        """Test validation error for empty product name"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "",
            "amount": 500.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422

    def test_create_order_default_status(self, client):
        """Test creating order with default status (should be pending)"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "Tablet",
            "amount": 500.00,
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 201
        assert response.json()["status"] == "pending"

    def test_create_order_large_amount(self, client):
        """Test creating order with large amount"""
        order_data = {
            "customer_name": "John Doe",
            "product_name": "Tablet",
            "amount": 999999.99,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 201
        assert response.json()["amount"] == 999999.99

    def test_create_order_long_names(self, client):
        """Test creating order with maximum length names"""
        order_data = {
            "customer_name": "A" * 255,
            "product_name": "B" * 255,
            "amount": 100.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 201

    def test_create_order_names_exceed_max_length(self, client):
        """Test validation error for names exceeding max length"""
        order_data = {
            "customer_name": "A" * 256,
            "product_name": "Product",
            "amount": 100.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        response = client.post("/orders", json=order_data)
        assert response.status_code == 422


class TestGetOrders:
    """Tests for GET /orders endpoint (list with pagination and filters)"""

    def test_get_orders_default_pagination(self, client, sample_orders):
        """Test getting orders with default pagination"""
        response = client.get("/orders")
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "limit" in data
        assert data["page"] == 1
        assert data["limit"] == 10
        assert data["total"] == len(sample_orders)
        assert len(data["items"]) == len(sample_orders)

    def test_get_orders_custom_page(self, client, sample_orders):
        """Test pagination with custom page"""
        response = client.get("/orders?page=1&limit=3")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3
        assert data["page"] == 1
        assert data["limit"] == 3

    def test_get_orders_second_page(self, client, sample_orders):
        """Test getting second page of results"""
        response = client.get("/orders?page=2&limit=3")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3
        assert data["page"] == 2

    def test_get_orders_last_page_partial(self, client, sample_orders):
        """Test last page with fewer items"""
        response = client.get("/orders?page=3&limit=3")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2  # 8 items total, 3 per page = last page has 2
        assert data["page"] == 3

    def test_get_orders_page_beyond_range(self, client, sample_orders):
        """Test pagination beyond available data"""
        response = client.get("/orders?page=100&limit=10")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 0
        assert data["page"] == 100

    def test_get_orders_invalid_page(self, client):
        """Test validation error for invalid page number"""
        response = client.get("/orders?page=0")
        assert response.status_code == 422

    def test_get_orders_invalid_limit(self, client):
        """Test validation error for invalid limit"""
        response = client.get("/orders?limit=0")
        assert response.status_code == 422

    def test_get_orders_limit_exceeds_max(self, client):
        """Test validation error for limit exceeding max"""
        response = client.get("/orders?limit=101")
        assert response.status_code == 422

    def test_get_orders_filter_by_status_pending(self, client, sample_orders):
        """Test filtering by status"""
        response = client.get("/orders?status=pending")
        
        assert response.status_code == 200
        data = response.json()
        assert all(order["status"] == "pending" for order in data["items"])
        assert data["total"] == 2  # Bob and Frank have pending status

    def test_get_orders_filter_by_status_completed(self, client, sample_orders):
        """Test filtering by completed status"""
        response = client.get("/orders?status=completed")
        
        assert response.status_code == 200
        data = response.json()
        assert all(order["status"] == "completed" for order in data["items"])
        assert data["total"] == 3

    def test_get_orders_filter_by_status_processing(self, client, sample_orders):
        """Test filtering by processing status"""
        response = client.get("/orders?status=processing")
        
        assert response.status_code == 200
        data = response.json()
        assert all(order["status"] == "processing" for order in data["items"])
        assert data["total"] == 2

    def test_get_orders_filter_by_status_cancelled(self, client, sample_orders):
        """Test filtering by cancelled status"""
        response = client.get("/orders?status=cancelled")
        
        assert response.status_code == 200
        data = response.json()
        assert all(order["status"] == "cancelled" for order in data["items"])
        assert data["total"] == 1

    def test_get_orders_filter_by_min_amount(self, client, sample_orders):
        """Test filtering by minimum amount"""
        response = client.get("/orders?min_amount=200")
        
        assert response.status_code == 200
        data = response.json()
        assert all(order["amount"] >= 200 for order in data["items"])

    def test_get_orders_filter_by_max_amount(self, client, sample_orders):
        """Test filtering by maximum amount"""
        response = client.get("/orders?max_amount=100")
        
        assert response.status_code == 200
        data = response.json()
        assert all(order["amount"] <= 100 for order in data["items"])

    def test_get_orders_filter_by_amount_range(self, client, sample_orders):
        """Test filtering by amount range"""
        response = client.get("/orders?min_amount=50&max_amount=200")
        
        assert response.status_code == 200
        data = response.json()
        assert all(50 <= order["amount"] <= 200 for order in data["items"])

    def test_get_orders_filter_by_start_date(self, client, sample_orders):
        """Test filtering by start date"""
        start_date = date.today() - timedelta(days=5)
        response = client.get(f"/orders?start_date={start_date}")
        
        assert response.status_code == 200
        data = response.json()
        from datetime import datetime
        for order in data["items"]:
            order_date = datetime.strptime(order["order_date"], "%Y-%m-%d").date()
            assert order_date >= start_date

    def test_get_orders_filter_by_end_date(self, client, sample_orders):
        """Test filtering by end date"""
        end_date = date.today() - timedelta(days=10)
        response = client.get(f"/orders?end_date={end_date}")
        
        assert response.status_code == 200
        data = response.json()
        from datetime import datetime
        for order in data["items"]:
            order_date = datetime.strptime(order["order_date"], "%Y-%m-%d").date()
            assert order_date <= end_date

    def test_get_orders_filter_by_date_range(self, client, sample_orders):
        """Test filtering by date range"""
        start_date = date.today() - timedelta(days=10)
        end_date = date.today() - timedelta(days=5)
        response = client.get(f"/orders?start_date={start_date}&end_date={end_date}")
        
        assert response.status_code == 200
        data = response.json()
        from datetime import datetime
        for order in data["items"]:
            order_date = datetime.strptime(order["order_date"], "%Y-%m-%d").date()
            assert start_date <= order_date <= end_date

    def test_get_orders_combined_filters(self, client, sample_orders):
        """Test combining multiple filters"""
        response = client.get("/orders?status=completed&min_amount=200")
        
        assert response.status_code == 200
        data = response.json()
        assert all(
            order["status"] == "completed" and order["amount"] >= 200
            for order in data["items"]
        )

    def test_get_orders_filter_no_results(self, client, sample_orders):
        """Test filter that returns no results"""
        response = client.get("/orders?status=pending&min_amount=1000")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 0
        assert data["total"] == 0

    def test_get_orders_empty_database(self, client):
        """Test getting orders from empty database"""
        response = client.get("/orders")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 0
        assert data["total"] == 0
        assert data["page"] == 1


class TestGetOrderById:
    """Tests for GET /orders/{id} endpoint"""

    def test_get_order_success(self, client, sample_orders):
        """Test successfully getting an order by ID"""
        order_id = sample_orders[0].id
        response = client.get(f"/orders/{order_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order_id
        assert data["customer_name"] == "Alice Johnson"
        assert data["product_name"] == "Laptop"

    def test_get_order_not_found(self, client):
        """Test 404 error for non-existent order"""
        response = client.get("/orders/999")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_get_order_negative_id(self, client):
        """Test getting order with negative ID"""
        response = client.get("/orders/-1")
        
        assert response.status_code == 404

    def test_get_order_zero_id(self, client):
        """Test getting order with zero ID"""
        response = client.get("/orders/0")
        
        assert response.status_code == 404

    def test_get_order_large_id(self, client):
        """Test getting order with very large ID"""
        response = client.get(f"/orders/{2**31}")
        
        assert response.status_code == 404

    def test_get_order_response_structure(self, client, sample_orders):
        """Test that response has all required fields"""
        order_id = sample_orders[0].id
        response = client.get(f"/orders/{order_id}")
        
        assert response.status_code == 200
        data = response.json()
        required_fields = ["id", "customer_name", "product_name", "amount", "status", "order_date", "created_at", "updated_at"]
        for field in required_fields:
            assert field in data


class TestUpdateOrder:
    """Tests for PUT /orders/{id} endpoint"""

    def test_update_order_success(self, client, sample_orders):
        """Test successfully updating an order"""
        order_id = sample_orders[0].id
        update_data = {
            "customer_name": "Alice Johnson Updated",
            "status": "processing"
        }
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order_id
        assert data["customer_name"] == "Alice Johnson Updated"
        assert data["status"] == "processing"

    def test_update_order_all_fields(self, client, sample_orders):
        """Test updating all fields of an order"""
        order_id = sample_orders[0].id
        update_data = {
            "customer_name": "New Customer",
            "product_name": "New Product",
            "amount": 999.99,
            "status": "cancelled",
            "order_date": str(date.today())
        }
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_name"] == "New Customer"
        assert data["product_name"] == "New Product"
        assert data["amount"] == 999.99
        assert data["status"] == "cancelled"

    def test_update_order_partial(self, client, sample_orders):
        """Test updating only one field"""
        order_id = sample_orders[0].id
        original = sample_orders[0]
        update_data = {"amount": 2000.00}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["amount"] == 2000.00
        # Other fields should remain unchanged
        assert data["customer_name"] == original.customer_name

    def test_update_order_not_found(self, client):
        """Test 404 error when updating non-existent order"""
        update_data = {"customer_name": "Updated Name"}
        response = client.put("/orders/999", json=update_data)
        
        assert response.status_code == 404

    def test_update_order_invalid_amount(self, client, sample_orders):
        """Test validation error for negative amount"""
        order_id = sample_orders[0].id
        update_data = {"amount": -100.00}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_zero_amount(self, client, sample_orders):
        """Test validation error for zero amount"""
        order_id = sample_orders[0].id
        update_data = {"amount": 0}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_empty_customer_name(self, client, sample_orders):
        """Test validation error for empty customer name"""
        order_id = sample_orders[0].id
        update_data = {"customer_name": ""}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_empty_product_name(self, client, sample_orders):
        """Test validation error for empty product name"""
        order_id = sample_orders[0].id
        update_data = {"product_name": ""}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_status_change(self, client, sample_orders):
        """Test updating order status through workflow"""
        order_id = sample_orders[1].id  # Bob's order (pending)
        
        # Pending -> Processing
        response = client.put(f"/orders/{order_id}", json={"status": "processing"})
        assert response.json()["status"] == "processing"
        
        # Processing -> Completed
        response = client.put(f"/orders/{order_id}", json={"status": "completed"})
        assert response.json()["status"] == "completed"

    def test_update_order_empty_payload(self, client, sample_orders):
        """Test updating with empty payload (no changes)"""
        order_id = sample_orders[0].id
        original = sample_orders[0]
        
        response = client.put(f"/orders/{order_id}", json={})
        
        assert response.status_code == 200
        data = response.json()
        # Fields should remain unchanged
        assert data["customer_name"] == original.customer_name
        assert data["amount"] == original.amount

    def test_update_order_updated_at_changes(self, client, sample_orders):
        """Test that updated_at timestamp changes"""
        order_id = sample_orders[0].id
        response1 = client.get(f"/orders/{order_id}")
        original_updated_at = response1.json()["updated_at"]
        
        # Update the order
        client.put(f"/orders/{order_id}", json={"amount": 5000.00})
        
        response2 = client.get(f"/orders/{order_id}")
        new_updated_at = response2.json()["updated_at"]
        
        assert original_updated_at != new_updated_at


class TestDeleteOrder:
    """Tests for DELETE /orders/{id} endpoint"""

    def test_delete_order_success(self, client, sample_orders):
        """Test successfully deleting an order"""
        order_id = sample_orders[0].id
        response = client.delete(f"/orders/{order_id}")
        
        assert response.status_code == 204
        
        # Verify order is deleted
        get_response = client.get(f"/orders/{order_id}")
        assert get_response.status_code == 404

    def test_delete_order_not_found(self, client):
        """Test 404 error when deleting non-existent order"""
        response = client.delete("/orders/999")
        
        assert response.status_code == 404

    def test_delete_order_removes_from_list(self, client, sample_orders):
        """Test that deleted order is removed from list"""
        initial_response = client.get("/orders")
        initial_count = initial_response.json()["total"]
        
        order_id = sample_orders[0].id
        client.delete(f"/orders/{order_id}")
        
        after_response = client.get("/orders")
        after_count = after_response.json()["total"]
        
        assert after_count == initial_count - 1

    def test_delete_multiple_orders(self, client, sample_orders):
        """Test deleting multiple orders"""
        order_id_1 = sample_orders[0].id
        order_id_2 = sample_orders[1].id
        
        response1 = client.delete(f"/orders/{order_id_1}")
        response2 = client.delete(f"/orders/{order_id_2}")
        
        assert response1.status_code == 204
        assert response2.status_code == 204
        
        # Verify both are deleted
        assert client.get(f"/orders/{order_id_1}").status_code == 404
        assert client.get(f"/orders/{order_id_2}").status_code == 404

    def test_delete_order_negative_id(self, client):
        """Test deleting with negative ID"""
        response = client.delete("/orders/-1")
        
        assert response.status_code == 404

    def test_delete_order_zero_id(self, client):
        """Test deleting with zero ID"""
        response = client.delete("/orders/0")
        
        assert response.status_code == 404


class TestHealthCheck:
    """Tests for GET /health endpoint"""

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestIntegration:
    """Integration tests for complete workflows"""

    def test_create_get_update_delete_workflow(self, client):
        """Test complete CRUD workflow"""
        # Create
        order_data = {
            "customer_name": "Integration Test",
            "product_name": "Test Product",
            "amount": 100.00,
            "status": "pending",
            "order_date": str(date.today()),
        }
        create_response = client.post("/orders", json=order_data)
        assert create_response.status_code == 201
        order_id = create_response.json()["id"]
        
        # Get
        get_response = client.get(f"/orders/{order_id}")
        assert get_response.status_code == 200
        assert get_response.json()["customer_name"] == "Integration Test"
        
        # Update
        update_response = client.put(f"/orders/{order_id}", json={"status": "completed"})
        assert update_response.status_code == 200
        assert update_response.json()["status"] == "completed"
        
        # Delete
        delete_response = client.delete(f"/orders/{order_id}")
        assert delete_response.status_code == 204
        
        # Verify deleted
        get_response = client.get(f"/orders/{order_id}")
        assert get_response.status_code == 404

    def test_filter_then_update_workflow(self, client, sample_orders):
        """Test filtering orders then updating them"""
        # Get pending orders
        response = client.get("/orders?status=pending")
        pending_orders = response.json()["items"]
        
        # Update all to processing
        for order in pending_orders:
            client.put(f"/orders/{order['id']}", json={"status": "processing"})
        
        # Verify all are now processing
        response = client.get("/orders?status=pending")
        assert response.json()["total"] == 0

    def test_bulk_operations(self, client):
        """Test creating multiple orders and verifying counts"""
        initial_response = client.get("/orders")
        initial_count = initial_response.json()["total"]
        
        # Create 5 orders
        for i in range(5):
            order_data = {
                "customer_name": f"Bulk Test {i}",
                "product_name": f"Product {i}",
                "amount": 100.00 * (i + 1),
                "status": "pending",
                "order_date": str(date.today()),
            }
            response = client.post("/orders", json=order_data)
            assert response.status_code == 201
        
        # Verify count increased
        final_response = client.get("/orders")
        final_count = final_response.json()["total"]
        assert final_count == initial_count + 5


class TestHealthAndStartup:
    """Tests for health endpoint and application startup/database initialization"""

    def test_health_endpoint(self, client):
        """Test that /health returns the correct status"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

    def test_db_init_called_on_startup(self, monkeypatch):
        """Test that init_db is called during application startup"""
        import src.main as main

        called = {}

        def fake_init_db():
            called["ok"] = True

        monkeypatch.setattr(main, "init_db", fake_init_db)

        # Creating a TestClient triggers startup events
        from fastapi.testclient import TestClient
        with TestClient(main.app):
            pass

        assert called.get("ok") is True

    def test_startup_db_failure_raises(self, monkeypatch):
        """If init_db raises, the app startup should surface the error"""
        import src.main as main

        def fake_init_db():
            raise RuntimeError("DB init failed")

        monkeypatch.setattr(main, "init_db", fake_init_db)

        from fastapi.testclient import TestClient
        import pytest as _pytest

        with _pytest.raises(RuntimeError):
            with TestClient(main.app):
                pass

    def test_db_connection_error_during_request(self, monkeypatch):
        """Simulate a DB connection error during request handling and expect a 500"""
        import src.main as main

        def bad_get_db():
            raise RuntimeError("DB connection failed")
            yield  # pragma: no cover

        monkeypatch.setattr(main, "get_db", bad_get_db)

        from fastapi.testclient import TestClient
        with TestClient(main.app) as client:
            response = client.get("/orders")
            assert response.status_code == 500
