import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app


@pytest.fixture(scope="function")
def test_db():
    """Create a fresh in-memory database for each test"""
    # Use in-memory SQLite with special settings for testing
    SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
    
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # Important for in-memory DB
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session factory
    TestingSessionLocal = sessionmaker(
        autocommit=False, 
        autoflush=False, 
        bind=engine
    )
    
    yield TestingSessionLocal
    
    # Cleanup
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def client(test_db):
    """Create a test client with overridden database dependency"""
    
    def override_get_db():
        """Override the get_db dependency to use test database"""
        db = test_db()
        try:
            yield db
        finally:
            db.close()
    
    # Override the dependency
    app.dependency_overrides[get_db] = override_get_db
    
    # Create test client
    with TestClient(app) as test_client:
        yield test_client
    
    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def sample_order_data():
    """Sample order data for testing"""
    return {
        "customer_name": "John Doe",
        "product_name": "Test Product",
        "amount": 99.99,
        "status": "pending",
        "order_date": "2026-02-09"
    }


@pytest.fixture(scope="session", autouse=True)
def cleanup():
    """Cleanup database connections and files after all tests complete"""
    import os
    import gc
    
    yield
    
    # Cleanup: ensure all connections are closed and files are released
    gc.collect()  # Force garbage collection to close handles
    
    # Try to remove any persistent test database files if they exist
    test_db_files = ["orders.db", "test_orders.db"]
    for db_file in test_db_files:
        db_path = os.path.join(os.getcwd(), db_file)
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except OSError:
                # File may be locked; will be cleaned up on next run
                pass