from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlmodel import Field, SQLModel, Session, create_engine, select


class InventoryItem(SQLModel, table=True):
    """
    Single-table inventory model for a sports warehouse.
    """

    # Primary key
    key: Optional[int] = Field(default=None, primary_key=True)

    # Core inventory fields
    item: str = Field(index=True, max_length=120)
    stock: int = Field(default=0, ge=0)
    max_stock: int = Field(default=0, ge=0)

    # Pricing (use Decimal for money)
    selling_price: Decimal = Field(default=Decimal("0.00"), max_digits=10, decimal_places=2, ge=0)

    # Extra useful metadata
    category: Optional[str] = Field(default=None, max_length=60)
    updated_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)


def create_db_and_tables() -> None:
    # SQLite file will be created in the workspace folder.
    engine = create_engine("sqlite:///warehouse.db", echo=False)
    SQLModel.metadata.create_all(engine)


def seed_sample_data(row_count: int = 100) -> None:
    engine = create_engine("sqlite:///warehouse.db", echo=False)

    products = [
        ("Football", "Balls", ["Match Size 5", "Training Size 4", "Turf Grip", "Indoor Foam", "Weatherproof"]),
        ("Basketball", "Balls", ["Indoor Composite", "Outdoor Rubber", "Pro Grip", "Youth Size 6", "Street Edition"]),
        ("Tennis Racket", "Rackets", ["27in Graphite", "26in Junior", "Power Frame", "Control Frame", "Spin Frame"]),
        ("Baseball Bat", "Bats", ["Aluminum 32in", "Aluminum 34in", "Composite 33in", "Youth 30in", "Balanced Swing"]),
        ("Soccer Cleats", "Footwear", ["Firm Ground", "Soft Ground", "Indoor Court", "Lightweight Speed", "Wide Fit"]),
        ("Running Shoes", "Footwear", ["Road Cushion", "Trail Grip", "Stability", "Tempo Trainer", "Long Distance"]),
        ("Boxing Gloves", "Combat", ["10oz Sparring", "12oz Training", "14oz Bag Work", "16oz Heavy Bag", "Velcro Wrist"]),
        ("Yoga Mat", "Fitness", ["4mm Everyday", "6mm Comfort", "Non-Slip Grip", "Travel Fold", "Eco Cork"]),
        ("Dumbbell Set", "Strength", ["5-25lb Adjustable", "Hex Rubber Pair", "Neoprene Pair", "Cast Iron Pair", "Rack Set"]),
        ("Resistance Band", "Fitness", ["Light Loop", "Medium Loop", "Heavy Loop", "Fabric Hip", "Tube Handles"]),
    ]

    with Session(engine) as session:
        existing_count = len(session.exec(select(InventoryItem.key)).all())
        if existing_count >= row_count:
            print(f"Seed skipped: already have {existing_count} rows.")
            return

        needed = row_count - existing_count
        for i in range(needed):
            n = existing_count + i
            product_name, category, variants = products[n % len(products)]
            variant = variants[(n // len(products)) % len(variants)]
            stock = 8 + (n * 7) % 120
            max_stock = stock + 20 + (n % 35)
            cents = 990 + (n * 375) % 15000

            item = InventoryItem(
                item=f"{product_name} {variant}",
                stock=stock,
                max_stock=max_stock,
                selling_price=Decimal(cents) / Decimal("100"),
                category=category,
                updated_time=datetime.now(timezone.utc),
            )
            session.add(item)

        session.commit()
        print(f"Seed complete: inserted {needed} rows (total now {row_count}).")


if __name__ == "__main__":
    create_db_and_tables()
    seed_sample_data(100)
    print("Database created: warehouse.db")