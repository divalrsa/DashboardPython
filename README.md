# Dashboard Profil Nasabah Bank

Dashboard interaktif untuk menganalisis saldo, produk, dan demografi 10.000 nasabah bank dari tiga negara (France, Germany, Spain), dibuat dengan Python, pandas, Plotly, dan Streamlit.

Catatan: meskipun nama berkasnya `customer_churn_records.csv`, data ini tidak memiliki kolom status churn, sehingga dashboard tidak menganalisis atau memprediksi churn.

## Struktur Folder

```
├── .streamlit/config.toml             tema dan pengaturan
├── data/customer_churn_records.csv    data (10.000 baris, 10 kolom)
├── app.py                             halaman dashboard: filter, KPI, tab, insight
├── grafik.py                          pemuatan data, fungsi grafik dan tabel
└── requirements.txt                   daftar paket
```

## Cara Menjalankan

Jalankan dari folder utama proyek:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Isi Dashboard

| Tab | Isi |
|---|---|
| Negara | Jumlah nasabah, porsi nasabah vs saldo, ringkasan per negara |
| Saldo & Produk | Saldo nol, sebaran saldo, kepemilikan produk |
| Demografi | Usia, gender, credit score, tenure |
| Peluang | Target penawaran produk tambahan |
| Data | Tabel terfilter dan unduh CSV |

## Temuan Utama

- Total saldo 764,9 juta (mata uang tidak disebutkan di data), rata-rata 76.486.
- 36,2% nasabah bersaldo nol: France 48,2%, Spain 48,4%, Germany 0%.
- Rata-rata saldo Germany lebih tinggi karena tidak ada nasabah bersaldo nol.
- 4.179 nasabah memiliki 1 produk dan saldo di atas nol, sehingga dapat ditawari produk tambahan.
