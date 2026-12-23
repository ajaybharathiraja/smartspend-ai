from datetime import date
from decimal import Decimal
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel, Field
from .database import Base,engine,get_db
from .models import Category,Transaction,Budget,SavingsGoal,Notification,User
from .agents import run_agent_workflow,suggest_category
from .auth import hash_password,verify_password,create_token,get_current_user
import os
app=FastAPI(title="SmartSpend AI API",version="1.0.0")
_default_origins="http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001"
_cors=[o.strip() for o in os.getenv("CORS_ORIGINS",_default_origins).split(",") if o.strip()]
_frontend_url=os.getenv("FRONTEND_URL","").strip().rstrip("/")
if _frontend_url and _frontend_url not in _cors:_cors.append(_frontend_url)
app.add_middleware(CORSMiddleware,allow_origins=_cors,allow_methods=["*"],allow_headers=["*"])
class TxIn(BaseModel):
    description:str=Field(min_length=1,max_length=240)
    amount:Decimal=Field(gt=0)
    kind:str=Field(pattern="^(expense|income)$")
    category:str="Other"
    transaction_date:date
    merchant:str|None=None
    payment_method:str="UPI"
class BudgetIn(BaseModel):
    name:str
    amount:Decimal=Field(gt=0)
    month:str=Field(pattern=r"^\d{4}-\d{2}$")
    threshold:int=Field(default=80,ge=1,le=100)
    category:str|None=None
class GoalIn(BaseModel):
    name:str
    target_amount:Decimal=Field(gt=0)
    saved_amount:Decimal=Field(default=0,ge=0)
class ChatIn(BaseModel): message:str=Field(min_length=1,max_length=1200)
class RegisterIn(BaseModel):
    name:str=Field(min_length=1,max_length=120)
    email:str=Field(min_length=3,max_length=180)
    password:str=Field(min_length=8,max_length=128)
class LoginIn(BaseModel):
    email:str=Field(min_length=3,max_length=180)
    password:str=Field(min_length=1,max_length=128)
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db=next(get_db())
    for name,kind in [("Food","expense"),("Transport","expense"),("Shopping","expense"),("Bills","expense"),("Health","expense"),("Education","expense"),("Entertainment","expense"),("Rent","expense"),("Salary","income"),("Other","expense")]:
        if not db.scalar(select(Category).where(Category.name==name)):db.add(Category(name=name,kind=kind))
    # Local college demo user only; change or remove before production deployment.
    if not db.scalar(select(User).where(User.email=="demo@smartspend.local")):
        db.add(User(name="Demo User",email="demo@smartspend.local",password_hash=hash_password("demo1234")))
    db.commit()
    if os.getenv("SEED_DEMO_DATA","").lower()=="true":
        try:
            from seed_demo import seed_demo_data
        except ImportError:
            from backend.seed_demo import seed_demo_data
        seed_demo_data(db)
    db.close()
def txout(t):return {"id":t.id,"description":t.description,"merchant":t.merchant,"amount":str(t.amount),"kind":t.kind,"category":t.category.name if t.category else "Other","transaction_date":t.transaction_date.isoformat(),"payment_method":t.payment_method}
@app.get("/health")
def health_root():return {"status":"ok"}
@app.get("/api/health")
def health():return {"status":"ok","database":"PostgreSQL" if os.getenv("DATABASE_URL") else "SQLite"}
@app.post("/api/auth/register")
def register(p:RegisterIn,db:Session=Depends(get_db)):
    email=p.email.strip().lower()
    if db.scalar(select(User).where(User.email==email)):raise HTTPException(400,"Email already registered")
    u=User(name=p.name.strip(),email=email,password_hash=hash_password(p.password))
    db.add(u);db.commit();db.refresh(u)
    return {"token":create_token(u.id,u.email),"user":{"id":u.id,"name":u.name,"email":u.email}}
@app.post("/api/auth/login")
def login(p:LoginIn,db:Session=Depends(get_db)):
    email=p.email.strip().lower()
    u=db.scalar(select(User).where(User.email==email))
    if not u or not verify_password(p.password,u.password_hash):raise HTTPException(401,"Invalid email or password")
    return {"token":create_token(u.id,u.email),"user":{"id":u.id,"name":u.name,"email":u.email}}
@app.get("/api/auth/me")
def me(user:User=Depends(get_current_user)):return {"id":user.id,"name":user.name,"email":user.email}
@app.get("/api/categories")
def cats(db:Session=Depends(get_db)):return [{"id":c.id,"name":c.name,"kind":c.kind} for c in db.scalars(select(Category).order_by(Category.name)).all()]
@app.get("/api/dashboard/summary")
def summary(db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    rows=db.scalars(select(Transaction)).all(); inc=sum((t.amount for t in rows if t.kind=="income"),Decimal("0")); exp=sum((t.amount for t in rows if t.kind=="expense"),Decimal("0")); m=date.today().strftime("%Y-%m")
    month=sum((t.amount for t in rows if t.kind=="expense" and t.transaction_date.strftime("%Y-%m")==m),Decimal("0"))
    return {"total_income":str(inc),"total_expenses":str(exp),"balance":str(inc-exp),"monthly_expenses":str(month),"transaction_count":len(rows)}
@app.get("/api/transactions")
def transactions(search:str="",db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    rows=db.scalars(select(Transaction).order_by(Transaction.transaction_date.desc(),Transaction.id.desc())).all()
    if search:rows=[t for t in rows if search.lower() in (t.description+" "+(t.merchant or "")+" "+(t.category.name if t.category else "")).lower()]
    return [txout(t) for t in rows]
@app.post("/api/transactions")
def add_tx(p:TxIn,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    c=db.scalar(select(Category).where(Category.name==p.category))
    if not c:c=Category(name=p.category,kind=p.kind);db.add(c);db.flush()
    t=Transaction(description=p.description,amount=p.amount,kind=p.kind,category_id=c.id,transaction_date=p.transaction_date,merchant=p.merchant,payment_method=p.payment_method)
    db.add(t);db.commit();db.refresh(t)
    if t.kind=="expense":
        for b in db.scalars(select(Budget).where(Budget.month==t.transaction_date.strftime("%Y-%m"))).all():
            if b.category_id is None or b.category_id==c.id:
                alltx=db.scalars(select(Transaction)).all(); used=sum((x.amount for x in alltx if x.kind=="expense" and x.transaction_date.strftime("%Y-%m")==b.month and (b.category_id is None or x.category_id==b.category_id)),Decimal("0"))
                if used>=b.amount*Decimal(b.threshold)/100:db.add(Notification(title="Budget threshold reached",message=f"{b.name}: ₹{used:.2f} of ₹{b.amount:.2f} used."))
        db.commit()
    return txout(t)
@app.delete("/api/transactions/{tid}")
def del_tx(tid:int,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    t=db.get(Transaction,tid)
    if not t:raise HTTPException(404,"Transaction not found")
    db.delete(t);db.commit();return {"deleted":True}
@app.get("/api/budgets")
def get_budgets(db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    alltx=db.scalars(select(Transaction)).all()
    all_cats=db.scalars(select(Category)).all()
    cat_by_id={c.id:c.name for c in all_cats}
    out=[]
    for b in db.scalars(select(Budget)).all():
        cid=b.category_id
        cname=cat_by_id.get(cid) if cid is not None else None
        if cid is None:
            bname=b.name.lower()
            for c in all_cats:
                if c.name.lower() in bname:
                    cid=c.id; cname=c.name; break
        used=sum((x.amount for x in alltx if x.kind=="expense" and x.transaction_date.strftime("%Y-%m")==b.month and (cid is None or x.category_id==cid)),Decimal("0"))
        out.append({"id":b.id,"name":b.name,"amount":str(b.amount),"month":b.month,"category":cname or "Overall","used":str(used),"percent":round(float(used/b.amount*100),1)})
    return out
@app.post("/api/budgets")
def add_budget(p:BudgetIn,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    if not p.name.strip():raise HTTPException(400,"Budget name is required")
    c=None
    if p.category:
        c=db.scalar(select(Category).where(Category.name==p.category))
        if not c:raise HTTPException(400,f"Unknown category: {p.category}")
    b=Budget(name=p.name.strip(),amount=p.amount,month=p.month,threshold=p.threshold,category_id=c.id if c else None);db.add(b);db.commit();db.refresh(b);return {"id":b.id}
@app.get("/api/goals")
def get_goals(db:Session=Depends(get_db),_:User=Depends(get_current_user)):return [{"id":g.id,"name":g.name,"target_amount":str(g.target_amount),"saved_amount":str(g.saved_amount),"percent":round(float(g.saved_amount/g.target_amount*100),1)} for g in db.scalars(select(SavingsGoal)).all()]
@app.post("/api/goals")
def add_goal(p:GoalIn,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    g=SavingsGoal(name=p.name,target_amount=p.target_amount,saved_amount=p.saved_amount);db.add(g);db.commit();db.refresh(g);return {"id":g.id}
@app.get("/api/notifications")
def get_notifications(db:Session=Depends(get_db),_:User=Depends(get_current_user)):return [{"id":n.id,"title":n.title,"message":n.message,"read":n.read} for n in db.scalars(select(Notification).order_by(Notification.id.desc())).all()]
@app.post("/api/ai/chat")
def chat(p:ChatIn,db:Session=Depends(get_db),_:User=Depends(get_current_user)):return run_agent_workflow(p.message,db)
@app.post("/api/ai/categorise")
def categorise(p:dict,_:User=Depends(get_current_user)):return {"category":suggest_category(str(p.get("description",""))),"requires_confirmation":True}
@app.get("/api/analytics/categories")
def analytics(db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    totals={}
    for t in db.scalars(select(Transaction)).all():
        if t.kind=="expense":
            k=t.category.name if t.category else "Other";totals[k]=totals.get(k,Decimal("0"))+t.amount
    total_exp=sum(totals.values(),Decimal("0"))
    return [{"category":k,"amount":f"{v:.2f}","percent":round(float(v/total_exp*100),1) if total_exp>0 else 0.0} for k,v in sorted(totals.items(),key=lambda x:x[1],reverse=True)]
@app.post("/api/demo/seed")
def seed(db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    if db.scalar(select(Transaction.id).limit(1)):return {"message":"Data already exists; seed skipped."}
    rows=[("Monthly salary",25000,"income","Salary",1),("Groceries",1850,"expense","Food",2),("Petrol",1200,"expense","Transport",3),("Electricity bill",1450,"expense","Bills",5),("Restaurant dinner",680,"expense","Food",7),("Course books",950,"expense","Education",9),("Online shopping",2100,"expense","Shopping",11),("Medicine",430,"expense","Health",13),("Movie ticket",350,"expense","Entertainment",15)]
    for desc,amt,kind,cat,day in rows:
        c=db.scalar(select(Category).where(Category.name==cat));db.add(Transaction(description=desc,amount=Decimal(str(amt)),kind=kind,category_id=c.id,transaction_date=date(2026,12,day),payment_method="UPI"))
    db.commit();return {"message":"Demo data inserted","count":len(rows)}
@app.get("/")
def root():return {"name":"SmartSpend AI","docs":"/docs"}
