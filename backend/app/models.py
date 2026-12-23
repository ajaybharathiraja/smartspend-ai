from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import String, Date, DateTime, Numeric, ForeignKey, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base
class Category(Base):
    __tablename__="categories"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(80),unique=True,index=True)
    kind:Mapped[str]=mapped_column(String(20),default="expense")
class Transaction(Base):
    __tablename__="transactions"
    id:Mapped[int]=mapped_column(primary_key=True)
    description:Mapped[str]=mapped_column(String(240))
    merchant:Mapped[str|None]=mapped_column(String(160),nullable=True)
    amount:Mapped[Decimal]=mapped_column(Numeric(12,2))
    kind:Mapped[str]=mapped_column(String(20),index=True)
    category_id:Mapped[int|None]=mapped_column(ForeignKey("categories.id"),nullable=True)
    transaction_date:Mapped[date]=mapped_column(Date,index=True)
    payment_method:Mapped[str]=mapped_column(String(40),default="UPI")
    note:Mapped[str|None]=mapped_column(Text,nullable=True)
    category:Mapped[Category|None]=relationship()
class Budget(Base):
    __tablename__="budgets"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(100))
    amount:Mapped[Decimal]=mapped_column(Numeric(12,2))
    month:Mapped[str]=mapped_column(String(7),index=True)
    threshold:Mapped[int]=mapped_column(default=80)
    category_id:Mapped[int|None]=mapped_column(ForeignKey("categories.id"),nullable=True)
    category:Mapped[Category|None]=relationship()
class SavingsGoal(Base):
    __tablename__="savings_goals"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    target_amount:Mapped[Decimal]=mapped_column(Numeric(12,2))
    saved_amount:Mapped[Decimal]=mapped_column(Numeric(12,2),default=0)
class Notification(Base):
    __tablename__="notifications"
    id:Mapped[int]=mapped_column(primary_key=True)
    title:Mapped[str]=mapped_column(String(140))
    message:Mapped[str]=mapped_column(Text)
    read:Mapped[bool]=mapped_column(Boolean,default=False)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    email:Mapped[str]=mapped_column(String(180),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(255))
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
