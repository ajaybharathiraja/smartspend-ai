import re
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import select
from .models import Transaction, Budget, SavingsGoal, Category
AGENTS=["Expense Agent","Budget Agent","Analysis Agent","Prediction Agent","Anomaly Agent","Report Agent"]

def _detect_category(q: str, db) -> Category | None:
    cats = db.scalars(select(Category)).all()
    for c in cats:
        if c.name.lower() in q:
            return c
    aliases = {"healthcare": "Health", "groceries": "Food", "fuel": "Transport"}
    for alias, target in aliases.items():
        if alias in q:
            for c in cats:
                if c.name.lower() == target.lower():
                    return c
    return None

def _detect_period(q: str, today: date) -> tuple[str, date, date] | None:
    if "today" in q:
        return ("today", today, today)
    if "this month" in q:
        start = today.replace(day=1)
        return ("this month", start, today)
    if "last month" in q:
        first_this = today.replace(day=1)
        last_prev = first_this - timedelta(days=1)
        start_prev = last_prev.replace(day=1)
        return ("last month", start_prev, last_prev)
    if "this year" in q:
        start = date(today.year, 1, 1)
        return ("this year", start, today)
    return None
def suggest_category(text):
    s=text.lower()
    rules={
        "Food":["groceries","grocery","supermarket","milk","vegetables","fruits","swiggy","zomato","food","restaurant","cafe","coffee","lunch","dinner"],
        "Transport":["petrol","diesel","fuel","uber","ola","rapido","metro","bus","train","auto","parking","toll","flight","hotel","trip","travel"],
        "Shopping":["amazon","flipkart","myntra","clothes","shoes","shopping","purchase"],
        "Bills":["electricity","water bill","internet","broadband","mobile recharge","recharge","dth","gas bill","bill"],
        "Education":["course","tuition","books","book","college fees","exam fees","college"],
        "Health":["pharmacy","medicine","hospital","doctor","clinic"],
        "Entertainment":["movie","netflix","spotify","game","concert","music"],
        "Rent":["house rent","rent","lease"],
    }
    for cat,words in rules.items():
        if any(w in s for w in words): return cat
    return "Other"
def run_agent_workflow(message,db):
    q=message.lower().strip()
    if re.search(r"\b(hi|hello|hey|vanakkam)\b", q):
        return {"agent":"Analysis Agent","answer":"Hello! I'm the SmartSpend AI assistant. You can ask me about: food spending this month, my income, how can I save money, budget status, predict next month, unusual transactions, savings goals, or suggest category for groceries."}
    if any(w in q for w in ["help","what can you do"]):
        return {"agent":"Analysis Agent","answer":"Supported questions: (1) Category & period spending (e.g. 'How much did I spend on food this month?'), (2) Income ('What is my income?'), (3) Savings advice ('How can I save money?'), (4) Budgets ('Check my budget'), (5) Forecasts ('Predict next month'), (6) Anomalies ('Find unusual transactions'), (7) Category suggestions ('Suggest category for groceries')."}
    tx=db.scalars(select(Transaction)).all()
    expenses=[x for x in tx if x.kind=="expense"]
    income=[x for x in tx if x.kind=="income"]
    if any(w in q for w in ["categor","classify"]) and not any(w in q for w in ["spend more","spend most","spent most","spent more","top category","highest spending","most spent","largest category","biggest category"]):
        c=suggest_category(message); return {"agent":"Expense Agent","answer":f"Suggested category: {c}. Review before saving.","category":c}
    cat_match = _detect_category(q, db)
    period_match = _detect_period(q, date.today())
    if any(w in q for w in ["save money","saving money","savings advice","can save"]):
        total_i=sum((x.amount for x in income),Decimal("0"))
        total_e=sum((x.amount for x in expenses),Decimal("0"))
        net=total_i-total_e
        rate=float(net/total_i*100) if total_i>0 else 0.0
        cat_totals={}
        for x in expenses:
            cname=x.category.name if x.category else "Other"
            cat_totals[cname]=cat_totals.get(cname,Decimal("0"))+x.amount
        top_cats=sorted(cat_totals.items(),key=lambda item:item[1],reverse=True)[:3]
        top_str=", ".join(f"{k} (₹{v:.2f})" for k,v in top_cats) if top_cats else "none"
        flex_order=["Shopping","Entertainment","Food","Transport"]
        flex=[(k,cat_totals[k]) for k in flex_order if k in cat_totals and cat_totals[k]>0]
        if flex:
            target_cat,target_amt=max(flex,key=lambda item:(item[1],-flex_order.index(item[0])))
            save_10=target_amt*Decimal("0.10")
            advice_str=f"Reducing {target_cat} by 10% would save about ₹{save_10:.2f}."
        else:
            advice_str="No flexible categories (Shopping, Entertainment, Food, Transport) have recorded expenses yet to suggest a reduction."
        goals=db.scalars(select(SavingsGoal)).all()
        goal_str=" ".join(f"Goal '{g.name}': ₹{g.saved_amount:.2f} of ₹{g.target_amount:.2f}." for g in goals) if goals else ""
        return {"agent":"Analysis Agent","answer":f"Income: ₹{total_i:.2f}, Expenses: ₹{total_e:.2f}, Net saved: ₹{net:.2f} (savings rate: {rate:.1f}%). Top categories: {top_str}. {advice_str} {goal_str}".strip()}
    if "income" in q:
        if period_match:
            label, start_d, end_d = period_match
            inc_f=[x for x in income if start_d<=x.transaction_date<=end_d]
            tot=sum((x.amount for x in inc_f),Decimal("0"))
            return {"agent":"Analysis Agent","answer":f"Recorded income {label}: ₹{tot:.2f} across {len(inc_f)} transaction(s)."}
        total_i=sum((x.amount for x in income),Decimal("0"))
        by_m={}
        for x in income:
            m=x.transaction_date.strftime("%Y-%m")
            by_m[m]=by_m.get(m,Decimal("0"))+x.amount
        m_str=", ".join(f"{m}: ₹{v:.2f}" for m,v in sorted(by_m.items()))
        return {"agent":"Analysis Agent","answer":f"Total recorded income: ₹{total_i:.2f}."+(f" By month: {m_str}." if m_str else "")}
    if any(w in q for w in ["spend more","spend most","spent most","spent more","top category","highest spending","most spent","largest category","biggest category"]):
        filtered = expenses
        if period_match:
            _, start_d, end_d = period_match
            filtered = [x for x in filtered if start_d <= x.transaction_date <= end_d]
        if not filtered:
            return {"agent":"Analysis Agent","answer":"No expense records found to rank categories."}
        cat_totals={}
        for x in filtered:
            cname=x.category.name if x.category else "Other"
            cat_totals[cname]=cat_totals.get(cname,Decimal("0"))+x.amount
        total_e=sum(cat_totals.values(),Decimal("0"))
        top3=sorted(cat_totals.items(),key=lambda item:item[1],reverse=True)[:3]
        parts=[f"{k}: ₹{v:.2f} ({float(v/total_e*100):.1f}%)" for k,v in top3]
        period_str=f" ({period_match[0]})" if period_match else ""
        return {"agent":"Analysis Agent","answer":f"Top spending categories{period_str}: " + ", ".join(parts) + "."}
    if any(w in q for w in ["budget","limit"]) or ("spent" in q and not cat_match and not period_match):
        budgets=db.scalars(select(Budget)).all()
        if not budgets:return {"agent":"Budget Agent","answer":"No budgets yet. Create one in the Budgets page."}
        all_cats=db.scalars(select(Category)).all()
        def _budget_cat_id(b):
            if b.category_id is not None:
                return b.category_id
            bname=b.name.lower()
            for c in all_cats:
                if c.name.lower() in bname:
                    return c.id
            return None
        target_budgets=[b for b in budgets if _budget_cat_id(b)==cat_match.id] if cat_match else budgets
        if not target_budgets:
            target_budgets=budgets
        out=[]
        for b in target_budgets:
            cid=_budget_cat_id(b)
            used=sum((x.amount for x in expenses if x.transaction_date.strftime("%Y-%m")==b.month and (cid is None or x.category_id==cid)),Decimal("0"))
            out.append(f"{b.name}: ₹{used:.2f} of ₹{b.amount:.2f} ({float(used/b.amount*100):.0f}%).")
        return {"agent":"Budget Agent","answer":" ".join(out)}
    if any(w in q for w in ["predict","forecast","next month"]):
        months=max(1,len(set(x.transaction_date.strftime("%Y-%m") for x in expenses)))
        total=sum((x.amount for x in expenses),Decimal("0"))
        return {"agent":"Prediction Agent","answer":f"Historical average baseline: about ₹{total/months:.2f} per month. This is a rough estimate, not a guarantee."}
    if any(w in q for w in ["unusual","anomal","large transaction"]):
        if not expenses:return {"agent":"Anomaly Agent","answer":"No expense records to inspect."}
        vals=[float(x.amount) for x in expenses]; avg=sum(vals)/len(vals)
        count=sum(1 for x in expenses if float(x.amount)>max(avg*2.5,avg+1000))
        return {"agent":"Anomaly Agent","answer":f"{count} unusually large transaction(s) flagged for review. This is not a fraud determination."}
    if any(w in q for w in ["saving","goal"]):
        goals=db.scalars(select(SavingsGoal)).all()
        return {"agent":"Report Agent","answer":" ".join(f"{g.name}: ₹{g.saved_amount:.2f} saved of ₹{g.target_amount:.2f}." for g in goals) if goals else "No savings goals created yet."}
    if cat_match or (period_match and any(w in q for w in ["spend","spent","expense","cost","paid","how much","total"])):
        filtered = expenses
        if cat_match:
            filtered = [x for x in filtered if x.category_id == cat_match.id]
        if period_match:
            label, start_d, end_d = period_match
            filtered = [x for x in filtered if start_d <= x.transaction_date <= end_d]
        total = sum((x.amount for x in filtered), Decimal("0"))
        count = len(filtered)
        cat_part = f" on {cat_match.name}" if cat_match else ""
        period_part = f" {period_match[0]}" if period_match else ""
        tx_word = "transaction" if count == 1 else "transactions"
        if count == 0:
            return {"agent":"Analysis Agent","answer":f"You spent ₹0.00{cat_part}{period_part} (0 matching transactions)."}
        return {"agent":"Analysis Agent","answer":f"You spent ₹{total:.2f}{cat_part}{period_part} across {count} {tx_word}."}
    if any(w in q for w in ["summary","overview","total","analyse","analyze","expense","net","balance"]):
        total_e=sum((x.amount for x in expenses),Decimal("0")); total_i=sum((x.amount for x in income),Decimal("0"))
        return {"agent":"Analysis Agent","answer":f"Recorded income: ₹{total_i:.2f}. Recorded expenses: ₹{total_e:.2f}. Net: ₹{total_i-total_e:.2f}. Totals cover all stored dates."}
    return {"agent":"Analysis Agent","answer":"I didn't understand that request. Try asking about: food spending this month, my income, how can I save money, check my budget, predict next month, unusual transactions, or suggest category for groceries."}
