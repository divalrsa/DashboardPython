import pandas as pd
from pathlib import Path

df = pd.read_csv(Path("data") / "customer_churn_records.csv", sep = ",")

jumlah_customer = df["CustomerId"].nunique()
total_balance = df["Balance"].sum()
jumlah_balance_notzero = (df["Balance"] != 0).sum()
rata2_balance_notzero = total_balance/jumlah_balance_notzero
multiproduct = (df["NumOfProducts"] >= 2).sum()
rasio_product = multiproduct/jumlah_customer

print("Rata-rata saldo nasabah dengan saldo:", rata2_balance_notzero)
print("Rasio product lebih dari 1:", rasio_product)
print()

per_geo = (
    df.assign(
        saldo_nol = df["Balance"] == 0,
        saldo_notzero = df["Balance"].where(df["Balance"] > 0),
    )
    .groupby("Geography")
    .agg(
        rasio_saldo_nol = ("saldo_nol", "mean"),
        rata2_saldo_notzero = ("saldo_notzero", "mean"),
        rata2_balance = ("Balance", "mean"),
    )
)
# Jerman tidak memiliki nasabah dengan saldo nol
print(per_geo)

# Kelompokkan usia dalam rentang 
df["kelompok_usia"] = pd.cut(
    df["Age"],
    bins = [17, 30, 40, 50, 60, 100],
    labels = ["18-30", "31-40", "41-50", "51-60", "61+"],
)

# Analisis peluang banyak nasabah per negara yang bisa ditawari produk

# Tetapkan target, yaitu nasabah dengan 1 produk (terdapat peluang untuk ditawari produk lebih)
# dan dengan saldo > 0dengan asumsi nasabah masih memakai rekeningnya
target = (df["NumOfProducts"] == 1) & (df["Balance"] > 0)

segmen = (
    df.assign(target=target, saldo_target=df["Balance"].where(target))
    .groupby(["Geography", "kelompok_usia"], observed=True)
    .agg(
        customer=("CustomerId", "count"),
        jumlah_target=("target", "sum"),
        rasio_target=("target", "mean"),
        rata2_saldo_target=("saldo_target", "mean"),
    )
    .sort_values("jumlah_target", ascending=False)
)

print(segmen.head(10))

# Membuat tabel csv
folder = Path("tabel analisis")
per_geo.to_csv(folder / "saldo_taknol_per_geo.csv")
segmen.to_csv(folder / "target_customer.csv")