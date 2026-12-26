import pandas as pd
from pathlib import Path

df = pd.read_csv(Path("data") / "customer_churn_records.csv", sep = ",")

# Menghitung rasio dan rata-rata
jumlah_customer = df["CustomerId"].nunique()
total_balance = df["Balance"].sum()
jumlah_balance_nol = (df["Balance"] == 0).sum()
rata2_balance = total_balance / jumlah_customer
rasio_balance_nol = (df["Balance"] == 0).mean()
rata2_age = df["Age"].mean()
rata2_creditscore = df["CreditScore"].mean()

print(f"Banyak Customer\t: {jumlah_customer}")
print(f"Total Saldo\t: {total_balance}")
print(f"Rata-rata saldo\t: {rata2_balance:,.0f}")

print(f"\nJumlah saldo 0\t: {jumlah_balance_nol}")
print(f"Rasio saldo 0\t: {rasio_balance_nol:.1%}")
# 36.2% customer memiliki saldo 0 di rekeningnya, 
# hal ini kemungkinan bisa juga dikarenakan customer tersebut meninggalkan bank (churn)

print(f"\nRata-rata usia\t: {rata2_age:,.0f}")
print(f"Rata-rata credit score\t: {rata2_creditscore:,.1f}")
# Rata2 skor kredit customer dari bank di ketiga negara masih di tingkat cukup bagus
print()

# Kelompokkan berdasarkan geografi, usia, jangka waktu (Tenure)
per_geography = (
    df.groupby("Geography")
    .agg(
        customer = ("CustomerId", "count"),
        total_balance = ("Balance", "sum"),
        rata2_balance = ("Balance", "mean"),
        rata2_creditscore = ("CreditScore", "mean"),
    )
    .sort_values("total_balance", ascending = False)
)
print(per_geography)
# Hasil: Total saldo negara Prancis lebih besar karena memiliki jumlah customer terbanyak, 
# sedangkan menurut rata2 saldo, Jerman memiliki customer yang lebih berada dibandingkan kedua negara lainnya
# dengan rata2 skor kredit yang tidak jauh berbeda
print()

per_geography["porsi_per_negara"] = per_geography["total_balance"] / per_geography["total_balance"].sum()
per_geography["porsi_per_customer"] = per_geography["customer"] / per_geography["customer"].sum()
per_geography["rasio"] = per_geography["porsi_per_negara"] / per_geography["porsi_per_customer"]
tabel_rasio = per_geography[["porsi_per_negara", "porsi_per_customer", "rasio"]]
print(tabel_rasio)
# Hasil: Jerman memiliki rasio saldo per customer tertinggi, 
# artinya rata2 saldo di Jerman sekitar ((1.565-1) x 100%) 56,5% lebih tinggi dibandingkan rata-rata saldo seluruh nasabah bank
print()

# Kelompokkan usia dalam rentang 
df["kelompok_usia"] = pd.cut(
    df["Age"],
    bins = [17, 30, 40, 50, 60, 100],
    labels = ["18-30", "31-40", "41-50", "51-60", "61+"],
)

per_age = (
    df.groupby("kelompok_usia")
    .agg(
    customer = ("CustomerId", "count"),
    rata2_balance= ("Balance", "mean"),
    rata2_creditscore = ("CreditScore", "mean"),
    )
)
print(per_age)
# Hasil: Rentang usia 51-60 tahun memiliki rata2 saldo tertinggi, meskipun bukan dengan jumlah customer terbanyak,
# tetapi memiliki rata2 skor kredit terendah dibandingkan rentang usia lainnya
print()

per_tenure = (
    df.groupby("Tenure")
    .agg(
        customer = ("CustomerId", "count"),
        total_balance = ("Balance", "sum"),
        rata2_balance = ("Balance", "mean"),
    )
    .sort_values("total_balance", ascending=False)
)
print(per_tenure)
# Hasil: Customer yang lebih lama memiliki jumlah saldo yang lebih kecil 
# dibandingkan dengan customer yang baru memiliki rekening di bank. pada rata2 saldo, meskipun jumlahnya sedikit,
# customer baru (< 1 tahun) memiliki rata2 saldo terbesar (79.878).
print()

# Buat tabel silang
tabel1 = df.pivot_table(
    index = "Geography",
    columns = "NumOfProducts",
    values = "CustomerId",
    aggfunc = "count",
)
print(tabel1)
print()

tabel2 = df.pivot_table(
    index = "Geography",
    columns = "NumOfProducts",
    values = "Balance",
    aggfunc = "mean",
)
print(tabel2)
print()

'''
Prancis memiliki customer dengan pembelian 1 produk terbanyak (2514) dan rata2 saldo tetinggi diantara kelompok jumlah produk prancis (90.978).
Customer dengan jumlah pembelian 4 produk hanya 29 orang, tetapi memiliki rata2 saldo tertinggi kedua di kelompoknya (71.363).
Jerman memiliki rata2 saldo tertinggi, meskipun jumlah customernya lebih sedikit dari Prancis. 
Di Spanyol dan Prancis, customer yang melakukan pembelian 2 produk justru memiliki saldo terendah di antara kelompok produk di dalam negaranya.
Pembelian 4 produk memiliki jumlah customer terendah di antara kelompok produk lainnya.
'''
df["saldo_nol"] = df["Balance"] == 0
jumlah_saldo_nol = (
    df.groupby(["Geography", "NumOfProducts"])["saldo_nol"]
    .sum()
)
print(jumlah_saldo_nol)
'''
Berdasarkan hasil, pada pembelian 2 produk, Prancis dan Spanyol memiliki jumlah Customer yang cukup banyak,
tetapi memiliki rata2 saldo terendah karena banyak customer yang memiliki saldo 0, yaitu 1739 di Prancis dan 861 orang di Spanyol.
'''
print()

tabel3 = df.pivot_table(
    index = "kelompok_usia",
    columns = "Gender",
    values = "Balance",
    aggfunc = "mean",
)
print(tabel3)
print()

tabel4 = df.pivot_table(
    index = "kelompok_usia",
    columns = "Gender",
    values = "CustomerId",
    aggfunc = "count",
)
print(tabel4)
print()
'''
Baik female maupun male, rata2 saldo menaik hingga rentang usia 51-60 dan menurun saat usia 61+.
Rata2 saldo male lebih tinggi dari female pada usia 18 hingga 50 tahun, sedangkan di rentang usia 51-60
female memiliki rata2 saldo lebih besar. Pada usia 61+ rata2 saldo female dan male tidak jauh berbeda (75.646 dan 75.825).

Customer terbanyak berada pada rentang usia 31-40 tahun, sedangkan pada usia 61+ lebih sedikit, baik male maupun female.
Meskipun memiliki rata2 saldo tertinggi, jumlah customer pada usia 51-60 female hanya sebanyak 391 orang.
'''
# TOP Tenure
top_tenure = (
    df.groupby("Tenure")
    ["Balance"].sum()
    .nlargest(5)
)
print(top_tenure) # Customer yang sudah sekian tahun yang memiliki saldo terbanyak.
print()

# Porsi berdasarkan geografi
print(df["Geography"].value_counts(normalize=True)) # Sama dengan porsi_per_customer

# Membuat tabel csv
folder = Path("tabel analisis")

per_geography.to_csv(folder / "per_geography.csv")
per_age.to_csv(folder / "per_age.csv")
per_tenure.to_csv(folder / "per_tenure.csv")
tabel_rasio.to_csv(folder / "rasio_geography.csv")
tabel1.to_csv(folder / "pivot_geoprod_cust.csv")
tabel2.to_csv(folder / "pivot_geoprod_balance.csv")
tabel3.to_csv(folder / "pivot_agegen_balance.csv")
tabel4.to_csv(folder / "pivot_agegen_cust.csv")
jumlah_saldo_nol.to_csv(folder / "saldo_nol_geography.csv")