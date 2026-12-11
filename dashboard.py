from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# Konfigurasi
st.set_page_config(
    page_title="Bike Sharing Analytics Dashboard",
    page_icon="🚲",
    layout="wide",
)

# Catatan: dokumentasi dataset menyebut 1 = Spring, tetapi tanggalnya menunjukkan
# season 1 = Jan-Mar (mulai 1 Januari), season 2 = Apr-Jun, season 3 = Jul-Sep,
# season 4 = Okt-Des. Karena itu label di bawah mengikuti kalender sebenarnya
# (lihat bagian Data Wrangling pada notebook).
SEASON_MAP = {1: "Musim Dingin", 2: "Musim Semi", 3: "Musim Panas", 4: "Musim Gugur"}
SEASON_ORDER = list(SEASON_MAP.values())
SEASON_COLORS = {
    "Musim Dingin": "#4C78A8",
    "Musim Semi": "#54A24B",
    "Musim Panas": "#F58518",
    "Musim Gugur": "#B6753B",
}
WEATHER_MAP = {1: "Cerah", 2: "Berkabut/Berawan", 3: "Hujan/Salju Ringan", 4: "Hujan Lebat"}
WEATHER_ORDER = list(WEATHER_MAP.values())
DAY_TYPE_MAP = {0: "Hari Libur/Akhir Pekan", 1: "Hari Kerja"}
DAY_COLORS = {"Hari Kerja": "#F58518", "Hari Libur/Akhir Pekan": "#4C78A8"}
DEMAND_ORDER = ["Low Demand", "Medium Demand", "High Demand"]
DEMAND_COLORS = {"Low Demand": "#E45756", "Medium Demand": "#EECA3B", "High Demand": "#54A24B"}

DATA_DIR = Path(__file__).parent / "data"


def demand_category(cnt: pd.Series) -> pd.Series:
    """Low < 2.000 | Medium 2.000-5.000 | High > 5.000 sewa per hari."""
    return pd.Series(
        np.select([cnt < 2000, cnt > 5000], ["Low Demand", "High Demand"], "Medium Demand"),
        index=cnt.index,
    )


# Data
@st.cache_data
def load_data():
    day = pd.read_csv(DATA_DIR / "day.csv", parse_dates=["dteday"])
    hour = pd.read_csv(DATA_DIR / "hour.csv", parse_dates=["dteday"])

    for df in (day, hour):
        df["year"] = df["yr"].map({0: 2011, 1: 2012})
        df["season_label"] = df["season"].map(SEASON_MAP)
        df["weather_label"] = df["weathersit"].map(WEATHER_MAP)
        df["day_type"] = df["workingday"].map(DAY_TYPE_MAP)
        # Denormalisasi sesuai dokumentasi dataset
        df["temp_c"] = df["temp"] * 41
        df["hum_pct"] = df["hum"] * 100
        df["wind_kmh"] = df["windspeed"] * 67

    day["demand_category"] = demand_category(day["cnt"])
    return day, hour


def fmt(n) -> str:
    return f"{int(round(n)):,}".replace(",", ".")


try:
    day_df, hour_df = load_data()
except FileNotFoundError:
    st.error("File data tidak ditemukan. Pastikan folder `data/` berisi `day.csv` dan `hour.csv`.")
    st.stop()

# Sidebar (filter)
st.sidebar.header("Filter Dashboard")

min_date, max_date = day_df["dteday"].min().date(), day_df["dteday"].max().date()
date_range = st.sidebar.date_input(
    "Rentang Waktu Analisis",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Pilih **tanggal akhir** pada filter di sidebar untuk melanjutkan.")
    st.stop()
start_date, end_date = (pd.Timestamp(d) for d in date_range)

selected_seasons = st.sidebar.multiselect(
    "Musim", options=SEASON_ORDER, default=SEASON_ORDER
)
if not selected_seasons:
    st.warning("Pilih minimal satu musim pada filter di sidebar.")
    st.stop()

st.sidebar.caption(
    "Filter berlaku untuk seluruh grafik dan ringkasan angka di halaman ini."
)

in_range = lambda df: (df["dteday"] >= start_date) & (df["dteday"] <= end_date) & (
    df["season_label"].isin(selected_seasons)
)
main_df = day_df[in_range(day_df)].copy()
hour_f = hour_df[in_range(hour_df)].copy()

if main_df.empty:
    st.warning("Tidak ada data pada kombinasi filter ini. Coba perluas rentang waktu atau musim.")
    st.stop()

# Header & KPI
st.title("Bike Sharing Analytics Dashboard")
st.markdown(
    f"Analisis performa penyewaan sepeda (Washington D.C., 2011–2012) · periode terpilih: "
    f"**{start_date:%d %b %Y}** – **{end_date:%d %b %Y}** · **{len(main_df)} hari**"
)

peak_row = main_df.loc[main_df["cnt"].idxmax()]
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Penyewaan", fmt(main_df["cnt"].sum()))
k2.metric("Rata-rata Harian", fmt(main_df["cnt"].mean()))
k3.metric("Puncak Harian", fmt(peak_row["cnt"]), help=f"Terjadi pada {peak_row['dteday']:%d %b %Y}")
by_year = main_df.groupby("year")["cnt"].mean()
if {2011, 2012} <= set(by_year.index):
    growth = by_year[2012] / by_year[2011] - 1
    k4.metric(
        "Rata-rata Harian 2012 vs 2011",
        fmt(by_year[2012]),
        delta=f"{growth:+.0%}",
        help="Perbandingan rata-rata penyewaan harian pada data terfilter. "
        "Paling akurat bila rentang waktu mencakup kedua tahun secara penuh.",
    )
else:
    k4.metric("Rata-rata Harian 2012 vs 2011", "–", help="Perluas rentang waktu hingga mencakup 2011 dan 2012.")

st.divider()

# 1. Musim
st.header("1. Tren Penyewaan per Musim")
st.caption("Pertanyaan: musim apa yang paling tinggi dan paling rendah penyewaannya, dan bagaimana pertumbuhannya dari 2011 ke 2012?")

season_agg = (
    main_df.groupby("season_label")
    .agg(Rata_rata=("cnt", "mean"), Total=("cnt", "sum"), Maks=("cnt", "max"), Min=("cnt", "min"),
         Casual=("casual", "mean"), Registered=("registered", "mean"))
    .reindex([s for s in SEASON_ORDER if s in selected_seasons])
    .dropna()
    .reset_index()
    .rename(columns={"season_label": "Musim"})
)

tab_a, tab_b, tab_c = st.tabs(["Rata-rata per Musim", "2011 vs 2012", "Casual vs Registered"])
with tab_a:
    fig = px.bar(
        season_agg, x="Musim", y="Rata_rata", color="Musim", color_discrete_map=SEASON_COLORS,
        text=season_agg["Rata_rata"].round(0).astype(int), category_orders={"Musim": SEASON_ORDER},
        labels={"Rata_rata": "Rata-rata penyewaan harian"},
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False, margin=dict(t=20, b=10))
    st.plotly_chart(fig)
with tab_b:
    ys = main_df.groupby(["year", "season_label"])["cnt"].mean().reset_index()
    ys["year"] = ys["year"].astype(str)
    fig = px.bar(
        ys, x="season_label", y="cnt", color="year", barmode="group",
        category_orders={"season_label": SEASON_ORDER},
        labels={"season_label": "Musim", "cnt": "Rata-rata penyewaan harian", "year": "Tahun"},
        color_discrete_sequence=["#9ecae1", "#08519c"],
    )
    fig.update_layout(margin=dict(t=20, b=10))
    st.plotly_chart(fig)
with tab_c:
    cr = season_agg.melt(id_vars="Musim", value_vars=["Casual", "Registered"], var_name="Tipe", value_name="Rata-rata")
    fig = px.bar(
        cr, x="Musim", y="Rata-rata", color="Tipe", barmode="stack",
        category_orders={"Musim": SEASON_ORDER},
        color_discrete_map={"Casual": "#F58518", "Registered": "#4C78A8"},
        labels={"Rata-rata": "Rata-rata penyewaan harian"},
    )
    fig.update_layout(margin=dict(t=20, b=10))
    st.plotly_chart(fig)

top_s = season_agg.loc[season_agg["Rata_rata"].idxmax()]
low_s = season_agg.loc[season_agg["Rata_rata"].idxmin()]
if len(season_agg) > 1:
    st.info(
        f"**Insight:** **{top_s['Musim']}** punya rata-rata tertinggi ({fmt(top_s['Rata_rata'])}/hari), "
        f"sedangkan **{low_s['Musim']}** terendah ({fmt(low_s['Rata_rata'])}/hari) — "
        f"selisih sekitar **{top_s['Rata_rata'] / low_s['Rata_rata']:.1f}×**."
    )
else:
    st.info(f"**Insight:** pada filter ini hanya ada satu musim ({top_s['Musim']}), rata-rata {fmt(top_s['Rata_rata'])}/hari.")
with st.expander("Lihat tabel ringkasan per musim"):
    st.dataframe(
        season_agg.assign(Rata_rata=season_agg["Rata_rata"].round(1))[["Musim", "Rata_rata", "Total", "Maks", "Min"]]
        .rename(columns={"Rata_rata": "Rata-rata"}),
        hide_index=True,
    )

st.divider()

# 2. Pola jam
st.header("2. Pola Jam Sibuk: Hari Kerja vs Hari Libur")
st.caption("Pertanyaan: pada jam berapa penyewaan paling tinggi, dan apakah polanya berbeda antara hari kerja dan hari libur?")

hourly = hour_f.groupby(["day_type", "hr"])["cnt"].mean().reset_index()
fig = px.line(
    hourly, x="hr", y="cnt", color="day_type", markers=True, color_discrete_map=DAY_COLORS,
    labels={"hr": "Jam (00–23)", "cnt": "Rata-rata penyewaan per jam", "day_type": "Tipe hari"},
)
fig.update_xaxes(dtick=1)
fig.update_layout(legend=dict(orientation="h", y=1.1, x=0), margin=dict(t=30, b=10))
st.plotly_chart(fig)

parts = []
wk = hourly[hourly["day_type"] == "Hari Kerja"].sort_values("cnt", ascending=False)
hl = hourly[hourly["day_type"] == "Hari Libur/Akhir Pekan"].sort_values("cnt", ascending=False)
if not wk.empty:
    top3 = ", ".join(f"{int(r.hr):02d}:00" for r in wk.head(3).itertuples())
    parts.append(
        f"**Hari kerja:** puncak tertinggi pukul **{int(wk.iloc[0]['hr']):02d}:00** "
        f"({fmt(wk.iloc[0]['cnt'])} sewa/jam); tiga jam teratas: {top3}. "
        "Pola dua puncak (pagi dan sore) khas pengguna komuter."
    )
if not hl.empty:
    parts.append(
        f"**Hari libur/akhir pekan:** puncak pukul **{int(hl.iloc[0]['hr']):02d}:00** "
        f"({fmt(hl.iloc[0]['cnt'])} sewa/jam) dengan kurva landai di siang hari — pola rekreasi."
    )
st.info("**Insight:** " + " ".join(parts) if parts else "Tidak ada data jam pada filter ini.")
st.caption(
    "Catatan: rata-rata per jam dihitung dari jam yang tercatat pada hour.csv; jam tanpa penyewaan "
    "tidak muncul sebagai baris data, sehingga nilai pada jam sepi (dini hari) bisa sedikit lebih tinggi dari kenyataan."
)

st.divider()

# 3. Cuaca & suhu
st.header("3. Pengaruh Cuaca dan Suhu")
st.caption("Pertanyaan: seberapa besar kondisi cuaca dan suhu memengaruhi jumlah penyewaan harian?")

c1, c2 = st.columns(2)
weather_agg = main_df.groupby("weather_label").agg(Rata_rata=("cnt", "mean"), Hari=("cnt", "size")).reset_index()
with c1:
    fig = px.bar(
        weather_agg, x="weather_label", y="Rata_rata", text=weather_agg["Rata_rata"].round(0).astype(int),
        category_orders={"weather_label": WEATHER_ORDER}, color_discrete_sequence=["#4C78A8"],
        labels={"weather_label": "Kondisi cuaca", "Rata_rata": "Rata-rata penyewaan harian"},
        hover_data={"Hari": True},
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(margin=dict(t=20, b=10))
    st.plotly_chart(fig)
with c2:
    fig = px.scatter(
        main_df, x="temp_c", y="cnt", color="season_label", color_discrete_map=SEASON_COLORS,
        category_orders={"season_label": SEASON_ORDER}, opacity=0.7,
        labels={"temp_c": "Suhu (°C)", "cnt": "Penyewaan harian", "season_label": "Musim"},
    )
    if len(main_df) > 2 and main_df["temp_c"].nunique() > 1:
        slope, intercept = np.polyfit(main_df["temp_c"], main_df["cnt"], 1)
        xs = np.array([main_df["temp_c"].min(), main_df["temp_c"].max()])
        fig.add_scatter(x=xs, y=slope * xs + intercept, mode="lines", name="Tren linear",
                        line=dict(color="gray", dash="dash"))
    fig.update_layout(margin=dict(t=20, b=10), legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig)

corr_t = main_df["temp_c"].corr(main_df["cnt"])
corr_h = main_df["hum_pct"].corr(main_df["cnt"])
corr_w = main_df["wind_kmh"].corr(main_df["cnt"])
best_w = weather_agg.loc[weather_agg["Rata_rata"].idxmax()]
worst_w = weather_agg.loc[weather_agg["Rata_rata"].idxmin()]
st.info(
    f"**Insight:** korelasi penyewaan dengan suhu **{corr_t:+.2f}**, "
    f"kelembapan **{corr_h:+.2f}**, dan kecepatan angin **{corr_w:+.2f}**. "
    f"Cuaca **{best_w['weather_label']}** menghasilkan rata-rata {fmt(best_w['Rata_rata'])}/hari "
    f"vs **{worst_w['weather_label']}** {fmt(worst_w['Rata_rata'])}/hari. "
    "Korelasi tidak membuktikan sebab-akibat, tetapi arahnya konsisten dengan pola musiman."
)

st.divider()

# 4. Demand
st.header("4. Segmentasi Hari Berdasarkan Tingkat Permintaan")
st.caption("Manual grouping: Low < 2.000 sewa/hari · Medium 2.000–5.000 · High > 5.000.")

demand_agg = (
    main_df.groupby("demand_category")
    .agg(Hari=("cnt", "size"), Suhu_C=("temp_c", "mean"), Kelembapan=("hum_pct", "mean"),
         Cuaca_tidak_cerah=("weathersit", lambda s: (s >= 2).mean()))
    .reindex(DEMAND_ORDER).fillna(0).reset_index()
)
demand_agg["Persen"] = demand_agg["Hari"] / demand_agg["Hari"].sum()

d1, d2 = st.columns([3, 2])
with d1:
    fig = px.bar(
        demand_agg, x="demand_category", y="Hari", color="demand_category", color_discrete_map=DEMAND_COLORS,
        text=[f"{h} hari ({p:.0%})" for h, p in zip(demand_agg["Hari"], demand_agg["Persen"])],
        labels={"demand_category": "Kategori permintaan", "Hari": "Jumlah hari"},
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False, margin=dict(t=20, b=10))
    st.plotly_chart(fig)
with d2:
    st.markdown("**Karakteristik tiap kategori**")
    st.dataframe(
        demand_agg.assign(
            Suhu_C=demand_agg["Suhu_C"].round(1),
            Kelembapan=demand_agg["Kelembapan"].round(0),
            Cuaca_tidak_cerah=(demand_agg["Cuaca_tidak_cerah"] * 100).round(0),
        )[["demand_category", "Hari", "Suhu_C", "Kelembapan", "Cuaca_tidak_cerah"]]
        .rename(columns={"demand_category": "Kategori", "Suhu_C": "Suhu rata-rata (°C)",
                         "Kelembapan": "Kelembapan (%)", "Cuaca_tidak_cerah": "Hari berkabut/hujan (%)"}),
        hide_index=True,
    )

hi = demand_agg.set_index("demand_category")
st.info(
    f"**Insight:** pada periode terpilih, **{hi.loc['High Demand', 'Persen']:.0%}** hari masuk High Demand, "
    f"**{hi.loc['Medium Demand', 'Persen']:.0%}** Medium, dan **{hi.loc['Low Demand', 'Persen']:.0%}** Low. "
    + (
        f"Hari High Demand rata-rata bersuhu {hi.loc['High Demand', 'Suhu_C']:.0f}°C, "
        f"sedangkan hari Low Demand {hi.loc['Low Demand', 'Suhu_C']:.0f}°C."
        if hi.loc["High Demand", "Hari"] > 0 and hi.loc["Low Demand", "Hari"] > 0 else ""
    )
)

st.divider()

# Kesimpulan (selalu memakai seluruh data agar konsisten dengan notebook)
st.header("Kesimpulan & Rekomendasi")
st.caption("Dihitung dari seluruh data 2011–2012 (tidak terpengaruh filter).")

all_season = day_df.groupby("season_label")["cnt"].mean()
all_year = day_df.groupby("year")["cnt"].mean()
all_hour = hour_df[hour_df["workingday"] == 1].groupby("hr")["cnt"].mean().sort_values(ascending=False)
all_dem = day_df[day_df["year"] == 2012]["demand_category"].value_counts(normalize=True)
corr_all = day_df["temp_c"].corr(day_df["cnt"])

st.markdown(
    f"""
**Kesimpulan**
1. **Musiman kuat:** {all_season.idxmax()} tertinggi ({fmt(all_season.max())}/hari) dan {all_season.idxmin()} terendah
   ({fmt(all_season.min())}/hari). Rata-rata harian tumbuh **{all_year[2012] / all_year[2011] - 1:.0%}** dari 2011 ke 2012.
2. **Hari kerja = komuter:** puncak pukul {int(all_hour.index[0]):02d}:00 dan {int(all_hour.index[1]):02d}:00 serta
   {int(all_hour.index[2]):02d}:00; hari libur berpola rekreasi dengan puncak di siang hari.
3. **Cuaca berpengaruh besar:** korelasi suhu–penyewaan {corr_all:+.2f}; pada 2012, {all_dem.get('High Demand', 0):.0%} hari berstatus
   High Demand dan hanya {all_dem.get('Low Demand', 0):.0%} berstatus Low Demand.

**Rekomendasi**
- **Operasional:** siapkan stok sepeda di titik komuter sebelum 07:00 dan 16:00 pada hari kerja.
- **Pemeliharaan:** jadwalkan servis besar saat Musim Dingin ketika permintaan paling rendah.
- **Promosi:** beri insentif (diskon/paket langganan) saat Musim Dingin dan hari berkabut/hujan untuk mengangkat hari Low Demand.
- **Pengguna casual:** porsinya paling besar di Musim Semi dan Musim Panas; pertimbangkan paket *day pass* rekreasi (perlu diuji lebih lanjut).
"""
)

st.caption(
    "Sumber data: Bike Sharing Dataset (Capital Bikeshare, Washington D.C.) · "
    "Proyek kelas Belajar Fundamental Analisis Data — Coding Camp powered by DBS Foundation x Dicoding · "
    "© 2026 Christian Imanuel Admojo"
)
