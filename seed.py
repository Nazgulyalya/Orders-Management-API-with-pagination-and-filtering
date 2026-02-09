"""
Seed script to generate sample orders in the database
"""
import sys
from datetime import datetime, timedelta
from random import choice, uniform, randint
from pathlib import Path

# Add PROJECT ROOT to path (task_3 folder)
sys.path.insert(0, str(Path(__file__).parent))

from faker import Faker
from src.database import SessionLocal, engine
from src.models import Base, Order, OrderStatus

fake = Faker()

Base.metadata.create_all(bind=engine)

def generate_sample_orders(num_orders: int = 50):
    db = SessionLocal()
    try:
        db.query(Order).delete()
        db.commit()
        print("Cleared existing orders")

        statuses = [
            OrderStatus.PENDING,
            OrderStatus.PROCESSING,
            OrderStatus.COMPLETED,
            OrderStatus.CANCELLED,
        ]

        end_date = datetime.now().date()

        orders = []
        for _ in range(num_orders):
            random_days = randint(0, 90)
            order_date = end_date - timedelta(days=random_days)

            orders.append(
                Order(
                    customer_name=fake.name(),
                    product_name=fake.word(),
                    amount=round(uniform(10, 1000), 2),
                    status=choice(statuses),
                    order_date=order_date,
                )
            )

        db.add_all(orders)
        db.commit()

        print(f"✓ Successfully created {num_orders} sample orders")

        total_orders = db.query(Order).count()
        print(f"Total: {total_orders}")

        for status in statuses:
            count = db.query(Order).filter(Order.status == status).count()
            print(f"  - {status.value}: {count} orders")

    except Exception as e:
        print(f"✗ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("Seeding database with sample orders...")
    generate_sample_orders(50)
    print("Done!")
