import unittest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.models import User
from backend.app.auth import hash_password, verify_password, get_current_user
from backend.app.main import register, login, RegisterIn, LoginIn


class TestAuth(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.db = self.Session()
        self.db.add(User(name="Demo User", email="demo@smartspend.local", password_hash=hash_password("demo1234")))
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_register_hashes_password_and_rejects_duplicate(self):
        res = register(RegisterIn(name="Ajay", email="ajay@example.com", password="password123"), self.db)
        self.assertIn("token", res)
        u = self.db.scalar(select(User).where(User.email == "ajay@example.com"))
        self.assertIsNotNone(u)
        self.assertNotEqual(u.password_hash, "password123")
        self.assertTrue(verify_password("password123", u.password_hash))

        with self.assertRaises(HTTPException) as ctx:
            register(RegisterIn(name="Ajay2", email="ajay@example.com", password="password123"), self.db)
        self.assertEqual(ctx.exception.status_code, 400)

    def test_login_success_and_wrong_password(self):
        res = login(LoginIn(email="demo@smartspend.local", password="demo1234"), self.db)
        self.assertEqual(res["user"]["email"], "demo@smartspend.local")

        with self.assertRaises(HTTPException) as ctx:
            login(LoginIn(email="demo@smartspend.local", password="wrong"), self.db)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_protected_endpoint_rejects_unauthenticated(self):
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(authorization=None, db=self.db)
        self.assertEqual(ctx.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()

