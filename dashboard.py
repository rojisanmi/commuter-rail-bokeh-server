"""
Dashboard Interaktif Penumpang Kereta Komuter
Author: Roji Ihsan Azmi

Jalankan:
    python dashboard.py             # simpan output/penumpang_komuter.html lalu buka di browser
    python dashboard.py --no-show   # hanya simpan file HTML
"""

import numpy as np
import pandas as pd

from bokeh.layouts import column, gridplot
from bokeh.models import (
    CategoricalColorMapper,
    ColumnDataSource,
    DataRange1d,
    DatetimeTickFormatter,
    Div,
    HoverTool,
    NumeralTickFormatter,
    Range1d,
    TabPanel,
    Tabs,
)
from bokeh.plotting import figure

import theme as T

# ----------------------------------------------------------------------
# 1. KONFIGURASI & DATA SINTETIS (4 stasiun x 2 tahun: 1 Jan 2024 - 31 Des 2025)
# ----------------------------------------------------------------------
# stasiun: (penumpang dasar hari kerja, faktor Sabtu, faktor Minggu)
STASIUN = {
    "Manggarai": (52000, 0.60, 0.50),
    "Tanah Abang": (47000, 0.78, 0.62),  # pusat belanja: akhir pekan tetap cukup ramai
    "Depok": (31000, 0.55, 0.47),
    "Bekasi": (28000, 0.52, 0.45),
}
TAHUN = {"Tahun 1 (2024)": 2024, "Tahun 2 (2025)": 2025}
KERJA, AKHIR_PEKAN = "Hari Kerja", "Akhir Pekan"
WARNA_HARI = {KERJA: T.INDIGO, AKHIR_PEKAN: T.WARNING}
HARI_MS = 24 * 60 * 60 * 1000  # satu hari dalam milidetik (satuan sumbu datetime Bokeh)
JENDELA_AWAL = 30  # tampilan awal: 30 hari pertama


def generate_data(seed: int = 42) -> pd.DataFrame:
    """Bangkitkan dataset sintetis penumpang harian di 4 stasiun selama 2 tahun."""
    rng = np.random.default_rng(seed)
    tanggal = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    n = len(tanggal)
    dow = tanggal.dayofweek.values  # 0 = Senin ... 6 = Minggu
    pertumbuhan = 1 + 0.10 * np.arange(n) / (n - 1)  # tren naik ~10% selama 2 tahun
    musiman = 1 + 0.05 * np.sin(2 * np.pi * tanggal.dayofyear.values / 365.25)
    frames = []
    for nama, (dasar, sabtu, minggu) in STASIUN.items():
        faktor_hari = np.where(dow == 5, sabtu, np.where(dow == 6, minggu, 1.0))
        # Tengah pekan sedikit lebih ramai
        faktor_hari = faktor_hari * np.where(dow < 5, 1 + 0.02 * (2 - np.abs(dow - 2)) / 2, 1)
        penumpang = dasar * faktor_hari * pertumbuhan * musiman * rng.normal(1, 0.05, n)
        frames.append(
            pd.DataFrame(
                {
                    "stasiun": nama,
                    "tanggal": tanggal,
                    "penumpang": np.round(penumpang).astype(int),
                    "tipe_hari": np.where(dow >= 5, AKHIR_PEKAN, KERJA),
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def angka(x: float) -> str:
    """Format bilangan dengan pemisah ribuan titik."""
    return f"{x:,.0f}".replace(",", ".")


def compute_summary(df: pd.DataFrame) -> dict:
    """Hitung metrik ringkasan KPI dari dataset."""
    rata_kerja = df.loc[df["tipe_hari"] == KERJA, "penumpang"].mean()
    rata_akhir = df.loc[df["tipe_hari"] == AKHIR_PEKAN, "penumpang"].mean()
    total_tahun = {t: df.loc[df["tanggal"].dt.year == y, "penumpang"].sum() for t, y in TAHUN.items()}
    t1, t2 = total_tahun.values()
    tersibuk = df.groupby("stasiun")["penumpang"].mean().idxmax()
    rata_tersibuk = df.groupby("stasiun")["penumpang"].mean().max()
    return {
        "rata_kerja": rata_kerja,
        "rata_akhir": rata_akhir,
        "t1": t1,
        "t2": t2,
        "tersibuk": tersibuk,
        "rata_tersibuk": rata_tersibuk,
    }


def buat_gridplot(data_tahun: pd.DataFrame, warna_hari: dict) -> object:
    """Empat figure (satu per stasiun) dengan satu x_range bersama untuk pan/zoom serentak."""
    awal = data_tahun["tanggal"].min()
    akhir = data_tahun["tanggal"].max()
    x_bersama = Range1d(
        start=awal - pd.Timedelta(hours=12),
        end=awal + pd.Timedelta(days=JENDELA_AWAL - 1, hours=12),  # 30 hari pertama
        bounds=(awal - pd.Timedelta(days=2), akhir + pd.Timedelta(days=2)),  # batas geser data
    )
    figs = []
    for nama in STASIUN:
        d = data_tahun[data_tahun["stasiun"] == nama]
        f = figure(
            title=f"Stasiun {nama}",
            x_axis_type="datetime",
            x_range=x_bersama,
            y_range=DataRange1d(start=0),
            y_axis_label="Penumpang / hari",
            height=300,
            sizing_mode="stretch_width",
            tools=["xpan", "xwheel_zoom", "reset", "save"],
            active_drag="xpan",
            active_scroll="xwheel_zoom",
        )
        T.style_figure(f)
        f.vbar(
            x="tanggal",
            top="penumpang",
            width=0.8 * HARI_MS,
            source=ColumnDataSource(d),
            fill_color=warna_hari,
            line_color=warna_hari,
            fill_alpha=0.9,
        )
        f.add_tools(
            HoverTool(
                tooltips=[
                    ("Stasiun", "@stasiun"),
                    ("Tanggal", "@tanggal{%d %b %Y}"),
                    ("Hari", "@tipe_hari"),
                    ("Penumpang", "@penumpang{0,0}"),
                ],
                formatters={"@tanggal": "datetime"},
            )
        )
        f.xaxis.formatter = DatetimeTickFormatter(days="%d %b", months="%b %Y")
        f.yaxis.formatter = NumeralTickFormatter(format="0,0")
        figs.append(f)

    grid = gridplot([[figs[0], figs[1]], [figs[2], figs[3]]], toolbar_location="right", sizing_mode="stretch_width")
    grid.spacing = 14
    return grid


def build_dashboard(df: pd.DataFrame) -> tuple:
    """Bangun layout Bokeh lengkap dan kembalikan (layout, summary)."""
    summary = compute_summary(df)
    rata_kerja = summary["rata_kerja"]
    rata_akhir = summary["rata_akhir"]
    t1 = summary["t1"]
    t2 = summary["t2"]
    tersibuk = summary["tersibuk"]
    rata_tersibuk = summary["rata_tersibuk"]

    mapper = CategoricalColorMapper(
        factors=[KERJA, AKHIR_PEKAN],
        palette=[WARNA_HARI[KERJA], WARNA_HARI[AKHIR_PEKAN]],
    )
    warna_hari = dict(field="tipe_hari", transform=mapper)

    panel = []
    for judul, tahun in TAHUN.items():
        sub = df[df["tanggal"].dt.year == tahun]
        catatan = Div(
            stylesheets=[T.FULL_WIDTH],
            sizing_mode="stretch_width",
            text=(
                f"<div style=\"font-family:{T.FONT};font-size:13px;color:{T.MUTED};padding:2px 4px\">"
                f"<b style='color:{T.NAVY}'>{judul}</b> &middot; {sub['tanggal'].min():%d %b %Y} &ndash; "
                f"{sub['tanggal'].max():%d %b %Y} &middot; tampilan awal: {JENDELA_AWAL} hari pertama. "
                f"<b>Geser</b> dengan drag, <b>zoom</b> dengan scroll (keempat grafik bergerak bersamaan); "
                f"tombol <i>reset</i> di toolbar kembali ke 30 hari pertama.</div>"
            ),
        )
        panel.append(
            TabPanel(
                child=column(catatan, buat_gridplot(sub, warna_hari), sizing_mode="stretch_width", spacing=8),
                title=judul,
            )
        )

    tabs = Tabs(tabs=panel, sizing_mode="stretch_width")

    judul = T.make_header(
        "Visualisasi Data Interaktif &middot; Python &amp; Bokeh",
        "Dashboard Penumpang Kereta Komuter",
        "Perbandingan jumlah penumpang harian di 4 stasiun selama 2 tahun. Batang berwarna beda untuk "
        "hari kerja dan akhir pekan; pindah tahun lewat tab di bawah.",
        "&#128646;",
    )

    legenda = Div(
        stylesheets=[T.FULL_WIDTH],
        sizing_mode="stretch_width",
        text=(
            f"<div style=\"font-family:{T.FONT};font-size:13px;color:{T.NAVY};display:flex;gap:18px;"
            f"align-items:center;padding:0 4px\"><b>Warna batang:</b>"
            + "".join(
                f"<span style=\"display:inline-flex;align-items:center;gap:6px\">"
                f"<span style=\"width:14px;height:14px;border-radius:4px;background:{w};display:inline-block\"></span>{k}</span>"
                for k, w in WARNA_HARI.items()
            )
            + "</div>"
        ),
    )

    kpi = T.kpi_row(
        [
            T.kpi_card(
                "Rata-rata hari kerja",
                angka(rata_kerja),
                "penumpang per stasiun per hari",
                T.INDIGO,
            ),
            T.kpi_card(
                "Rata-rata akhir pekan",
                angka(rata_akhir),
                f"{(1 - rata_akhir / rata_kerja) * 100:.0f}% lebih sepi dari hari kerja",
                T.WARNING,
            ),
            T.kpi_card(
                "Pertumbuhan tahun 2",
                f"{(t2 / t1 - 1) * 100:+.1f}%",
                f"total {angka(t2)} vs {angka(t1)} penumpang",
                T.SUCCESS,
            ),
            T.kpi_card(
                "Stasiun tersibuk",
                tersibuk,
                f"rata-rata {angka(rata_tersibuk)} penumpang/hari",
                T.SKY,
            ),
        ]
    )

    layout = column(
        judul,
        kpi,
        legenda,
        tabs,
        T.make_footer("Data sintetis (seed 42) &middot; Python &middot; Bokeh &middot; pandas"),
        sizing_mode="stretch_width",
        spacing=14,
    )
    return layout, summary


if __name__ == "__main__":
    args = T.parse_args("Dashboard Penumpang Kereta Komuter")
    df = generate_data()
    layout, summary = build_dashboard(df)
    print(
        f"Hari kerja {summary['rata_kerja']:,.0f} vs akhir pekan {summary['rata_akhir']:,.0f} "
        f"({(1 - summary['rata_akhir'] / summary['rata_kerja']) * 100:.0f}% lebih sepi); "
        f"tahun 2 {(summary['t2'] / summary['t1'] - 1) * 100:+.1f}%; tersibuk {summary['tersibuk']}"
    )
    T.save_html(layout, "penumpang_komuter.html", "Dashboard Penumpang Kereta Komuter", show=not args.no_show)
