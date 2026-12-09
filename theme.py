"""
Komponen tema dan layout HTML untuk dashboard penumpang kereta komuter berbasis Bokeh.
Author: Roji Ihsan Azmi
"""

import argparse
import webbrowser
from pathlib import Path

from bokeh.embed import file_html
from bokeh.models import Div, InlineStyleSheet
from bokeh.resources import INLINE
from jinja2 import Template

AUTHOR = "Roji Ihsan Azmi"
OUTPUT_DIR = Path(__file__).parent / "output"

# ----------------------------------------------------------------------
# Tema
# ----------------------------------------------------------------------
NAVY, INDIGO = "#1F2A44", "#4F46E5"
WARNING, SUCCESS, SKY = "#F59E0B", "#12A150", "#0EA5E9"
MUTED, GRID, CARD_BORDER = "#64748B", "#E8ECF4", "#E6EAF2"
FONT = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

CARD_STYLE = {
    "background": "#FFFFFF",
    "border-radius": "14px",
    "border": f"1px solid {CARD_BORDER}",
    "box-shadow": "0 1px 3px rgba(16,24,40,.07)",
    "overflow": "hidden",
}

# Pembungkus internal Div (.bk-clearfix) secara default selebar isinya; paksa selebar Div-nya
FULL_WIDTH = InlineStyleSheet(css=".bk-clearfix { display:block; width:100%; box-sizing:border-box; }")


# ----------------------------------------------------------------------
# Komponen HTML
# ----------------------------------------------------------------------
def make_header(subtitle: str, judul: str, deskripsi: str, emoji: str) -> Div:
    """Banner gradasi berisi kategori, judul, deskripsi, dan nama author."""
    return Div(
        sizing_mode="stretch_width",
        stylesheets=[FULL_WIDTH],
        text=f"""
        <div style="font-family:{FONT};background:linear-gradient(120deg,{NAVY} 0%,#3B3FD8 100%);
                    color:#fff;border-radius:16px;padding:22px 28px;
                    box-shadow:0 4px 14px rgba(31,42,68,.25)">
          <div style="font-size:12px;letter-spacing:1.6px;text-transform:uppercase;opacity:.75">
            {subtitle}</div>
          <div style="font-size:28px;font-weight:700;margin:6px 0 2px">{emoji} {judul}</div>
          <div style="opacity:.88;font-size:14px;max-width:900px">{deskripsi}</div>
          <div style="margin-top:16px">
            <span style="background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);
                         border-radius:999px;padding:6px 14px;font-size:13px">
              &#9998;&nbsp; Disusun oleh <b style="margin-left:4px">{AUTHOR}</b></span>
          </div>
        </div>""",
    )


def make_footer(catatan: str) -> Div:
    """Footer sederhana dengan catatan data dan nama author."""
    return Div(
        sizing_mode="stretch_width",
        stylesheets=[FULL_WIDTH],
        text=(
            f"<div style=\"font-family:{FONT};text-align:center;color:{MUTED};font-size:12px;"
            f"padding:6px 0 14px\">{catatan} &nbsp;|&nbsp; {AUTHOR}</div>"
        ),
    )


def kpi_card(label: str, value: str, sub: str, accent: str) -> str:
    """Satu kartu KPI HTML."""
    return (
        f"<div style=\"flex:1;min-width:170px;background:#fff;border:1px solid {CARD_BORDER};"
        f"border-left:5px solid {accent};border-radius:12px;padding:14px 16px;"
        f"box-shadow:0 1px 3px rgba(16,24,40,.07)\">"
        f"<div style=\"font-size:12px;color:{MUTED};text-transform:uppercase;letter-spacing:.8px\">{label}</div>"
        f"<div style=\"font-size:26px;font-weight:700;color:{NAVY};margin:2px 0\">{value}</div>"
        f"<div style=\"font-size:12px;color:{MUTED}\">{sub}</div></div>"
    )


def kpi_row(cards: list[str]) -> Div:
    """Baris kartu KPI responsif."""
    return Div(
        sizing_mode="stretch_width",
        stylesheets=[FULL_WIDTH],
        text=f"<div style=\"font-family:{FONT};display:flex;flex-wrap:wrap;gap:12px\">{''.join(cards)}</div>",
    )


# ----------------------------------------------------------------------
# Gaya figure yang seragam
# ----------------------------------------------------------------------
def style_figure(p, card: bool = True) -> None:
    """Terapkan palet, tipografi, dan gaya kartu ke figure Bokeh."""
    p.background_fill_color = "#FFFFFF"
    p.border_fill_color = "#FFFFFF"
    p.outline_line_color = None
    p.grid.grid_line_color = GRID
    p.axis.axis_line_color = "#CBD5E1"
    p.axis.major_tick_line_color = "#CBD5E1"
    p.axis.minor_tick_line_color = None
    p.axis.major_label_text_color = MUTED
    p.axis.axis_label_text_color = MUTED
    p.axis.axis_label_text_font_style = "normal"
    p.title.text_font_size = "13pt"
    p.title.text_color = NAVY
    p.title.align = "left"
    p.toolbar.logo = None
    p.toolbar.autohide = True
    if card:
        p.styles = CARD_STYLE


# ----------------------------------------------------------------------
# Simpan ke HTML mandiri
# ----------------------------------------------------------------------
_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ title }}</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body { margin:0; background:#F3F5FA; font-family:""" + FONT + """; }
    .page { padding:18px 26px; }
  </style>
  {{ bokeh_css }}
  {{ bokeh_js }}
</head>
<body>
  <div class="page">
    {{ plot_div }}
  </div>
  {{ plot_script }}
</body>
</html>""")


def parse_args(deskripsi: str) -> argparse.Namespace:
    """Parse argumen CLI standar untuk skrip dashboard."""
    ap = argparse.ArgumentParser(description=deskripsi)
    ap.add_argument(
        "--no-show",
        action="store_true",
        help="hanya simpan file HTML, jangan membuka browser",
    )
    return ap.parse_args()


def save_html(layout, filename: str, title: str, show: bool = True) -> Path:
    """Simpan layout sebagai satu file HTML mandiri di folder output/."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    path.write_text(file_html(layout, INLINE, title, template=_TEMPLATE), encoding="utf-8")
    print(f"Tersimpan: {path}")
    if show:
        webbrowser.open(path.resolve().as_uri())
    return path
