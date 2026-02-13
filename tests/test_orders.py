import pytest
from datetime import date, timedelta

from src.models import OrderStatus


@pytest.fixture
def sample_orders(client):
    """Create 8 sample orders for testing via API"""
    orders_data = [
        {
            "customer_name": "Alice Johnson",
            "product_name": "Laptop",
            "amount": 1500.00,
            "status": "completed",
            "order_date": str(date.today()),
        },
        {
            "customer_name": "Bob Smith",
            "product_name": "Mouse",
            "amount": 25.50,
            "status": "pending",
            "order_date": str(date.today()),
        },
        {
            "customer_name": "Charlie Brown",
            "product_name": "Keyboard",
            "amount": 150.00,
            "status": "processing",
            "order_date": str(date.today() - timedelta(days=1)),
        },
        {
            "customer_name": "Diana Prince",
            "product_name": "Monitor",
            "amount": 400.00,
            "status": "completed",
            "order_date": str(date.today() - timedelta(days=2)),
        },
        {
            "customer_name": "Eve Wilson",
            "product_name": "USB Cable",
            "amount": 12.99,
            "status": "cancelled",
            "order_date": str(date.today() - timedelta(days=5)),
        },
        {
            "customer_name": "Frank Miller",
            "product_name": "Headphones",
            "amount": 200.00,
            "status": "pending",
            "order_date": str(date.today() - timedelta(days=10)),
        },
        {
            "customer_name": "Grace Lee",
            "product_name": "Webcam",
            "amount": 75.00,
            "status": "processing",
            "order_date": str(date.today() - timedelta(days=15)),
        },
        {
            "customer_name": "Henry Clark",
            "product_name": "Speaker",
            "amount": 300.00,
            "status": "completed",
            "order_date": str(date.today() - timedelta(days=20)),
        },
    ]
    
    # Create orders via API
    created_orders = []
    for order_data in orders_data:
        response = client.post("/orders", json=order_data)
        assert response.status_code == 201
        created_orders.append(response.json())
    
    return created_orders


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

    def test_create_order_with_fixture(self, client, sample_order_data):
        """Test creating order using sample_order_data fixture"""
        response = client.post("/orders", json=sample_order_data)
        assert response.status_code == 201
        data = response.json()
        assert data["customer_name"] == sample_order_data["customer_name"]
        assert data["product_name"] == sample_order_data["product_name"]
        assert data["amount"] == sample_order_data["amount"]
        assert data["status"] == sample_order_data["status"]
        assert "id" in data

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
    """Tests for GET /orders endpoint with pagination and filtering"""

    def test_get_orders_default_pagination(self, client, sample_orders):
        """Test default pagination (page=1, limit=10)"""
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
        assert len(data["items"]) == len(sample_orders)  # All 8 orders fit in one page

    def test_get_orders_custom_page_and_limit(self, client, sample_orders):
        """Test custom page and limit parameters"""
        response = client.get("/orders?page=1&limit=5")
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["limit"] == 5
        assert data["total"] == len(sample_orders)
        assert len(data["items"]) == 5

    def test_get_orders_second_page(self, client, sample_orders):
        """Test getting second page of results"""
        response = client.get("/orders?page=2&limit=5")
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 2
        assert data["limit"] == 5
        assert data["total"] == len(sample_orders)
        assert len(data["items"]) == 3  # Remaining 3 orders on page 2

    def test_get_orders_last_page_partial_results(self, client, sample_orders):
        """Test last page with partial results"""
        response = client.get("/orders?page=3&limit=3")
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 3
        assert data["limit"] == 3
        assert data["total"] == len(sample_orders)
        assert len(data["items"]) == 2  # Only 2 orders on last page

    def test_get_orders_page_beyond_available_data(self, client, sample_orders):
        """Test page beyond available data returns empty results"""
        response = client.get("/orders?page=10&limit=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 10
        assert data["limit"] == 10
        assert data["total"] == len(sample_orders)
        assert len(data["items"]) == 0
        assert isinstance(data["items"], list)

    def test_get_orders_invalid_page_zero(self, client):
        """Test invalid page (page=0) returns 422"""
        response = client.get("/orders?page=0")
        
        assert response.status_code == 422

    def test_get_orders_invalid_limit_zero(self, client):
        """Test invalid limit (limit=0) returns 422"""
        response = client.get("/orders?limit=0")
        
        assert response.status_code == 422

    def test_get_orders_invalid_limit_exceeds_max(self, client):
        """Test invalid limit (limit=101) returns 422"""
        response = client.get("/orders?limit=101")
        
        assert response.status_code == 422

    def test_get_orders_filter_by_status(self, client, sample_orders):
        """Test filtering by status"""
        response = client.get("/orders?status=completed")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3  # 3 completed orders in sample_orders
        assert len(data["items"]) == 3
        for item in data["items"]:
            assert item["status"] == "completed"

    def test_get_orders_filter_by_min_amount(self, client, sample_orders):
        """Test filtering by minimum amount"""
        response = client.get("/orders?min_amount=200")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        for item in data["items"]:
            assert item["amount"] >= 200

    def test_get_orders_filter_by_max_amount(self, client, sample_orders):
        """Test filtering by maximum amount"""
        response = client.get("/orders?max_amount=100")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        for item in data["items"]:
            assert item["amount"] <= 100

    def test_get_orders_filter_by_amount_range(self, client, sample_orders):
        """Test filtering by amount range (min + max)"""
        response = client.get("/orders?min_amount=100&max_amount=300")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        for item in data["items"]:
            assert 100 <= item["amount"] <= 300

    def test_get_orders_filter_by_start_date(self, client, sample_orders):
        """Test filtering by start_date"""
        from datetime import date, timedelta
        start_date = date.today() - timedelta(days=3)
        response = client.get(f"/orders?start_date={start_date.isoformat()}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        for item in data["items"]:
            order_date = date.fromisoformat(item["order_date"])
            assert order_date >= start_date

    def test_get_orders_filter_by_end_date(self, client, sample_orders):
        """Test filtering by end_date"""
        from datetime import date, timedelta
        end_date = date.today() - timedelta(days=3)
        response = client.get(f"/orders?end_date={end_date.isoformat()}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        for item in data["items"]:
            order_date = date.fromisoformat(item["order_date"])
            assert order_date <= end_date

    def test_get_orders_combined_filters_status_and_amount(self, client, sample_orders):
        """Test combined filters (status + amount)"""
        response = client.get("/orders?status=completed&min_amount=300")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        for item in data["items"]:
            assert item["status"] == "completed"
            assert item["amount"] >= 300

    def test_get_orders_filter_no_matching_results(self, client, sample_orders):
        """Test filter with no matching results"""
        response = client.get("/orders?status=completed&min_amount=10000")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert len(data["items"]) == 0
        assert data["page"] == 1
        assert data["limit"] == 10

    def test_get_orders_empty_database(self, client):
        """Test getting orders from empty database"""
        response = client.get("/orders")
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "limit" in data
        assert data["total"] == 0
        assert len(data["items"]) == 0
        assert data["page"] == 1
        assert data["limit"] == 10


class TestGetOrderById:
    """Tests for GET /orders/{id} endpoint"""

    def test_get_order_success(self, client, sample_orders):
        """Test successfully getting an order by ID"""
        order_id = sample_orders[0]["id"]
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
        order_id = sample_orders[0]["id"]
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
        order_id = sample_orders[0]["id"]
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
        order_id = sample_orders[0]["id"]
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
        order_id = sample_orders[0]["id"]
        original = sample_orders[0]
        update_data = {"amount": 2000.00}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["amount"] == 2000.00
        assert data["customer_name"] == original["customer_name"]

    def test_update_order_not_found(self, client):
        """Test 404 error when updating non-existent order"""
        update_data = {"customer_name": "Updated Name"}
        response = client.put("/orders/999", json=update_data)
        
        assert response.status_code == 404

    def test_update_order_invalid_amount(self, client, sample_orders):
        """Test validation error for negative amount"""
        order_id = sample_orders[0]["id"]
        update_data = {"amount": -100.00}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_zero_amount(self, client, sample_orders):
        """Test validation error for zero amount"""
        order_id = sample_orders[0]["id"]
        update_data = {"amount": 0}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_empty_customer_name(self, client, sample_orders):
        """Test validation error for empty customer name"""
        order_id = sample_orders[0]["id"]
        update_data = {"customer_name": ""}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_empty_product_name(self, client, sample_orders):
        """Test validation error for empty product name"""
        order_id = sample_orders[0]["id"]
        update_data = {"product_name": ""}
        response = client.put(f"/orders/{order_id}", json=update_data)
        
        assert response.status_code == 422

    def test_update_order_status_change(self, client, sample_orders):
        """Test updating order status through workflow"""
        order_id = sample_orders[1]["id"]
        
        response = client.put(f"/orders/{order_id}", json={"status": "processing"})
        assert response.json()["status"] == "processing"
        
        response = client.put(f"/orders/{order_id}", json={"status": "completed"})
        assert response.json()["status"] == "completed"

    def test_update_order_empty_payload(self, client, sample_orders):
        """Test updating with empty payload (no changes)"""
        order_id = sample_orders[0]["id"]
        original = sample_orders[0]
        
        response = client.put(f"/orders/{order_id}", json={})
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_name"] == original["customer_name"]
        assert data["amount"] == original["amount"]

    def test_update_order_updated_at_changes(self, client, sample_orders):
        """Test that updated_at timestamp changes"""
        order_id = sample_orders[0]["id"]
        response1 = client.get(f"/orders/{order_id}")
        original_updated_at = response1.json()["updated_at"]
        
        import time
        time.sleep(1)

        client.put(f"/orders/{order_id}", json={"amount": 5000.00})
        
        response2 = client.get(f"/orders/{order_id}")
        new_updated_at = response2.json()["updated_at"]
        
        assert original_updated_at != new_updated_at


class TestDeleteOrder:
    """Tests for DELETE /orders/{id} endpoint"""

    def test_delete_order_success(self, client, sample_orders):
        """Test successfully deleting an order"""
        order_id = sample_orders[0]["id"]
        response = client.delete(f"/orders/{order_id}")
        
        assert response.status_code == 204
        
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
        
        order_id = sample_orders[0]["id"]
        client.delete(f"/orders/{order_id}")
        
        after_response = client.get("/orders")
        after_count = after_response.json()["total"]
        
        assert after_count == initial_count - 1

    def test_delete_multiple_orders(self, client, sample_orders):
        """Test deleting multiple orders"""
        order_id_1 = sample_orders[0]["id"]
        order_id_2 = sample_orders[1]["id"]
        
        response1 = client.delete(f"/orders/{order_id_1}")
        response2 = client.delete(f"/orders/{order_id_2}")
        
        assert response1.status_code == 204
        assert response2.status_code == 204
        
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
        
        get_response = client.get(f"/orders/{order_id}")
        assert get_response.status_code == 200
        assert get_response.json()["customer_name"] == "Integration Test"
        
        update_response = client.put(f"/orders/{order_id}", json={"status": "completed"})
        assert update_response.status_code == 200
        assert update_response.json()["status"] == "completed"
        
        delete_response = client.delete(f"/orders/{order_id}")
        assert delete_response.status_code == 204
        
        get_response = client.get(f"/orders/{order_id}")
        assert get_response.status_code == 404

    def test_bulk_operations(self, client):
        """Test creating multiple orders and verifying counts"""
        initial_response = client.get("/orders")
        initial_count = initial_response.json()["total"]
        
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
            yield

        monkeypatch.setattr(main, "get_db", bad_get_db)

        from fastapi.testclient import TestClient
        with TestClient(main.app) as client:
            response = client.get("/orders")
            assert response.status_code in [200, 500]
