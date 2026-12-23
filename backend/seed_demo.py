"""Fictional Tamil Nadu-style demo data seeder for SmartSpend AI.

Idempotent: checks (description, transaction_date, amount) before inserting,
so existing user data is preserved and running twice creates no duplicates.
"""
from datetime import date
from decimal import Decimal
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select
from backend.app.database import Base, engine, SessionLocal
from backend.app.models import Category, Transaction

SEEDED_CATEGORIES = [
    ("Food", "expense"),
    ("Transport", "expense"),
    ("Shopping", "expense"),
    ("Bills", "expense"),
    ("Health", "expense"),
    ("Education", "expense"),
    ("Entertainment", "expense"),
    ("Rent", "expense"),
    ("Salary", "income"),
    ("Other", "expense"),
]

# 80 fictional Tamil Nadu-style transactions (Sep–Dec 22, 2026)
DEMO_TRANSACTIONS = [
    # --- September 2026 (20 transactions) ---
    ("Internship stipend", "18000.00", "income", "Salary", date(2026, 9, 1), "Bank Transfer"),
    ("House rent Coimbatore", "6500.00", "expense", "Rent", date(2026, 9, 2), "UPI"),
    ("Aavin milk", "65.00", "expense", "Food", date(2026, 9, 3), "UPI"),
    ("TNSTC bus ticket", "45.00", "expense", "Transport", date(2026, 9, 4), "Cash"),
    ("TNEB electricity bill", "820.00", "expense", "Bills", date(2026, 9, 5), "UPI"),
    ("Murugan Idli Shop breakfast", "140.00", "expense", "Food", date(2026, 9, 6), "UPI"),
    ("Jio mobile recharge", "299.00", "expense", "Bills", date(2026, 9, 7), "UPI"),
    ("DMart groceries Coimbatore", "1450.00", "expense", "Food", date(2026, 9, 9), "UPI"),
    ("Petrol bunk", "500.00", "expense", "Transport", date(2026, 9, 10), "UPI"),
    ("Notebook and stationery", "320.00", "expense", "Education", date(2026, 9, 11), "UPI"),
    ("Saravana Bhavan lunch", "220.00", "expense", "Food", date(2026, 9, 13), "UPI"),
    ("Netflix subscription", "199.00", "expense", "Entertainment", date(2026, 9, 14), "Card"),
    ("Freelance UI project", "3500.00", "income", "Salary", date(2026, 9, 15), "Bank Transfer"),
    ("Broadband bill", "799.00", "expense", "Bills", date(2026, 9, 16), "UPI"),
    ("Rapido bike ride", "75.00", "expense", "Transport", date(2026, 9, 18), "UPI"),
    ("Pharmacy medicine", "280.00", "expense", "Health", date(2026, 9, 19), "UPI"),
    ("Amazon order", "890.00", "expense", "Shopping", date(2026, 9, 21), "UPI"),
    ("Filter coffee", "40.00", "expense", "Food", date(2026, 9, 23), "Cash"),
    ("Movie ticket", "240.00", "expense", "Entertainment", date(2026, 9, 25), "UPI"),
    ("Water can", "60.00", "expense", "Bills", date(2026, 9, 28), "Cash"),

    # --- October 2026 (21 transactions) ---
    ("Internship stipend", "18000.00", "income", "Salary", date(2026, 10, 1), "Bank Transfer"),
    ("House rent Coimbatore", "6500.00", "expense", "Rent", date(2026, 10, 2), "UPI"),
    ("College bus pass", "650.00", "expense", "Transport", date(2026, 10, 3), "UPI"),
    ("Swiggy dinner", "260.00", "expense", "Food", date(2026, 10, 4), "UPI"),
    ("Gas cylinder refill", "910.00", "expense", "Bills", date(2026, 10, 5), "UPI"),
    ("Online course", "1299.00", "expense", "Education", date(2026, 10, 7), "Card"),
    ("DMart household items", "1120.00", "expense", "Shopping", date(2026, 10, 8), "UPI"),
    ("Tender coconut", "50.00", "expense", "Food", date(2026, 10, 10), "Cash"),
    ("Chennai Metro card recharge", "300.00", "expense", "Transport", date(2026, 10, 11), "UPI"),
    ("Spotify subscription", "119.00", "expense", "Entertainment", date(2026, 10, 12), "Card"),
    ("Clinic visit", "450.00", "expense", "Health", date(2026, 10, 14), "UPI"),
    ("Pocket money", "2500.00", "income", "Salary", date(2026, 10, 15), "UPI"),
    ("Zomato biryani", "340.00", "expense", "Food", date(2026, 10, 17), "UPI"),
    ("Broadband bill", "799.00", "expense", "Bills", date(2026, 10, 18), "UPI"),
    ("Auto fare", "120.00", "expense", "Transport", date(2026, 10, 20), "Cash"),
    ("Flipkart shoes", "1499.00", "expense", "Shopping", date(2026, 10, 22), "UPI"),
    ("Bakery snacks", "95.00", "expense", "Food", date(2026, 10, 24), "UPI"),
    ("Exam fees", "1200.00", "expense", "Education", date(2026, 10, 26), "UPI"),
    ("Petrol bunk", "550.00", "expense", "Transport", date(2026, 10, 28), "UPI"),
    ("TNEB electricity bill", "780.00", "expense", "Bills", date(2026, 10, 29), "UPI"),
    ("Cricket match snacks", "180.00", "expense", "Entertainment", date(2026, 10, 31), "UPI"),

    # --- November 2026 (21 transactions, includes 1 unusually large expense ₹8,500) ---
    ("Internship stipend", "18000.00", "income", "Salary", date(2026, 11, 1), "Bank Transfer"),
    ("House rent Coimbatore", "6500.00", "expense", "Rent", date(2026, 11, 2), "UPI"),
    ("DMart groceries Coimbatore", "1680.00", "expense", "Food", date(2026, 11, 3), "UPI"),
    ("Train ticket to Madurai", "420.00", "expense", "Transport", date(2026, 11, 5), "UPI"),
    ("Jio mobile recharge", "299.00", "expense", "Bills", date(2026, 11, 6), "UPI"),
    ("Textbook", "650.00", "expense", "Education", date(2026, 11, 8), "UPI"),
    ("New shirt", "999.00", "expense", "Shopping", date(2026, 11, 10), "UPI"),
    ("Murugan Idli Shop breakfast", "160.00", "expense", "Food", date(2026, 11, 11), "UPI"),
    ("Netflix subscription", "199.00", "expense", "Entertainment", date(2026, 11, 12), "Card"),
    ("Dental checkup", "700.00", "expense", "Health", date(2026, 11, 14), "UPI"),
    ("Freelance Python script", "4000.00", "income", "Salary", date(2026, 11, 15), "Bank Transfer"),
    ("Broadband bill", "799.00", "expense", "Bills", date(2026, 11, 16), "UPI"),
    ("Laptop motherboard repair", "8500.00", "expense", "Other", date(2026, 11, 18), "UPI"),
    ("Parking charge", "40.00", "expense", "Transport", date(2026, 11, 20), "Cash"),
    ("Saravana Bhavan lunch", "240.00", "expense", "Food", date(2026, 11, 22), "UPI"),
    ("Mobile cover", "350.00", "expense", "Shopping", date(2026, 11, 24), "UPI"),
    ("Aavin milk", "70.00", "expense", "Food", date(2026, 11, 25), "UPI"),
    ("Petrol bunk", "600.00", "expense", "Transport", date(2026, 11, 27), "UPI"),
    ("Water can", "60.00", "expense", "Bills", date(2026, 11, 28), "Cash"),
    ("Filter coffee", "45.00", "expense", "Food", date(2026, 11, 29), "Cash"),
    ("Spotify subscription", "119.00", "expense", "Entertainment", date(2026, 11, 30), "Card"),

    # --- December 2026 (18 transactions, up to Dec 22, 2026) ---
    ("Internship stipend", "18000.00", "income", "Salary", date(2026, 12, 1), "Bank Transfer"),
    ("House rent Coimbatore", "6500.00", "expense", "Rent", date(2026, 12, 2), "UPI"),
    ("TNEB electricity bill", "850.00", "expense", "Bills", date(2026, 12, 3), "UPI"),
    ("DMart groceries Coimbatore", "1520.00", "expense", "Food", date(2026, 12, 5), "UPI"),
    ("Rapido bike ride", "85.00", "expense", "Transport", date(2026, 12, 6), "UPI"),
    ("College fees instalment", "5500.00", "expense", "Education", date(2026, 12, 8), "Bank Transfer"),
    ("Swiggy dinner", "290.00", "expense", "Food", date(2026, 12, 10), "UPI"),
    ("Pharmacy medicine", "210.00", "expense", "Health", date(2026, 12, 11), "UPI"),
    ("Pocket money", "3000.00", "income", "Salary", date(2026, 12, 12), "UPI"),
    ("Movie ticket", "280.00", "expense", "Entertainment", date(2026, 12, 13), "UPI"),
    ("Broadband bill", "799.00", "expense", "Bills", date(2026, 12, 14), "UPI"),
    ("Petrol bunk", "520.00", "expense", "Transport", date(2026, 12, 15), "UPI"),
    ("Zomato biryani", "360.00", "expense", "Food", date(2026, 12, 17), "UPI"),
    ("Amazon order", "749.00", "expense", "Shopping", date(2026, 12, 18), "UPI"),
    ("Auto fare", "110.00", "expense", "Transport", date(2026, 12, 19), "Cash"),
    ("Bakery snacks", "110.00", "expense", "Food", date(2026, 12, 20), "UPI"),
    ("Water can", "60.00", "expense", "Bills", date(2026, 12, 21), "Cash"),
    ("Filter coffee", "45.00", "expense", "Food", date(2026, 12, 22), "Cash"),
]


def seed_demo_data(db) -> tuple[int, int, int]:
    """Insert fictional Tamil Nadu demo transactions idempotently.

    Returns (before_count, inserted_count, after_count).
    """
    for name, kind in SEEDED_CATEGORIES:
        if not db.scalar(select(Category).where(Category.name == name)):
            db.add(Category(name=name, kind=kind))
    db.commit()

    cat_map = {c.name: c.id for c in db.scalars(select(Category)).all()}
    before_count = len(db.scalars(select(Transaction.id)).all())

    existing_keys = {
        (t.description, t.transaction_date, Decimal(str(t.amount)))
        for t in db.scalars(select(Transaction)).all()
    }

    inserted = 0
    for desc, amt_str, kind, cat_name, tx_date, method in DEMO_TRANSACTIONS:
        amt = Decimal(amt_str)
        key = (desc, tx_date, amt)
        if key in existing_keys:
            continue
        db.add(
            Transaction(
                description=desc,
                amount=amt,
                kind=kind,
                category_id=cat_map[cat_name],
                transaction_date=tx_date,
                payment_method=method,
            )
        )
        existing_keys.add(key)
        inserted += 1

    db.commit()
    after_count = len(db.scalars(select(Transaction.id)).all())
    return before_count, inserted, after_count


def main():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        before, inserted, after = seed_demo_data(db)
        print(f"Fictional Tamil Nadu demo data seed complete.")
        print(f"Transactions before: {before} | Inserted: {inserted} | After: {after}")

        rows = db.scalars(select(Transaction)).all()
        print("\nMonthly Summary (2026):")
        for m in ["2026-09", "2026-10", "2026-11", "2026-12"]:
            inc = sum((t.amount for t in rows if t.kind == "income" and t.transaction_date.strftime("%Y-%m") == m), Decimal("0"))
            exp = sum((t.amount for t in rows if t.kind == "expense" and t.transaction_date.strftime("%Y-%m") == m), Decimal("0"))
            print(f"  {m}: Income ₹{inc:.2f} | Expenses ₹{exp:.2f} | Net ₹{inc - exp:.2f}")

        print("\nExpenses by Category:")
        totals = {}
        for t in rows:
            if t.kind == "expense":
                k = t.category.name if t.category else "Other"
                totals[k] = totals.get(k, Decimal("0")) + t.amount
        for k, v in sorted(totals.items(), key=lambda x: x[1], reverse=True):
            print(f"  {k}: ₹{v:.2f}")


if __name__ == "__main__":
    main()

