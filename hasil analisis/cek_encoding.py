import pandas as pd
from pathlib import Path

# Baca dengan UTF-8
df = pd.read_csv(Path("data") / "customer_churn_records.csv", encoding='utf-8')
print(df['Surname'].head(10)) # Masih terdapat nama 'H?'

# Cek data
cek_surname_utf8 = df[df["Surname"].str.contains(r"[^a-zA-Z\s'-]", na=False)]
print("\nTotal baris yang terdampak:", len(cek_surname_utf8)) # 92, tetap dan tidak berubah

# Cek dengan 'latin-1'
df1 = pd.read_csv(Path("data") / "customer_churn_records.csv", encoding='latin-1')
print(df1['Surname'].head(10)) # Masih terdapat nama 'H?'

# Cek data
cek_surname_latin = df1[df1["Surname"].str.contains(r"[^a-zA-Z\s'-]", na=False)]
print("\nTotal baris yang terdampak:", len(cek_surname_latin)) # 92

# Nama-nama di atas sudah ada di dalam dataset asli sehingga bukan kesalahan encoding python
# Nama dibiarkan karena tidak terlalu berpengaruh terhadap analisis