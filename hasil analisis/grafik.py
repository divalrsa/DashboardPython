from pathlib import Path

import pandas as pd
import plotly.express as px

BIRU, JINGGA = "#2E86AB", "#D97706"
USIA = ["18-30", "31-40", "41-50", "51-60", "61+"]
URUT = {"kelompok_usia": USIA}
LABEL = {"kelompok_usia": "Kelompok usia", "CreditScore": "Credit score",
        "Balance": "Rata-rata saldo", "jumlah_target": "Jumlah target", "saldo_nol": "Saldo nol"}


def muat_data():
    df = pd.read_csv(Path(__file__).parent / "data" / "customer_churn_records.csv")
    df["kelompok_usia"] = pd.cut(df["Age"], [0, 30, 40, 50, 60, float("inf")],
                                labels=USIA).astype(str)
    df["saldo_nol"] = df["Balance"] == 0
    df["target"] = (df["NumOfProducts"] == 1) & (df["Balance"] > 0)
    return df

def rapikan(fig):
    fig.update_layout(separators=",.", margin=dict(l=10, r=10, t=50, b=10),
                    legend_title_text="")
    return fig

def nasabah_negara(d):
    t = d.groupby("Geography").size().reset_index(name="Jumlah nasabah")
    return rapikan(px.bar(t, x="Geography", y="Jumlah nasabah", text_auto=True,
                        title="Nasabah per negara",
                        color_discrete_sequence=[BIRU]))

def porsi_negara(d):
    g = d.groupby("Geography").agg(n=("CustomerId", "count"),
                                s=("Balance", "sum"))
    total = g["s"].sum()
    porsi = pd.DataFrame({"Nasabah": g["n"] / g["n"].sum(),
                        "Saldo": g["s"] / total if total else 0})
    fig = px.bar(porsi, barmode="group", title="Porsi nasabah vs saldo",
                color_discrete_sequence=[BIRU, JINGGA])
    fig.update_yaxes(tickformat=".0%", title="Porsi dari total")
    fig.update_xaxes(title="Negara")
    return rapikan(fig)

def rasio_saldo_nol(d):
    t = d.groupby("Geography", as_index=False)["saldo_nol"].mean()
    fig = px.bar(t, x="Geography", y="saldo_nol", text_auto=".1%",
                title="Rasio saldo nol per negara", labels=LABEL,
                color_discrete_sequence=[BIRU])
    fig.update_yaxes(title="Rasio saldo nol", tickformat=".0%",
                    rangemode="tozero")
    fig.update_xaxes(title="Negara")
    return rapikan(fig)

def sebaran_saldo(d):
    fig = px.histogram(d, x="Balance", nbins=40, title="Sebaran saldo",
                    color_discrete_sequence=[BIRU])
    fig.update_xaxes(title="Saldo", tickformat=",.0f", tickangle=-45,
                    dtick=50_000)
    fig.update_yaxes(title="Jumlah nasabah")
    return rapikan(fig)

def peta_saldo_nol(d):
    m = d.pivot_table(index="Geography", columns="NumOfProducts",
                    values="saldo_nol", aggfunc="mean")
    fig = px.imshow(m * 100, text_auto=".1f", aspect="auto",
                    color_continuous_scale="Blues",
                    title="Saldo nol (%) per negara dan jumlah produk")
    fig.update_xaxes(type="category", title="Jumlah produk")
    fig.update_yaxes(title="Negara")
    fig.update_traces(hovertemplate=(
        "Jumlah produk: %{x}<br>"
        "Negara: %{y}<br>"
        "Saldo nol: %{z:.1f}%<extra></extra>"))
    return rapikan(fig)

def usia_gender(d):
    fig = px.histogram(
        d, x="kelompok_usia", color="Gender", barmode="group",
        category_orders=URUT, labels=LABEL,
        title="Nasabah per usia dan gender",
        color_discrete_sequence=[BIRU, JINGGA])
    fig.update_yaxes(title="Jumlah nasabah")
    return rapikan(fig)

def credit_usia(d):
    return rapikan(px.box(d, x="kelompok_usia", y="CreditScore",
                        category_orders=URUT, labels=LABEL,
                        title="Credit score per usia",
                        color_discrete_sequence=[BIRU]))

def saldo_usia(d):
    t = d.groupby("kelompok_usia", as_index=False)["Balance"].mean()
    fig = px.line(t, x="kelompok_usia", y="Balance", markers=True,
                category_orders=URUT, labels=LABEL,
                title="Rata-rata saldo per usia",
                color_discrete_sequence=[BIRU])
    fig.update_yaxes(tickformat=",.0f")
    return rapikan(fig)

def sebaran_tenure(d):
    t = d.groupby("Tenure").size().reset_index(name="Jumlah Nasabah")
    return rapikan(px.bar(t, x="Tenure", y="Jumlah Nasabah", title="Sebaran tenure",
                        color_discrete_sequence=[BIRU]))

def tabel_segmen(d):
    d = d.assign(saldo_target=d["Balance"].where(d["target"]))
    return d.groupby(["Geography", "kelompok_usia"], as_index=False).agg(
        customer=("CustomerId", "count"), jumlah_target=("target", "sum"),
        rasio_target=("target", "mean"),
        rata2_saldo_target=("saldo_target", "mean"))

def peta(d, baris, kolom, nilai, fungsi, judul, format_angka=",.0f"):
    m = d.pivot_table(index=baris, columns=kolom, values=nilai,
                    aggfunc=fungsi)
    if baris == "kelompok_usia":
        m = m.reindex([u for u in USIA if u in m.index])
    fig = px.imshow(m, text_auto=format_angka, aspect="auto",
                    color_continuous_scale="Blues", title=judul)
    nama = {"kelompok_usia": "Kelompok usia", "Geography": "Negara",
            "NumOfProducts": "Jumlah produk"}
    fig.update_xaxes(type="category", title=nama.get(kolom, kolom))
    fig.update_yaxes(title=nama.get(baris, baris))
    isi = "Jumlah nasabah" if fungsi == "count" else "Rata-rata saldo"
    fig.update_traces(hovertemplate=(
        f"{nama.get(kolom, kolom)}: %{{x}}<br>"
        f"{nama.get(baris, baris)}: %{{y}}<br>"
        f"{isi}: %{{z:,.0f}}<extra></extra>"))
    return rapikan(fig)

def saldo_tenure(d):
    t = d.groupby("Tenure", as_index=False)["Balance"].mean()
    fig = px.line(t, x="Tenure", y="Balance", markers=True,
                title="Rata-rata saldo per tenure",
                color_discrete_sequence=[BIRU])
    fig.update_yaxes(title="Rata-rata saldo", tickformat=",.0f")
    return rapikan(fig)

def tabel_negara(d):
    t = d.assign(positif=d["Balance"].where(d["Balance"] > 0)).groupby(
        "Geography").agg(
        customer=("CustomerId", "count"), total_balance=("Balance", "sum"),
        rata2_balance=("Balance", "mean"),
        rata2_saldo_tak_nol=("positif", "mean"),
        rasio_saldo_nol=("saldo_nol", "mean"),
        rata2_creditscore=("CreditScore", "mean"))
    porsi_saldo = t["total_balance"] / t["total_balance"].sum()
    t["indeks_saldo"] = porsi_saldo / (t["customer"] / t["customer"].sum())
    return t.reset_index()

def porsi_produk(d):
    t = d.groupby("NumOfProducts").size().reset_index(name="Jumlah nasabah")
    return rapikan(px.pie(t, names="NumOfProducts", values="Jumlah nasabah", hole=0.5,
                        title="Porsi nasabah per jumlah produk"))

def target_segmen(d):
    return rapikan(px.bar(
        tabel_segmen(d), x="jumlah_target", y="Geography", color="kelompok_usia",
        orientation="h", category_orders=URUT, labels=LABEL,
        title="Jumlah target per segmen"))

def rasio_target_segmen(d):
    m = tabel_segmen(d).pivot(index="Geography", columns="kelompok_usia",
                            values="rasio_target")
    m = m.reindex(columns=[u for u in USIA if u in m.columns])
    fig = px.imshow(m * 100, text_auto=".1f", aspect="auto",
                    color_continuous_scale="Blues",
                    title="Persentase target per segmen (%)")
    fig.update_xaxes(title="Kelompok usia")
    fig.update_yaxes(title="Negara")
    fig.update_traces(hovertemplate=(
        "Kelompok usia: %{x}<br>Negara: %{y}<br>"
        "Target: %{z:.1f}%<extra></extra>"))
    return rapikan(fig)

if __name__ == "__main__":
    df = muat_data()
    for buat in [nasabah_negara, porsi_negara, rasio_saldo_nol,
                sebaran_saldo, peta_saldo_nol, usia_gender, credit_usia,
                saldo_usia, sebaran_tenure, saldo_tenure, porsi_produk, target_segmen]:
        buat(df).show()
