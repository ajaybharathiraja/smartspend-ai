import csv,random
from datetime import date,timedelta
from pathlib import Path
random.seed(42)
cats={"Food":["Groceries","Restaurant lunch","Coffee"],"Transport":["Petrol","Bus pass","Taxi"],"Shopping":["Clothes","Online purchase"],"Bills":["Electricity bill","Internet bill"],"Health":["Pharmacy","Doctor visit"],"Education":["Books","Course fee"],"Entertainment":["Movie","Music subscription"],"Rent":["Monthly rent"]}
out=Path(__file__).with_name("synthetic_transactions.csv")
with out.open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["transaction_id","user_id","date","description","amount","type","category","payment_method"])
 for i in range(10000):
  day=date(2026,1,1)+timedelta(days=random.randrange(365));user=f"U{random.randint(1,20):03d}"
  if random.random()<.12:desc,amt,kind,cat="Monthly salary",round(random.uniform(8000,60000),2),"income","Salary"
  else:cat=random.choice(list(cats));desc=random.choice(cats[cat]);amt,kind=round(random.uniform(50,7000),2),"expense"
  w.writerow([f"T{i+1:05d}",user,day.isoformat(),desc,amt,kind,cat,random.choice(["UPI","Card","Cash","Bank"])])
print("Generated 10,000 synthetic transactions:",out)
