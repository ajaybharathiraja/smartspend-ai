import unittest
from datetime import date
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.models import Category, Transaction
from backend.app.main import analytics, summary


class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.db = self.Session()

        self.food = Category(name="Food", kind="expense")
        self.transport = Category(name="Transport", kind="expense")
        self.db.add_all([self.food, self.transport])
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_single_food_expense(self):
        self.db.add(Transaction(description="Lunch", amount=Decimal("250.00"), kind="expense", category_id=self.food.id, transaction_date=date.today()))
        self.db.commit()

        res = analytics(self.db)
        sum_res = summary(self.db)
        self.assertEqual(res, [{"category": "Food", "amount": "250.00", "percent": 100.0}])
        self.assertEqual(sum_res["total_expenses"], "250.00")

    def test_multiple_categories_sorted_highest_first(self):
        self.db.add_all([
            Transaction(description="Bus", amount=Decimal("100.00"), kind="expense", category_id=self.transport.id, transaction_date=date.today()),
            Transaction(description="Dinner", amount=Decimal("300.00"), kind="expense", category_id=self.food.id, transaction_date=date.today()),
        ])
        self.db.commit()

        res = analytics(self.db)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0], {"category": "Food", "amount": "300.00", "percent": 75.0})
        self.assertEqual(res[1], {"category": "Transport", "amount": "100.00", "percent": 25.0})

    def test_no_expenses_returns_empty(self):
        res = analytics(self.db)
        self.assertEqual(res, [])


if __name__ == "__main__":
    unittest.main()

