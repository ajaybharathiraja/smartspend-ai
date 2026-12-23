from datetime import date
from decimal import Decimal
from sqlalchemy import select
from .database import Base,engine,SessionLocal
from .models import Category,Transaction
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if db.scalar(select(Transaction.id).limit(1)):print("Seed skipped: database already has transactions.")
    else:
        data=[("Salary",25000,"income","Salary",1),("Groceries",1850,"expense","Food",2),("Petrol",1200,"expense","Transport",3),("Electricity",1450,"expense","Bills",5),("Dinner",680,"expense","Food",7)]
        for name,amt,kind,cat,day in data:
            c=db.scalar(select(Category).where(Category.name==cat))
            db.add(Transaction(description=name,amount=Decimal(str(amt)),kind=kind,category_id=c.id,transaction_date=date(2026,12,day)))
        db.commit();print("Demo transactions inserted.")
