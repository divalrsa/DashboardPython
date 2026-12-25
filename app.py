import streamlit as st

import grafik as g
from grafik import USIA

st.set_page_config(page_title="Dashboard Nasabah", page_icon="📊", layout="wide")

muat_data = st.cache_data(g.muat_data)

def hitung_kpi(d):
    return {"nasabah": len(d), "total": d["Balance"].sum(),
            "rata": d["Balance"].mean(), "nol": d["saldo_nol"].mean()}

def angka(x):
    return f"{x:,.0f}".replace(",", ".")

def persen(x):
    return f"{x:.1%}".replace(".", ",")

def singkat(x):
    if x >= 1_000_000:
        return f"{x / 1_000_000:,.1f} jt".replace(".", ",")
    return angka(x)

# Filter
df = muat_data()
st.sidebar.header("Filter")

def pilih(label, kolom, urutan=None):
    opsi = urutan or sorted(df[kolom].unique())
    return df[kolom].isin(st.sidebar.multiselect(label, opsi, default=opsi))

data = df[pilih("Negara", "Geography") & pilih("Gender", "Gender")
        & pilih("Kelompok usia", "kelompok_usia", USIA)
        & pilih("Jumlah produk", "NumOfProducts")]
if data.empty:
    st.warning("Tidak ada data untuk pilihan ini. Longgarkan filter.")
    st.stop()

# KPI (dibandingkan dengan seluruh data)
st.title("Dashboard Profil Nasabah")
negara_dipilih = sorted(data["Geography"].unique())
st.caption(f"{angka(len(data))} dari {angka(len(df))} nasabah · "
        f"{len(negara_dipilih)} negara: {', '.join(negara_dipilih)}")
kpi, semua = hitung_kpi(data), hitung_kpi(df)
for kolom, judul, k, f in zip(
        st.columns(4),
        ["Nasabah", "Total saldo", "Rata-rata saldo", "Rasio saldo nol"],
        kpi, [angka, singkat, angka, persen]):
    kolom.metric(judul, f(kpi[k]))
    kolom.caption(f"Semua: {f(semua[k])}")

st.divider()

# subjudul / isi
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Negara", "Saldo & Produk", "Demografi", "Peluang", "Data"])

with tab1:
    kiri, kanan = st.columns(2)
    kiri.plotly_chart(g.nasabah_negara(data))
    kanan.plotly_chart(g.porsi_negara(data))

    st.dataframe(g.tabel_negara(data).style.format({
        "total_balance": "{:,.0f}", "rata2_balance": "{:,.0f}",
        "rata2_saldo_tak_nol": "{:,.0f}", "rasio_saldo_nol": "{:.1%}",
        "rata2_creditscore": "{:.1f}", "indeks_saldo": "{:.2f}"}),
        hide_index=True)

with tab2:
    kiri, kanan = st.columns(2)
    kiri.plotly_chart(g.rasio_saldo_nol(data))
    kanan.plotly_chart(g.sebaran_saldo(data))
    st.plotly_chart(g.porsi_produk(data))
    st.plotly_chart(g.peta_saldo_nol(data))
    kiri, kanan = st.columns(2)
    kiri.plotly_chart(g.peta(data, "Geography", "NumOfProducts",
                            "CustomerId", "count",
                            "Nasabah per negara dan produk"))
    kanan.plotly_chart(g.peta(data, "Geography", "NumOfProducts",
                            "Balance", "mean",
                            "Rata-rata saldo per negara dan produk"))
#    st.caption("Kelompok 3 dan 4 produk sedikit, tafsirkan dengan hati-hati.")

with tab3:
    kiri, kanan = st.columns(2)
    kiri.plotly_chart(g.usia_gender(data))
    kiri.plotly_chart(g.credit_usia(data))
    kanan.plotly_chart(g.saldo_usia(data))
    kanan.plotly_chart(g.peta(data, "kelompok_usia", "Gender", "Balance",
                            "mean", "Rata-rata saldo per usia dan gender"))
    kiri, kanan = st.columns(2)
    kiri.plotly_chart(g.sebaran_tenure(data))
    kanan.plotly_chart(g.saldo_tenure(data))

with tab4:
    st.write("Target: nasabah dengan 1 produk dan saldo > 0.")
    st.plotly_chart(g.target_segmen(data))
    n = st.slider("Jumlah segmen teratas di tabel", 3, 15, 10)
    tabel = g.tabel_segmen(data).nlargest(n, "jumlah_target")
    tabel["rasio_target"] *= 100
    st.dataframe(tabel, hide_index=True, column_config={
        "rasio_target": st.column_config.NumberColumn(format="%.1f%%"),
        "rata2_saldo_target": st.column_config.NumberColumn(format="%.0f")})

with tab5:
    tabel = data.drop(columns=["RowNumber", "Surname", "saldo_nol", "target"])
    st.dataframe(tabel, hide_index=True)
    st.download_button("Unduh data ini (CSV)",
                    tabel.to_csv(index=False).encode("utf-8"),
                    "nasabah_terfilter.csv", "text/csv")

# Insight
st.divider()
st.subheader("Insight Singkat")
negara = g.tabel_negara(data).set_index("Geography")
segmen = g.tabel_segmen(data)
teks = (
    f"- Rata-rata saldo tertinggi: **{negara['rata2_balance'].idxmax()}**.\n"
    f"- Rasio saldo nol tertinggi: **{negara['rasio_saldo_nol'].idxmax()}**."
)
if segmen["jumlah_target"].sum() > 0:
    top = segmen.loc[segmen["jumlah_target"].idxmax()]
    teks += (
        f"\n- Target terbanyak: **{top['Geography']}, usia "
        f"{top['kelompok_usia']}** ({angka(top['jumlah_target'])} nasabah)."
    )
st.markdown(teks)
