from pathlib import Path
import pandas as pd,joblib
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.ensemble import IsolationForest
root=Path(__file__).resolve().parents[1];csv=root/"dataset"/"synthetic_transactions.csv"
if not csv.exists():raise SystemExit("Run python dataset/generate_dataset.py first.")
df=pd.read_csv(csv);df=df[df.type=="expense"]
Xtr,Xte,ytr,yte=train_test_split(df.description,df.category,test_size=.2,random_state=42,stratify=df.category)
model=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2))),("clf",LogisticRegression(max_iter=1000))]);model.fit(Xtr,ytr)
print(classification_report(yte,model.predict(Xte),zero_division=0))
joblib.dump(model,root/"models"/"category_model.joblib")
iso=IsolationForest(contamination=.02,random_state=42).fit(df[["amount"]]);joblib.dump(iso,root/"models"/"anomaly_model.joblib")
print("Baseline models saved.")
