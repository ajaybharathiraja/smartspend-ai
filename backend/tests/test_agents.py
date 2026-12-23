import unittest
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.models import Category, Transaction, Budget
from backend.app.agents import run_agent_workflow


class TestAnalysisAgent(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.db = self.Session()

        self.food = Category(name="Food", kind="expense")
        self.transport = Category(name="Transport", kind="expense")
        self.salary = Category(name="Salary", kind="income")
        self.db.add_all([self.food, self.transport, self.salary])
        self.db.commit()

        today = date.today()
        last_month = today.replace(day=1) - timedelta(days=1)
        self.db.add_all([
            Transaction(description="Lunch", amount=Decimal("250.00"), kind="expense", category_id=self.food.id, transaction_date=today),
            Transaction(description="Old Dinner", amount=Decimal("500.00"), kind="expense", category_id=self.food.id, transaction_date=last_month),
            Transaction(description="Salary", amount=Decimal("10000.00"), kind="income", category_id=self.salary.id, transaction_date=today),
        ])
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_food_spending_this_month(self):
        res = run_agent_workflow("How much did I spend on food this month?", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertEqual(res["answer"], "You spent ₹250.00 on Food this month across 1 transaction.")

    def test_category_with_no_transactions_this_month(self):
        res = run_agent_workflow("How much did I spend on Transport this month?", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertEqual(res["answer"], "You spent ₹0.00 on Transport this month (0 matching transactions).")

    def test_overall_summary_no_category_or_period(self):
        res = run_agent_workflow("Show my financial summary", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertEqual(res["answer"], "Recorded income: ₹10000.00. Recorded expenses: ₹750.00. Net: ₹9250.00. Totals cover all stored dates.")

    def test_suggest_category_groceries(self):
        res = run_agent_workflow("Suggest category for groceries", self.db)
        self.assertEqual(res["agent"], "Expense Agent")
        self.assertEqual(res["category"], "Food")

    def test_suggest_category_swiggy(self):
        res = run_agent_workflow("Suggest category for Swiggy", self.db)
        self.assertEqual(res["agent"], "Expense Agent")
        self.assertEqual(res["category"], "Food")

    def test_suggest_category_petrol(self):
        res = run_agent_workflow("Suggest category for petrol", self.db)
        self.assertEqual(res["agent"], "Expense Agent")
        self.assertEqual(res["category"], "Transport")

    def test_suggest_category_electricity_bill(self):
        res = run_agent_workflow("Suggest category for electricity bill", self.db)
        self.assertEqual(res["agent"], "Expense Agent")
        self.assertEqual(res["category"], "Bills")

    def test_suggest_category_unknown(self):
        res = run_agent_workflow("Suggest category for xyz123", self.db)
        self.assertEqual(res["agent"], "Expense Agent")
        self.assertEqual(res["category"], "Other")
        self.assertIn("Review before saving.", res["answer"])

    def test_greeting_hi(self):
        res = run_agent_workflow("hi", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertNotIn("10000.00", res["answer"])
        self.assertIn("SmartSpend AI", res["answer"])

    def test_income_intent(self):
        res = run_agent_workflow("income", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertIn("10000.00", res["answer"])

    def test_savings_advice_intent(self):
        res = run_agent_workflow("How can I save money?", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertIn("savings rate", res["answer"].lower())
        self.assertIn("Food", res["answer"])

    def test_unknown_intent_fallback(self):
        res = run_agent_workflow("what is the weather today", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertIn("didn't understand", res["answer"].lower())
        self.assertNotIn("10000.00", res["answer"])

    def test_top_category_intent(self):
        res = run_agent_workflow("in which category did I spend more?", self.db)
        self.assertEqual(res["agent"], "Analysis Agent")
        self.assertIn("Food: ₹750.00 (100.0%)", res["answer"])

    def test_food_budget_uses_food_only_spending(self):
        today = date.today()
        m = today.strftime("%Y-%m")
        self.db.add(Transaction(description="Bus", amount=Decimal("100.00"), kind="expense", category_id=self.transport.id, transaction_date=today))
        self.db.add(Budget(name="Food budget", amount=Decimal("5000.00"), month=m, category_id=None))
        self.db.commit()
        res = run_agent_workflow("Check my Food budget", self.db)
        self.assertEqual(res["agent"], "Budget Agent")
        self.assertIn("Food budget: ₹250.00 of ₹5000.00", res["answer"])

    def test_overall_budget_counts_all_month_expenses(self):
        from backend.app.main import get_budgets
        today = date.today()
        m = today.strftime("%Y-%m")
        self.db.add(Transaction(description="Bus", amount=Decimal("100.00"), kind="expense", category_id=self.transport.id, transaction_date=today))
        self.db.add(Budget(name="Monthly limit", amount=Decimal("5000.00"), month=m, category_id=None))
        self.db.commit()
        rows = get_budgets(self.db)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["category"], "Overall")
        self.assertEqual(rows[0]["used"], "350.00")

    def test_savings_advice_prefers_flexible_over_education(self):
        edu = Category(name="Education", kind="expense")
        self.db.add(edu)
        self.db.commit()
        self.db.add(Transaction(description="College fees", amount=Decimal("5000.00"), kind="expense", category_id=edu.id, transaction_date=date.today()))
        self.db.commit()
        res = run_agent_workflow("How can I save money?", self.db)
        self.assertIn("Reducing Food by 10%", res["answer"])
        self.assertNotIn("Reducing Education", res["answer"])


if __name__ == "__main__":
    unittest.main()

