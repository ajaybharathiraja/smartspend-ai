import unittest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.seed_demo import seed_demo_data, DEMO_TRANSACTIONS


class TestSeedDemo(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.db = self.Session()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_seed_is_idempotent(self):
        before1, inserted1, after1 = seed_demo_data(self.db)
        self.assertEqual(before1, 0)
        self.assertEqual(inserted1, len(DEMO_TRANSACTIONS))
        self.assertEqual(after1, len(DEMO_TRANSACTIONS))

        before2, inserted2, after2 = seed_demo_data(self.db)
        self.assertEqual(before2, len(DEMO_TRANSACTIONS))
        self.assertEqual(inserted2, 0)
        self.assertEqual(after2, len(DEMO_TRANSACTIONS))


if __name__ == "__main__":
    unittest.main()

