# hlprs: data + math + chrt + map
import json
import os
import textwrap
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import pydeck as pdk
import seaborn as sns

# cols + paths

TABLES = "data/tables/"
CHARTS = "charts/"

# pal
OFF_WHITE = "#F2F0EF"
CARD_WHITE = "#FAF9F8"
OFF_BLACK = "#202020"
SAPPHIRE = "#367FC9"
SAP_DEEP = "#245D99"
SAP_SOFT = "#7FAAD6"
APRICOT = "#E5A071"
APR_DEEP = "#B8622E"
APRICOT_MID = "#D48049"
MUTED = "#575553"
N_GREY = "#8C8884"

# old col names
NAVY = SAPPHIRE
NAVY_BRIGHT = SAPPHIRE
OLIVE = OFF_BLACK
OLV_BRT = SAP_DEEP
TEAL = SAP_DEEP
AMBER = APRICOT
TERRACOTTA = APR_DEEP
STEEL = N_GREY
INK = OFF_BLACK

BRAND_CMAP = LinearSegmentedColormap.from_list(
    "parallax_brand", ["#367FC9", "#F2F0EF", "#E5A071", "#C9723B"]
)

PALETTE = {
    "rent": OFF_BLACK,
    "fare": APRICOT,
    "time": SAPPHIRE,
    "car": N_GREY,
    "best": SAPPHIRE,
    "cheap": APR_DEEP,
    "sapphire": SAPPHIRE,
    "sapphire_deep": SAP_DEEP,
    "sapphire_soft": SAP_SOFT,
    "apricot": APRICOT,
    "apricot_mid": APRICOT_MID,
    "apricot_deep": APR_DEEP,
    "navy": SAPPHIRE,
    "navy_bright": SAPPHIRE,
    "olive": OFF_BLACK,
    "olive_bright": SAP_DEEP,
    "teal": SAP_DEEP,
    "amber": APRICOT,
    "terracotta": APR_DEEP,
    "ink": OFF_BLACK,
    "muted": MUTED,
    "outline": "#CBC6C1",
    "missing": "#DCD8D4",
}

HOME_NAMES = {
    "ROOM": "Single room (shared 4-room flat)",
    "2-ROOM": "2-Room flat",
    "3-ROOM": "3-Room flat",
    "4-ROOM": "4-Room flat",
    "5-ROOM": "5-Room flat",
    "EXECUTIVE": "Executive flat",
}

FLAT_NAMES = {
    "3-RM": "3-Room",
    "4-RM": "4-Room",
    "5-RM": "5-Room",
    "EXEC": "Executive",
}

FLT_COLS = {
    "3-Room": OFF_BLACK,
    "4-Room": SAPPHIRE,
    "5-Room": APRICOT,
    "Executive": APR_DEEP,
}

DRV_LBLS = {
    "km_to_cbd": "Distance from Central Business District (kilometres)",
    "cbd_min": "Public transport commute to Central Business District (minutes)",
    "base": "Starting price or rent in base year (Singapore dollars)",
    "flat_age": "Median flat age (years)",
    "mature": "Mature estate (1 means mature, 0 means non-mature)",
    "mrt_lrt_stations": "Mass Rapid Transit and Light Rail Transit stations",
    "bus_stops_per_km2": "Bus stops per square kilometre",
    "total_dwelling_units": "Total residential dwelling units in town",
}

# csv drop labels
CLEAN_TABLE_NAMES = [
    ("Quarterly Median Rent by Town and Flat Type (2020 to 2026)", "quarterly_rent_2020_2026.csv"),
    ("Yearly Average Median Rent (2020 to 2026)", "rent_yearly_2020_2026.csv"),
    ("Current 2026 Rent by Town and Flat Type", "rent_2026.csv"),
    ("Rental Approvals by Year (2021 to 2026)", "rent_approvals_yearly.csv"),
    ("Quarterly Median Resale Price (2020 to 2026)", "resale_quarterly_2020_2026.csv"),
    ("Yearly Median Resale Price and Flat Age (2020 to 2026)", "resale_2020_2026.csv"),
    ("Ministry of Manpower Median Income by Age (2020 to 2025)", "income_2020_2025.csv"),
    ("Public Transport Commutes (OneMap)", "commute_pt.csv"),
    ("Driving Commutes (OneMap)", "commute_car.csv"),
    ("Town Facts, Dwelling Supply, and Transit Access", "towns.csv"),
    ("Workplace Hubs", "workplaces.csv"),
    ("Full Historical Quarterly Median Rent (2005 to 2026)", "quarterly_rent.csv"),
]


def set_chart_style():
    sns.set_theme(style="whitegrid")
    plt.rcParams["figure.facecolor"] = CARD_WHITE
    plt.rcParams["axes.facecolor"] = CARD_WHITE
    plt.rcParams["axes.edgecolor"] = "#D4D0CB"
    plt.rcParams["axes.linewidth"] = 0.85
    plt.rcParams["grid.color"] = "#E7E4E1"
    plt.rcParams["grid.linewidth"] = 0.75
    plt.rcParams["text.color"] = INK
    plt.rcParams["axes.labelcolor"] = INK
    plt.rcParams["axes.titlecolor"] = INK
    plt.rcParams["axes.titleweight"] = "bold"
    plt.rcParams["xtick.color"] = MUTED
    plt.rcParams["ytick.color"] = MUTED


def money(value):
    return f"S${value:,.0f}"


def load_tables():
    workplaces = pd.read_csv(TABLES + "workplaces.csv")
    # wp full txt
    workplaces["label"] = workplaces["label"].apply(
        lambda s: str(s).replace("(CBD)", "(Central Business District)")
    )
    tables = {
        "rent_2026": pd.read_csv(TABLES + "rent_2026.csv"),
        "rent_approvals_yearly": pd.read_csv(TABLES + "rent_approvals_yearly.csv"),
        "rent_yearly": pd.read_csv(TABLES + "rent_yearly_2020_2026.csv"),
        "quarterly": pd.read_csv(TABLES + "quarterly_rent.csv"),
        "quarterly_2020": pd.read_csv(TABLES + "quarterly_rent_2020_2026.csv"),
        "resale_quarterly": pd.read_csv(TABLES + "resale_quarterly.csv"),
        "resale_2020": pd.read_csv(TABLES + "resale_2020_2026.csv"),
        "resale_age": pd.read_csv(TABLES + "resale_age.csv"),
        "workplaces": workplaces,
        "commute_pt": pd.read_csv(TABLES + "commute_pt.csv"),
        "commute_car": pd.read_csv(TABLES + "commute_car.csv"),
        "towns": pd.read_csv(TABLES + "towns.csv"),
        "income": pd.read_csv(TABLES + "income_2025.csv"),
        "income_2020": pd.read_csv(TABLES + "income_2020_2025.csv"),
        "outline": pd.read_csv(TABLES + "sg_outline.csv"),
    }
    return tables


def blend_colour(t, c_low, c_mid, c_high):
    # 3-col blend
    if t < 0:
        t = 0.0
    if t > 1:
        t = 1.0
    if t <= 0.5:
        u = t * 2.0
        r = int(c_low[0] + u * (c_mid[0] - c_low[0]))
        g = int(c_low[1] + u * (c_mid[1] - c_low[1]))
        b = int(c_low[2] + u * (c_mid[2] - c_low[2]))
    else:
        u = (t - 0.5) * 2.0
        r = int(c_mid[0] + u * (c_high[0] - c_mid[0]))
        g = int(c_mid[1] + u * (c_high[1] - c_mid[1]))
        b = int(c_mid[2] + u * (c_high[2] - c_mid[2]))
    return [r, g, b, 212]


def build_interactive_map(outline, towns, value_dict, tooltip_dict, mode="cost",
                          highlight_dict=None, work_point=None, height=460):
    # pdk poly map
    c_low = (54, 127, 201)     # lo blue
    c_mid = (242, 240, 239)    # mid wht
    c_high = (214, 130, 74)    # hi apr

    valid_vals = [float(v) for v in value_dict.values() if pd.notnull(v)]
    v_min = min(valid_vals) if len(valid_vals) > 0 else 0.0
    v_max = max(valid_vals) if len(valid_vals) > 0 else 1.0
    span = v_max - v_min
    if span <= 0:
        span = 1.0

    def _split_tip(text):
        parts = [p.strip() for p in str(text).split("\n") if p.strip() != ""]
        while len(parts) < 4:
            parts.append("")
        return parts[0], parts[1], parts[2], parts[3]

    poly_rows = []
    for ring_id, part in outline.groupby("ring_id"):
        t_name = str(part.iloc[0]["town"])
        if t_name == "nan":
            t_name = ""
        coords = [[float(r["lon"]), float(r["lat"])] for i, r in part.iterrows()]

        if t_name != "" and t_name in value_dict and pd.notnull(value_dict[t_name]):
            norm = (float(value_dict[t_name]) - v_min) / span
            fill = blend_colour(norm, c_low, c_mid, c_high)
            line = [255, 255, 255, 235]
            line_w = 80
            if highlight_dict is not None and t_name in highlight_dict:
                line = highlight_dict[t_name]
                line_w = 270
            tip = tooltip_dict[t_name] if t_name in tooltip_dict else ""
            title = t_name
        elif t_name != "":
            fill = [208, 204, 200, 175]
            line = [250, 249, 248, 220]
            line_w = 60
            tip = tooltip_dict[t_name] if t_name in tooltip_dict else "Outside current filter or too few transactions"
            title = t_name
        else:
            fill = [225, 222, 219, 115]
            line = [242, 240, 239, 165]
            line_w = 35
            tip = "Non-public-housing planning area"
            title = "Singapore"

        l1, l2, l3, l4 = _split_tip(tip)
        poly_rows.append({
            "polygon": coords,
            "fill": fill,
            "line": line,
            "line_w": line_w,
            "title": title,
            "line1": l1,
            "line2": l2,
            "line3": l3,
            "line4": l4,
        })

    poly_layer = pdk.Layer(
        "PolygonLayer",
        data=pd.DataFrame(poly_rows),
        get_polygon="polygon",
        get_fill_color="fill",
        get_line_color="line",
        get_line_width="line_w",
        line_width_min_pixels=1,
        filled=True,
        stroked=True,
        pickable=True,
        auto_highlight=True,
        highlight_color=[32, 32, 32, 65],
    )

    # lbl nudges
    lbl_offs = {
        "Bishan": [-14, -2],
        "Serangoon": [14, 0],
        "Toa Payoh": [0, -6],
        "Kallang/Whampoa": [-16, 2],
        "Geylang": [16, 0],
        "Woodlands": [-16, 4],
        "Sembawang": [16, -6],
        "Choa Chu Kang": [-14, -8],
        "Bukit Panjang": [18, 6],
        "Bukit Batok": [14, -8],
        "Jurong East": [6, 12],
        "Jurong West": [-16, 6],
        "Punggol": [12, -8],
        "Sengkang": [-8, -2],
        "Hougang": [4, 6],
        "Queenstown": [-10, 0],
        "Bukit Merah": [-10, 10],
        "Central Area": [14, 2],
        "Bedok": [10, -2],
        "Marine Parade": [8, 8],
    }
    label_rows = []
    for i, row in towns.iterrows():
        t_name = row["town"]
        if t_name in value_dict and pd.notnull(value_dict[t_name]):
            label_rows.append({
                "lon": float(row["lon"]),
                "lat": float(row["lat"]),
                "text": t_name,
                "offset": lbl_offs[t_name] if t_name in lbl_offs else [0, 0],
            })

    text_layer = pdk.Layer(
        "TextLayer",
        data=pd.DataFrame(label_rows),
        get_position="[lon, lat]",
        get_text="text",
        get_size=8.5,
        get_pixel_offset="offset",
        get_color=[32, 32, 32, 242],
        background=True,
        get_background_color=[250, 249, 248, 210],
        background_padding=[2, 0],
        get_alignment_baseline="'center'",
    )

    layers = [poly_layer]
    if len(label_rows) > 0:
        layers.append(text_layer)

    if work_point is not None:
        w_lon, w_lat, w_label = work_point
        wp_df = pd.DataFrame([{
            "lon": float(w_lon),
            "lat": float(w_lat),
            "title": "Workplace: " + w_label,
            "line1": "Selected workplace hub",
            "line2": "",
            "line3": "",
            "line4": "",
            "text": "Workplace",
        }])
        wp_dot = pdk.Layer(
            "ScatterplotLayer",
            data=wp_df,
            get_position="[lon, lat]",
            get_radius=620,
            get_fill_color=[32, 32, 32, 255],
            get_line_color=[255, 255, 255, 255],
            line_width_min_pixels=2.5,
            stroked=True,
            pickable=True,
        )
        wp_lbl = pdk.Layer(
            "TextLayer",
            data=wp_df,
            get_position="[lon, lat]",
            get_text="text",
            get_size=9.5,
            get_color=[255, 255, 255, 255],
            background=True,
            get_background_color=[32, 32, 32, 242],
            background_padding=[4, 2],
            get_pixel_offset=[0, -18],
        )
        layers.append(wp_dot)
        layers.append(wp_lbl)

    view = pdk.ViewState(latitude=1.354, longitude=103.822, zoom=10.55, pitch=0)
    deck = pdk.Deck(
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        initial_view_state=view,
        layers=layers,
        tooltip={
            "html": "<b>{title}</b><div><b>{line1}</b></div><div>{line2}</div><div>{line3}</div><div>{line4}</div>",
            "style": {
                "backgroundColor": "#202020",
                "color": "#F2F0EF",
                "fontFamily": "IBM Plex Sans, sans-serif",
                "fontSize": "12px",
                "lineHeight": "1.45",
                "borderRadius": "10px",
                "padding": "9px 13px",
                "maxWidth": "255px",
                "whiteSpace": "normal",
                "zIndex": "9999",
                "pointerEvents": "none",
            },
        },
        height=height,
    )
    return deck, v_min, v_max


def colorbar_html(title_text, v_min, v_max, mode="cost", is_money=True, height=460):
    # cbar html
    grad = "linear-gradient(180deg, #D6824A 0%, #E5A071 22%, #F2F0EF 50%, #367FC9 100%)"
    top_sub, mid_sub, bot_sub = "Highest", "Middle", "Lowest"

    v_mid = (v_min + v_max) / 2.0
    if is_money:
        s_max = f"S${v_max:,.0f}"
        s_mid = f"S${v_mid:,.0f}"
        s_min = f"S${v_min:,.0f}"
    else:
        s_max = f"{v_max:+.1f}%"
        s_mid = f"{v_mid:+.1f}%"
        s_min = f"{v_min:+.1f}%"

    return f"""
    <div class="colorbar-card" style="height:{height}px;">
        <div class="colorbar-title">{title_text}</div>
        <div class="colorbar-body">
            <div class="colorbar-grad" style="background:{grad};"></div>
            <div class="colorbar-labels">
                <span>{s_max}<small>{top_sub}</small></span>
                <span>{s_mid}<small>{mid_sub}</small></span>
                <span>{s_min}<small>{bot_sub}</small></span>
            </div>
        </div>
        <div class="colorbar-foot">Grey means no data or outside filter</div>
    </div>
    """


def draw_town_map(ax, fig, outline, towns, value_dict, cmap_name, bar_label, title_text,
                  highlight_dict=None, work_point=None, label_towns=None):
    # mpl map
    fig.patch.set_facecolor(OFF_WHITE)
    ax.set_facecolor(OFF_WHITE)

    for ring_id, part in outline.groupby("ring_id"):
        ax.plot(part["lon"], part["lat"], color=PALETTE["outline"], linewidth=0.8)

    has_x, has_y, has_v, miss_x, miss_y = [], [], [], [], []
    for i, row in towns.iterrows():
        t_name = row["town"]
        if t_name in value_dict and pd.notnull(value_dict[t_name]):
            has_x.append(row["lon"])
            has_y.append(row["lat"])
            has_v.append(value_dict[t_name])
        else:
            miss_x.append(row["lon"])
            miss_y.append(row["lat"])

    if len(miss_x) > 0:
        ax.scatter(miss_x, miss_y, color=PALETTE["missing"], s=110, edgecolors="#b8b2a6", linewidth=0.6)
    if len(has_x) > 0:
        sc = ax.scatter(has_x, has_y, c=has_v, cmap=cmap_name, s=170, edgecolors=INK, linewidth=0.7)
        cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.05, pad=0.16, shrink=0.7)
        cb.set_label(bar_label)

    if highlight_dict is not None:
        for t_name, ring_colour in highlight_dict.items():
            match = towns[towns["town"] == t_name]
            if len(match) > 0:
                lon, lat = match.iloc[0]["lon"], match.iloc[0]["lat"]
                ax.scatter([lon], [lat], s=320, facecolors="none", edgecolors=ring_colour, linewidth=2.6)
                ax.text(lon + 0.008, lat + 0.008, t_name, fontsize=8.5, color=ring_colour, fontweight="bold")

    if label_towns is not None:
        for t_name in label_towns:
            if highlight_dict is not None and t_name in highlight_dict:
                continue
            match = towns[towns["town"] == t_name]
            if len(match) > 0:
                ax.text(match.iloc[0]["lon"] + 0.006, match.iloc[0]["lat"] + 0.005, t_name, fontsize=7.5, color=INK)

    if work_point is not None:
        w_lon, w_lat, w_label = work_point
        ax.scatter([w_lon], [w_lat], marker="*", s=340, color=NAVY, edgecolors="white", linewidth=0.8)
        ax.text(w_lon + 0.009, w_lat - 0.012, "Workplace: " + w_label, fontsize=8.5, color=NAVY, fontweight="bold")

    ax.set_xlim(103.61, 104.04)
    ax.set_ylim(1.23, 1.48)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title(title_text)
    ax.grid(False)


def save_chart(fig, filename):
    os.makedirs(CHARTS, exist_ok=True)
    path = CHARTS + filename
    fig.savefig(path, facecolor=fig.get_facecolor(), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  chart:", path)


def build_locked_table_html(df, max_height=440, wrap_text=False, page_size=100,
                            money_cols=None, plain_year_cols=None):
    # locked sort tbl
    money_set = set(money_cols) if money_cols is not None else set()
    year_set = set(plain_year_cols) if plain_year_cols is not None else {"Year", "Median lease start year"}
    coord_set = {"Latitude", "Longitude"}

    columns = [str(c) for c in df.columns]
    is_num_col = [bool(pd.api.types.is_numeric_dtype(df[c])) for c in df.columns]

    rows_data = []
    for i, row in df.iterrows():
        entry = []
        for idx, col in enumerate(df.columns):
            val = row[col]
            if pd.isna(val) or str(val).strip() == "":
                entry.append({"d": "-", "v": None})
            elif is_num_col[idx]:
                num = float(val)
                if not np.isfinite(num):
                    entry.append({"d": "-", "v": None})
                    continue
                cname = columns[idx]
                is_whole = abs(num - round(num)) < 1e-6
                if cname in year_set:
                    disp = str(int(round(num)))
                elif cname in money_set:
                    disp = f"S${int(round(num)):,}" if is_whole else f"S${num:,.2f}"
                elif cname in coord_set:
                    disp = f"{num:.4f}"
                elif is_whole:
                    disp = f"{int(round(num)):,}"
                else:
                    disp = f"{num:,.2f}" if abs(num * 10 - round(num * 10)) > 1e-6 else f"{num:,.1f}"
                entry.append({"d": disp, "v": num})
            else:
                txt = str(val)
                entry.append({"d": txt, "v": txt})
        rows_data.append(entry)

    payload = json.dumps(
        {"cols": columns, "num": is_num_col, "rows": rows_data, "pageSize": int(page_size)},
        allow_nan=False,
    ).replace("</", "<\\/")

    total_rows = len(rows_data)
    show_pager = total_rows > page_size
    row_h = 54 if wrap_text else 37
    header_h = 46 if not wrap_text else 42
    pager_h = 46 if show_pager else 0
    vis_rows = min(total_rows, page_size) if total_rows > 0 else 1
    body_h = min(max_height - header_h - pager_h, vis_rows * row_h + 14)
    if body_h < 68:
        body_h = 68
    scr_h = header_h + body_h
    frame_h = scr_h + pager_h + 8

    cell_wrap = "normal" if wrap_text else "nowrap"
    cell_min_w = "min-width: 155px;" if wrap_text else ""

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    background: #F2F0EF;
    font-family: 'IBM Plex Sans', sans-serif;
    color: #202020;
    font-variant-numeric: tabular-nums;
  }}
  .card {{
    background: #FAF9F8;
    border: 1px solid #DCD8D4;
    border-radius: 14px;
    corner-shape: squircle;
    overflow: hidden;
    width: 100%;
  }}
  .scroll-box {{
    width: 100%;
    max-height: {scr_h}px;
    overflow-x: auto;
    overflow-y: auto;
    -webkit-overflow-scrolling: touch;
  }}
  table {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 13px;
    line-height: 1.4;
  }}
  thead th {{
    position: sticky;
    top: 0;
    z-index: 2;
    background: #EFECE9;
    color: #202020;
    font-weight: 600;
    font-size: 12px;
    text-align: left;
    padding: 11px 14px;
    border-bottom: 1.5px solid #D4D0CB;
    white-space: nowrap;
    cursor: pointer;
    user-select: none;
    -webkit-user-select: none;
    transition: background 0.12s ease;
  }}
  thead th:hover {{ background: #E6E2DE; }}
  thead th.num {{ text-align: right; }}
  thead th.active-asc, thead th.active-desc {{
    background: #E8F0F8;
    border-bottom: 2px solid #367FC9;
    color: #202020;
  }}
  .th-inner {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  thead th.num .th-inner {{ justify-content: flex-end; }}
  .arrows {{
    display: inline-flex;
    flex-direction: column;
    line-height: 0.72;
    font-size: 8px;
    color: #9A9590;
  }}
  .arrows .up, .arrows .dn {{ display: block; }}
  thead th.active-asc .arrows .up {{ color: #367FC9; }}
  thead th.active-desc .arrows .dn {{ color: #367FC9; }}
  tbody td {{
    padding: 9px 14px;
    border-bottom: 1px solid #EAE6E2;
    color: #202020;
    vertical-align: middle;
    white-space: {cell_wrap};
    {cell_min_w}
  }}
  tbody td.num {{ text-align: right; }}
  tbody td.muted {{ color: #8A8580; }}
  tbody tr:last-child td {{ border-bottom: none; }}
  tbody tr:hover td {{ background: #F2F0EF; }}
  .empty {{
    text-align: center;
    padding: 22px;
    color: #575553;
    font-size: 13px;
  }}
  .pager {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 14px;
    background: #F2F0EF;
    border-top: 1px solid #DCD8D4;
    font-size: 12px;
    color: #575553;
  }}
  .pager-btns {{ display: flex; align-items: center; gap: 8px; }}
  .pager button {{
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 12px;
    font-weight: 500;
    color: #202020;
    background: #FAF9F8;
    border: 1px solid #CFCBC6;
    border-radius: 8px;
    padding: 4px 11px;
    cursor: pointer;
  }}
  .pager button:hover:not(:disabled) {{
    background: #367FC9;
    border-color: #367FC9;
    color: #FAF9F8;
  }}
  .pager button:disabled {{
    opacity: 0.45;
    cursor: default;
  }}
</style>
</head>
<body>
  <div class="card">
    <div class="scroll-box">
      <table>
        <thead id="th"></thead>
        <tbody id="tb"></tbody>
      </table>
    </div>
    <div id="pg" class="pager" style="display:none;"></div>
  </div>
<script>
(function() {{
  const data = {payload};
  const cols = data.cols;
  const isNum = data.num;
  const pageSize = data.pageSize;
  const rows = data.rows.slice();
  let sortCol = -1;
  let sortDir = 1; // 1 = ascending, -1 = descending
  let page = 1;

  const thEl = document.getElementById("th");
  const tbEl = document.getElementById("tb");
  const pgEl = document.getElementById("pg");

  function sortRows(colIdx) {{
    if (sortCol === colIdx) {{
      sortDir = -sortDir;
    }} else {{
      sortCol = colIdx;
      sortDir = 1;
    }}
    rows.sort(function(a, b) {{
      const va = a[colIdx].v;
      const vb = b[colIdx].v;
      if (va === null && vb === null) return 0;
      if (va === null) return 1;
      if (vb === null) return -1;
      if (isNum[colIdx]) {{
        return (va - vb) * sortDir;
      }}
      return String(va).localeCompare(String(vb), undefined, {{ numeric: true, sensitivity: "base" }}) * sortDir;
    }});
    page = 1;
    render();
  }}

  function renderHead() {{
    thEl.textContent = "";
    const tr = document.createElement("tr");
    cols.forEach(function(name, idx) {{
      const th = document.createElement("th");
      th.setAttribute("draggable", "false");
      th.setAttribute("title", "Click to sort ascending or descending");
      th.oncontextmenu = function() {{ return false; }};
      th.ondragstart = function() {{ return false; }};
      if (isNum[idx]) th.classList.add("num");
      if (sortCol === idx) {{
        th.classList.add(sortDir === 1 ? "active-asc" : "active-desc");
        th.setAttribute("aria-sort", sortDir === 1 ? "ascending" : "descending");
      }} else {{
        th.setAttribute("aria-sort", "none");
      }}
      const inner = document.createElement("span");
      inner.className = "th-inner";
      const lbl = document.createElement("span");
      lbl.textContent = name;
      const arrows = document.createElement("span");
      arrows.className = "arrows";
      const up = document.createElement("span");
      up.className = "up";
      up.textContent = "\\u25B2";
      const dn = document.createElement("span");
      dn.className = "dn";
      dn.textContent = "\\u25BC";
      arrows.appendChild(up);
      arrows.appendChild(dn);
      inner.appendChild(lbl);
      inner.appendChild(arrows);
      th.appendChild(inner);
      th.addEventListener("click", function() {{ sortRows(idx); }});
      tr.appendChild(th);
    }});
    thEl.appendChild(tr);
  }}

  function renderBody() {{
    tbEl.textContent = "";
    if (rows.length === 0) {{
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = Math.max(1, cols.length);
      td.className = "empty";
      td.textContent = "No matching rows.";
      tr.appendChild(td);
      tbEl.appendChild(tr);
      return;
    }}
    const start = (page - 1) * pageSize;
    const end = Math.min(rows.length, start + pageSize);
    const frag = document.createDocumentFragment();
    for (let r = start; r < end; r++) {{
      const tr = document.createElement("tr");
      const row = rows[r];
      for (let c = 0; c < cols.length; c++) {{
        const td = document.createElement("td");
        if (isNum[c]) td.classList.add("num");
        if (row[c].v === null) td.classList.add("muted");
        td.textContent = row[c].d;
        tr.appendChild(td);
      }}
      frag.appendChild(tr);
    }}
    tbEl.appendChild(frag);
  }}

  function renderPager() {{
    if (rows.length <= pageSize) {{
      pgEl.style.display = "none";
      return;
    }}
    pgEl.style.display = "flex";
    pgEl.textContent = "";
    const totalPages = Math.ceil(rows.length / pageSize);
    const start = (page - 1) * pageSize + 1;
    const end = Math.min(rows.length, page * pageSize);

    const info = document.createElement("span");
    info.textContent = "Showing rows " + start.toLocaleString() + " to " + end.toLocaleString() + " of " + rows.length.toLocaleString();

    const btns = document.createElement("div");
    btns.className = "pager-btns";

    const prev = document.createElement("button");
    prev.type = "button";
    prev.textContent = "Previous";
    prev.disabled = page <= 1;
    prev.addEventListener("click", function() {{ page--; render(); }});

    const pLbl = document.createElement("span");
    pLbl.textContent = "Page " + page + " of " + totalPages;

    const next = document.createElement("button");
    next.type = "button";
    next.textContent = "Next";
    next.disabled = page >= totalPages;
    next.addEventListener("click", function() {{ page++; render(); }});

    btns.appendChild(prev);
    btns.appendChild(pLbl);
    btns.appendChild(next);
    pgEl.appendChild(info);
    pgEl.appendChild(btns);
  }}

  function render() {{
    renderHead();
    renderBody();
    renderPager();
  }}

  render();
}})();
</script>
</body>
</html>"""
    return html, int(frame_h)

# math

HRS_PM = 173       # 40h*52/12
WKS_PM = 52 / 12
CAR_EXT_MIN = 5           # park+walk
GRW_TYPES = ["3-RM", "4-RM", "5-RM", "EXEC"]
DRIVER_KEYS = [
    "km_to_cbd", "cbd_min", "base", "flat_age",
    "mature", "mrt_lrt_stations", "bus_stops_per_km2", "total_dwelling_units",
]


def format_quarter(q):
    # qtr str
    return q[0:4] + " Quarter " + q[-1]


def age_to_band(age):
    # age->band
    if age <= 19:
        return "15 to 19"
    if age <= 24:
        return "20 to 24"
    if age <= 29:
        return "25 to 29"
    if age <= 34:
        return "30 to 34"
    if age <= 39:
        return "35 to 39"
    if age <= 44:
        return "40 to 44"
    if age <= 49:
        return "45 to 49"
    if age <= 54:
        return "50 to 54"
    if age <= 59:
        return "55 to 59"
    return "60 and over"


def get_age_income(tables, age_group):
    inc = tables["income"]
    row = inc.query("age_group == @age_group")
    if len(row) == 0:
        return 4170
    return int(row.iloc[0]["average"])


def get_income_for_age(tables, age):
    band = age_to_band(age)
    return band, get_age_income(tables, band)


def get_workplace_row(tables, workplace_name):
    wp = tables["workplaces"]
    return wp.query("workplace == @workplace_name").iloc[0]


def get_rent(rent_df, town_name, home_type, min_n, room_div):
    # 26 med rent
    if home_type == "ROOM":
        match = rent_df.query('town == @town_name and flat_type == "4-ROOM"')
        if len(match) == 0 or match.iloc[0]["rentals"] < min_n:
            return None
        r = match.iloc[0]
        return {
            "rent": float(r["median_rent"]) / room_div,
            "p25": float(r["p25"]) / room_div,
            "p75": float(r["p75"]) / room_div,
            "rentals": int(r["rentals"]),
            "basis": f"4-Room median divided by {room_div:g}",
        }

    match = rent_df.query("town == @town_name and flat_type == @home_type")
    if len(match) == 0 or match.iloc[0]["rentals"] < min_n:
        return None
    r = match.iloc[0]
    pretty = home_type.replace("-", " ").title().replace(" ", "-")
    if home_type == "EXECUTIVE":
        pretty = "Executive"
    return {
        "rent": float(r["median_rent"]),
        "p25": float(r["p25"]),
        "p75": float(r["p75"]),
        "rentals": int(r["rentals"]),
        "basis": pretty + " flat median",
    }


def get_commute(tables, town_name, workplace_name, mode, car_km_cost):
    # 1-way cmt
    if mode == "car":
        car_df = tables["commute_car"]
        match = car_df.query("town == @town_name and workplace == @workplace_name")
        if len(match) == 0:
            return None
        r = match.iloc[0]
        park_day = float(get_workplace_row(tables, workplace_name)["park_per_day"])
        return {
            "min": float(r["drive_min"]) + CAR_EXT_MIN,
            "cost": float(r["drive_km"]) * car_km_cost + park_day / 2,
            "km": float(r["drive_km"]),
        }

    pt_df = tables["commute_pt"]
    match = pt_df.query("town == @town_name and workplace == @workplace_name")
    if len(match) == 0:
        return None
    r = match.iloc[0]
    return {
        "min": float(r["median_min"]),
        "fastest": float(r["fastest_min"]),
        "slowest": float(r["slowest_min"]),
        "cost": float(r["fare"]),
        "transfers": float(r["transfers"]),
        "walk": float(r["walk_min"]),
    }


def rank_towns(tables, hub, hub2, income, share, home, mode, days, time_value, max_min,
               car_km=0.30, car_fixed=1500, room_div=3.0, min_n=20):
    # rank 27
    hub_list = [hub]
    if hub2 != "":
        hub_list.append(hub2)
    workers = len(hub_list)

    budget = income * share / 100
    trips = days * WKS_PM * 2
    hr_val = (income / workers / HRS_PM) * (time_value / 100)

    towns_df = tables["towns"]
    rent_df = tables["rent_2026"]

    rows = []
    legs_by_town = {}

    for i, t_row in towns_df.iterrows():
        t_name = t_row["town"]
        r_info = get_rent(rent_df, t_name, home, min_n, room_div)

        if r_info is None:
            rows.append({
                "town": t_name, "missing": "rent", "rent": np.nan, "p25": np.nan, "p75": np.nan,
                "rentals": 0, "basis": "", "fare": np.nan, "time": np.nan, "fixed": np.nan,
                "total": np.nan, "sum_min": np.nan, "max_min_trip": np.nan,
                "ok_budget": False, "ok_time": False, "over": np.nan,
            })
            continue

        legs = []
        rt_miss = False
        for h_name in hub_list:
            leg = get_commute(tables, t_name, h_name, mode, car_km)
            if leg is None:
                rt_miss = True
                break
            legs.append(leg)

        if rt_miss:
            rows.append({
                "town": t_name, "missing": "route", "rent": np.nan, "p25": np.nan, "p75": np.nan,
                "rentals": 0, "basis": "", "fare": np.nan, "time": np.nan, "fixed": np.nan,
                "total": np.nan, "sum_min": np.nan, "max_min_trip": np.nan,
                "ok_budget": False, "ok_time": False, "over": np.nan,
            })
            continue

        legs_by_town[t_name] = legs
        fare_total = 0.0
        time_total = 0.0
        mins = []
        for leg in legs:
            fare_total += leg["cost"] * trips
            time_total += (leg["min"] / 60) * trips * hr_val
            mins.append(leg["min"])

        fixed_cost = car_fixed * workers if mode == "car" else 0.0

        rows.append({
            "town": t_name,
            "missing": "",
            "rent": r_info["rent"],
            "p25": r_info["p25"],
            "p75": r_info["p75"],
            "rentals": r_info["rentals"],
            "basis": r_info["basis"],
            "fare": fare_total,
            "time": time_total,
            "fixed": fixed_cost,
            "total": r_info["rent"] + fare_total + time_total + fixed_cost,
            "sum_min": sum(mins),
            "max_min_trip": max(mins),
            "ok_budget": r_info["rent"] <= budget + 0.0001,
            "ok_time": max(mins) <= max_min,
            "over": r_info["rent"] - budget,
        })

    df = pd.DataFrame(rows)
    valid = df[df["missing"] == ""].copy()
    missing_df = df[df["missing"] != ""].copy()

    eligible = valid[(valid["ok_budget"]) & (valid["ok_time"])].copy()
    eligible = eligible.sort_values("total", kind="mergesort").reset_index(drop=True)

    too_far = valid[(valid["ok_budget"]) & (valid["ok_time"] == False)].sort_values("total", kind="mergesort")
    over_budget = valid[valid["ok_budget"] == False].sort_values("total", kind="mergesort")

    eligible["rank"] = list(range(1, len(eligible) + 1))
    table = pd.concat([eligible, too_far, over_budget, missing_df], ignore_index=True)

    best, cheap, saving, break_even = None, None, 0.0, None
    if len(eligible) > 0:
        best = eligible.iloc[0]
        cheap = eligible.sort_values(["rent", "total"], kind="mergesort").iloc[0]
        saving = float(cheap["total"] - best["total"])
        if best["town"] != cheap["town"]:
            diff_min = float(cheap["sum_min"] - best["sum_min"])
            diff_money = float(
                (best["rent"] + best["fare"] + best["fixed"])
                - (cheap["rent"] + cheap["fare"] + cheap["fixed"])
            )
            if diff_min > 0:
                break_even = max(0.0, diff_money / (trips * diff_min / 60))

    return {
        "table": table,
        "eligible": eligible,
        "best": best,
        "cheap": cheap,
        "budget": budget,
        "hourly_time_val": hr_val,
        "trips": trips,
        "saving": saving,
        "break_even": break_even,
        "hub_list": hub_list,
        "legs_by_town": legs_by_town,
    }


def get_market_series(tables, market="rent"):
    # mkt df
    if market == "resale":
        return tables["resale_quarterly"], "median_price"
    return tables["quarterly"], "median_rent"


def get_latest_quarters(series_df):
    qs = list(series_df["quarter"].unique())
    qs.sort()
    return qs[-4:]


def get_period_label(series_df, base_year):
    all_q = list(series_df["quarter"].unique())
    all_q.sort()
    latest_q = all_q[-1]
    if base_year == 2026:
        return f"2026 Quarter 1 to {format_quarter(latest_q)}"
    return f"{base_year} average to {format_quarter(latest_q)}"


def get_growth(series_df, flat_type, base_year=2020, value_col="median_rent"):
    # town grw%
    all_q = list(series_df["quarter"].unique())
    all_q.sort()
    sub = series_df.query("flat_type == @flat_type")

    if base_year == 2026:
        q_start = "2026-Q1"
        q_end = all_q[-1]
        base_sub = sub[sub["quarter"] == q_start]
        late_sub = sub[sub["quarter"] == q_end]
        base_stats = base_sub.groupby("town")[value_col].agg(["mean", "count"])
        late_stats = late_sub.groupby("town")[value_col].agg(["mean", "count"])
        min_req = 1
    else:
        base_qs = [q for q in all_q if q[0:4] == str(base_year)]
        latest_qs = all_q[-4:]
        base_sub = sub.query("quarter in @base_qs")
        late_sub = sub.query("quarter in @latest_qs")
        base_stats = base_sub.groupby("town")[value_col].agg(["mean", "count"])
        late_stats = late_sub.groupby("town")[value_col].agg(["mean", "count"])
        min_req = 3

    base_stats = base_stats[base_stats["count"] >= min_req]
    late_stats = late_stats[late_stats["count"] >= min_req]

    rows = []
    for t_name in base_stats.index:
        if t_name in late_stats.index:
            b_val = float(base_stats.at[t_name, "mean"])
            l_val = float(late_stats.at[t_name, "mean"])
            g_pct = (l_val / b_val - 1) * 100
            rows.append({
                "town": t_name,
                "flat_type": flat_type,
                "base": b_val,
                "latest": l_val,
                "diff": l_val - b_val,
                "growth": g_pct,
            })

    if len(rows) == 0:
        return pd.DataFrame({"town": [], "flat_type": [], "base": [], "latest": [], "diff": [], "growth": []})
    return pd.DataFrame(rows).sort_values("growth", ascending=False, kind="mergesort").reset_index(drop=True)


def get_all_growth(series_df, base_year=2020, value_col="median_rent"):
    # all ft grw
    parts = [get_growth(series_df, ft, base_year, value_col) for ft in GRW_TYPES]
    combined = pd.concat(parts, ignore_index=True)
    if len(combined) == 0:
        return combined
    return combined.sort_values("growth", ascending=False, kind="mergesort").reset_index(drop=True)


def get_national_series(series_df, flat_type, value_col="median_rent"):
    # sg med >=5
    sub = series_df.query("flat_type == @flat_type")
    stats = sub.groupby("quarter")[value_col].agg(["median", "count"]).reset_index()
    stats = stats[stats["count"] >= 5].copy()
    return stats[["quarter", "median"]].sort_values("quarter").reset_index(drop=True)


def quarter_to_num(q):
    return int(q[0:4]) + (int(q[-1]) - 1) / 4


def build_driver_table(tables, base_year=2020, market="rent"):
    # join drvs
    series_df, value_col = get_market_series(tables, market)
    df = get_all_growth(series_df, base_year, value_col)
    if len(df) == 0:
        return df

    towns = tables["towns"].set_index("town")
    df["km_to_cbd"] = df["town"].map(towns["km_to_cbd"])
    df["mature"] = df["town"].map(towns["mature"])
    df["mrt_lrt_stations"] = df["town"].map(towns["mrt_lrt_stations"])
    df["bus_stops_per_km2"] = df["town"].map(towns["bus_stops_per_km2"])
    df["total_dwelling_units"] = df["town"].map(towns["total_dwelling_units"])

    cbd_pt = tables["commute_pt"].query('workplace == "Raffles Place"').set_index("town")
    df["cbd_min"] = df["town"].map(cbd_pt["median_min"])

    resale = tables["resale_age"].query("sales >= 20").copy()
    resale["pair_key"] = resale["town"] + "|" + resale["flat_type"]
    age_lookup = resale.set_index("pair_key")["flat_age"]
    df["pair_key"] = df["town"] + "|" + df["flat_type"]
    df["flat_age"] = df["pair_key"].map(age_lookup)
    df = df.drop("pair_key", axis=1)
    return df


def calc_corr(x, y):
    # pearson r
    ax = np.array(x, dtype=float)
    ay = np.array(y, dtype=float)
    if len(ax) < 3:
        return None
    dx = ax - np.mean(ax)
    dy = ay - np.mean(ay)
    denom = np.sqrt(np.sum(dx ** 2) * np.sum(dy ** 2))
    if denom == 0:
        return None
    return float(np.sum(dx * dy) / denom)


def calc_corr_within(driver_df, col_name):
    # within-ft r
    if len(driver_df) == 0 or col_name not in driver_df.columns:
        return None
    sub = driver_df[driver_df[col_name].notnull()].copy()
    counts = sub.groupby("flat_type")["flat_type"].transform("count")
    sub = sub[counts >= 3].copy()
    x_diff = sub[col_name] - sub.groupby("flat_type")[col_name].transform("mean")
    y_diff = sub["growth"] - sub.groupby("flat_type")["growth"].transform("mean")
    return calc_corr(x_diff, y_diff)


def fit_line(x, y):
    # lin fit
    ax = np.array(x, dtype=float)
    ay = np.array(y, dtype=float)
    dx = ax - np.mean(ax)
    dy = ay - np.mean(ay)
    denom = np.sum(dx ** 2)
    if denom == 0:
        return 0.0, float(np.mean(ay))
    slope = float(np.sum(dx * dy) / denom)
    intercept = float(np.mean(ay) - slope * np.mean(ax))
    return slope, intercept

# grw chrts



def _dollar_formatter():
    return mticker.FuncFormatter(lambda x, pos: f"S${x:,.0f}")


def _wrap_label(text, width=30):
    return "\n".join(textwrap.wrap(text, width=width))


def _driver_title(col_name, market_label):
    if col_name == "base":
        if market_label.lower() == "resale":
            return "Starting resale price in base year (Singapore dollars)"
        return "Starting monthly rent in base year (Singapore dollars)"
    return DRV_LBLS[col_name]


def _quarter_ticks(ax, start_year, end_year):
    years = list(range(int(start_year), int(end_year) + 1))
    if len(years) > 8:
        years = list(range(int(end_year), int(start_year) - 1, -2))[::-1]
    ax.set_xticks(years)
    ax.set_xticklabels([str(y) for y in years])


def make_fastest_bar_chart(growth_df, base_year, latest_q, top_n=12, market_label="Rental"):
    top = growth_df.head(top_n).copy()
    top = top.sort_values("growth", ascending=True).reset_index(drop=True)
    n = len(top)

    # top3 apr rest blue
    colours = []
    for i in range(n):
        if i == n - 1:
            colours.append(PALETTE["apricot_deep"])
        elif i >= n - 3:
            colours.append(PALETTE["apricot"])
        else:
            colours.append(PALETTE["sapphire_soft"])

    fig, ax = plt.subplots(figsize=(7.0, max(3.9, 0.36 * n + 1.2)))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    ax.barh(top["label"], top["growth"], color=colours, height=0.66)

    g_min = float(top["growth"].min()) if n > 0 else 0.0
    g_max = float(top["growth"].max()) if n > 0 else 1.0
    pad = max(0.8, (max(g_max, 0.0) - min(g_min, 0.0)) * 0.03)

    for i in range(n):
        val = float(top.iloc[i]["growth"])
        weight = "bold" if i >= n - 3 else "normal"
        if val >= 0:
            ax.text(val + pad, i, f"{val:+.1f}%", va="center", ha="left", fontsize=8.5, color=PALETTE["ink"], fontweight=weight)
        else:
            ax.text(val - pad, i, f"{val:+.1f}%", va="center", ha="right", fontsize=8.5, color=PALETTE["ink"], fontweight=weight)

    left_lim = min(0.0, g_min - pad * 6.5)
    right_lim = max(0.0, g_max + pad * 6.5)
    if right_lim - left_lim < 2.0:
        right_lim = left_lim + 2.0
    ax.set_xlim(left_lim, right_lim)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
    ax.axvline(0, color=PALETTE["ink"], linewidth=0.9, alpha=0.7)

    period_txt = f"2026 Quarter 1 to {format_quarter(latest_q)}" if base_year == 2026 else f"{base_year} to {format_quarter(latest_q)}"
    ax.set_xlabel(f"{market_label} percentage change (%)")
    ax.set_ylabel("")
    ax.set_title(f"Top {n} highest {market_label.lower()} changes\n({period_txt})", loc="left", pad=10, fontsize=10.5)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_town_compare_chart(series_df, value_col, flat_type_code, town1, town2="",
                            base_year=2020, start_year=2020, market_label="Rental", use_index=False):
    # cmp 1-2 vs sg
    fig, ax = plt.subplots(figsize=(10.4, 4.7))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    start_q = str(start_year) + "-Q1"
    ft_name = FLAT_NAMES[flat_type_code]
    plotted = False

    def _to_index(df_sub, col):
        vals = df_sub[col].astype(float).copy()
        if not use_index:
            return vals
        if base_year == 2026:
            base_vals = df_sub[df_sub["quarter"] == "2026-Q1"][col]
        else:
            base_vals = df_sub[df_sub["quarter"].str.slice(0, 4) == str(base_year)][col]
        if len(base_vals) > 0 and float(base_vals.mean()) != 0:
            return vals / float(base_vals.mean()) * 100.0
        return vals

    # sg med
    nat = get_national_series(series_df, flat_type_code, value_col)
    nat = nat[nat["quarter"] >= start_q].copy()
    if len(nat) > 0:
        nat["t"] = nat["quarter"].apply(quarter_to_num)
        ax.plot(
            nat["t"], _to_index(nat, "median"),
            label=f"Singapore median ({ft_name})",
            color=PALETTE["apricot_mid"], linestyle="--", linewidth=2.0,
        )
        plotted = True

    # t1 line
    sub1 = series_df.query("town == @town1 and flat_type == @flat_type_code").copy()
    sub1 = sub1[sub1["quarter"] >= start_q].sort_values("quarter")
    if len(sub1) > 0:
        sub1["t"] = sub1["quarter"].apply(quarter_to_num)
        ax.plot(
            sub1["t"], _to_index(sub1, value_col),
            label=f"{town1} ({ft_name})",
            color=PALETTE["sapphire"], linewidth=2.8, marker="o", markersize=4.0,
        )
        plotted = True

    # t2 line
    if town2 != "":
        sub2 = series_df.query("town == @town2 and flat_type == @flat_type_code").copy()
        sub2 = sub2[sub2["quarter"] >= start_q].sort_values("quarter")
        if len(sub2) > 0:
            sub2["t"] = sub2["quarter"].apply(quarter_to_num)
            ax.plot(
                sub2["t"], _to_index(sub2, value_col),
                label=f"{town2} ({ft_name})",
                color=PALETTE["ink"], linewidth=2.8, marker="s", markersize=4.0,
            )
            plotted = True

    if not plotted:
        ax.text(0.5, 0.5, "Not enough quarterly data for this town and flat type.", ha="center", va="center", transform=ax.transAxes)
    else:
        ax.axvspan(2022, 2024, color="#F6EBE3", alpha=0.8, zorder=0)
        if base_year == 2026:
            ax.axvline(2026, color=PALETTE["ink"], linestyle=":", linewidth=1.2, alpha=0.75)
        else:
            ax.axvline(base_year, color=PALETTE["ink"], linestyle=":", linewidth=1.2, alpha=0.75)
        _quarter_ticks(ax, start_year, 2026)

    if use_index:
        base_txt = "2026 Quarter 1 = 100" if base_year == 2026 else f"{base_year} average = 100"
        ax.set_ylabel(f"Index ({base_txt})")
    elif market_label.lower() == "resale":
        ax.set_ylabel("Median resale price (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())
    else:
        ax.set_ylabel("Median monthly rent (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())

    unit_word = "resale price" if market_label.lower() == "resale" else "monthly rent"
    if town2 != "":
        title = f"{town1} versus {town2}: quarterly median {ft_name} {unit_word}"
    else:
        title = f"{town1}: quarterly median {ft_name} {unit_word}"
    ax.set_xlabel("Year")
    ax.set_title(title, loc="left", pad=10, fontsize=10.5)
    ax.legend(fontsize=8.3, loc="upper left", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0")
    ax.grid(axis="y", linestyle="--", alpha=0.55)
    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_trend_chart(series_df, flat_types, base_year=2020, start_year=2020,
                     extra_towns=None, use_index=False, value_col="median_rent", market_label="Rental"):
    fig, ax = plt.subplots(figsize=(9.5, 4.1))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    start_q = str(start_year) + "-Q1"
    for ft in flat_types:
        nat = get_national_series(series_df, ft, value_col)
        nat = nat[nat["quarter"] >= start_q].copy()
        if len(nat) == 0:
            continue
        nat["t"] = nat["quarter"].apply(quarter_to_num)
        vals = nat["median"].astype(float).copy()
        if use_index:
            if base_year == 2026:
                base_vals = nat[nat["quarter"] == "2026-Q1"]["median"]
            else:
                base_vals = nat[nat["quarter"].str.slice(0, 4) == str(base_year)]["median"]
            if len(base_vals) > 0 and float(base_vals.mean()) != 0:
                vals = vals / float(base_vals.mean()) * 100.0
        label = "Singapore median - " + FLAT_NAMES[ft]
        ax.plot(nat["t"], vals, label=label, color=FLT_COLS[FLAT_NAMES[ft]], linewidth=2.4)

    if extra_towns is not None and len(extra_towns) > 0:
        town_ft = flat_types[0]
        ext_cols = [PALETTE["sapphire"], PALETTE["ink"], PALETTE["apricot_deep"], PALETTE["sapphire_soft"]]
        for i in range(len(extra_towns)):
            t_name = extra_towns[i]
            sub = series_df.query("town == @t_name and flat_type == @town_ft").copy()
            sub = sub[sub["quarter"] >= start_q].sort_values("quarter")
            if len(sub) > 0:
                sub["t"] = sub["quarter"].apply(quarter_to_num)
                vals = sub[value_col].astype(float).copy()
                if use_index:
                    if base_year == 2026:
                        base_vals = sub[sub["quarter"] == "2026-Q1"][value_col]
                    else:
                        base_vals = sub[sub["quarter"].str.slice(0, 4) == str(base_year)][value_col]
                    if len(base_vals) > 0 and float(base_vals.mean()) != 0:
                        vals = vals / float(base_vals.mean()) * 100.0
                ax.plot(
                    sub["t"], vals, label=t_name + " (" + FLAT_NAMES[town_ft] + ")",
                    color=ext_cols[i % len(ext_cols)], linestyle="--", linewidth=2.0,
                )

    # 22-23 band
    ax.axvspan(2022, 2024, color="#F6EBE3", alpha=0.8, zorder=0)
    ax.axvline(2022, color=PALETTE["apricot"], linestyle=":", linewidth=1.1, alpha=0.9)
    ax.axvline(2024, color=PALETTE["apricot"], linestyle=":", linewidth=1.1, alpha=0.9)
    _quarter_ticks(ax, start_year, 2026)

    ax.set_xlabel("Year")
    if use_index:
        base_txt = "2026 Quarter 1 = 100" if base_year == 2026 else f"{base_year} average = 100"
        ax.set_ylabel(f"Index ({base_txt})")
    elif market_label.lower() == "resale":
        ax.set_ylabel("Median resale price (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())
    else:
        ax.set_ylabel("Median monthly rent (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())

    noun = "resale price" if market_label.lower() == "resale" else "monthly rent"
    ax.set_title(
        f"Quarterly median Housing and Development Board {noun} ({start_year} to 2026)\nShaded area: 2022 to 2023 surge period",
        loc="left", pad=10, fontsize=10.5,
    )
    ax.legend(fontsize=8.0, loc="upper left", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0", ncol=2)
    ax.grid(axis="y", linestyle="--", alpha=0.55)
    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_driver_scatter(driver_df, col_name, base_year, flat_filter="ALL", market_label="Rental"):
    sub = driver_df.copy()
    if flat_filter != "ALL":
        sub = sub[sub["flat_type"] == flat_filter].copy()
    sub = sub[sub[col_name].notnull()].copy()
    sub["Flat type"] = sub["flat_type"].map(FLAT_NAMES)

    corr_val = calc_corr_within(driver_df, col_name)

    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    if len(sub) > 0:
        sns.scatterplot(
            data=sub, x=col_name, y="growth", hue="Flat type",
            palette=FLT_COLS, s=68, edgecolor=CARD_WHITE, linewidth=0.7, ax=ax,
        )
        if len(sub) >= 3:
            slope, intercept = fit_line(sub[col_name], sub["growth"])
            xs = np.linspace(sub[col_name].min(), sub[col_name].max(), 40)
            ax.plot(xs, slope * xs + intercept, color=PALETTE["ink"], linewidth=1.7, linestyle="--")
        ax.legend(fontsize=8.0, title="", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0")
    else:
        ax.text(0.5, 0.5, "Not enough data points for this factor.", ha="center", va="center", transform=ax.transAxes)

    if col_name == "base":
        ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
        ax.xaxis.set_major_formatter(_dollar_formatter())
        ax.tick_params(axis="x", labelsize=8.5)
    elif col_name == "total_dwelling_units":
        ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=4, steps=[1, 2, 5, 10]))
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, pos: f"{x:,.0f}"))
        ax.tick_params(axis="x", labelsize=8.5)

    xlabel_txt = _driver_title(col_name, market_label)
    ax.set_xlabel(xlabel_txt, fontsize=9.0)
    y_period = "2026 Quarter 1 to latest 2026" if base_year == 2026 else f"{base_year} to 2026"
    ax.set_ylabel(f"{market_label} change, {y_period} (%)")

    if corr_val is not None:
        title = f"{_wrap_label(xlabel_txt, 54)}\nPearson correlation coefficient = {corr_val:+.2f}"
    else:
        title = _wrap_label(xlabel_txt, 54)
    ax.set_title(title, loc="left", pad=10, fontsize=9.8)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_driver_corr_chart(driver_df, market_label="Rental"):
    rows = []
    for k in DRIVER_KEYS:
        val = calc_corr_within(driver_df, k)
        if val is not None:
            rows.append({
                "driver": _wrap_label(_driver_title(k, market_label), 32),
                "corr": val,
            })

    fig, ax = plt.subplots(figsize=(6.8, max(4.3, 0.58 * len(rows) + 1.0)))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    if len(rows) == 0:
        ax.text(0.5, 0.5, "Not enough data to calculate correlations.", ha="center", va="center", transform=ax.transAxes)
        fig.tight_layout()
        return fig

    cr = pd.DataFrame(rows).sort_values("corr", ascending=True).reset_index(drop=True)
    colours = [PALETTE["sapphire"] if v < 0 else PALETTE["apricot"] for v in cr["corr"]]

    ax.barh(cr["driver"], cr["corr"], color=colours, height=0.62)
    ax.axvline(0, color=PALETTE["ink"], linewidth=1.0)
    for i in range(len(cr)):
        val = float(cr.iloc[i]["corr"])
        if val >= 0:
            ax.text(val + 0.03, i, f"{val:+.2f}", va="center", ha="left", fontsize=8.5, fontweight="bold")
        else:
            ax.text(val - 0.03, i, f"{val:+.2f}", va="center", ha="right", fontsize=8.5, fontweight="bold")

    ax.set_xlim(-1.12, 1.12)
    ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.tick_params(axis="y", labelsize=8.0)
    ax.set_xlabel("Pearson correlation coefficient (within each flat type)")
    ax.set_ylabel("")
    ax.set_title(f"All factors versus {market_label.lower()} percentage change", loc="left", pad=10, fontsize=10.2)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig

# bv + wp chrts





def make_breakdown_chart(result, hub_label, width=6.6):
    elig = result["eligible"]
    top = elig.head(10).copy()

    cheap = result["cheap"]
    best = result["best"]
    if cheap is not None and cheap["town"] not in list(top["town"]):
        top = pd.concat([top, elig[elig["town"] == cheap["town"]]], ignore_index=True)

    # rev #1 top
    top = top.iloc[::-1].reset_index(drop=True)

    names = list(top["town"])
    rent_vals = np.array(top["rent"])
    fare_vals = np.array(top["fare"])
    time_vals = np.array(top["time"])
    car_vals = np.array(top["fixed"])
    has_car = float(np.sum(car_vals)) > 0

    fig, ax = plt.subplots(figsize=(width, max(3.9, 0.40 * len(top) + 1.3)))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    fare_label = "Fuel and parking" if has_car else "Fares"
    ax.barh(names, rent_vals, color=PALETTE["rent"], label="Rent", height=0.64)
    ax.barh(names, fare_vals, left=rent_vals, color=PALETTE["fare"], label=fare_label, height=0.64)
    left_time = rent_vals + fare_vals
    ax.barh(names, time_vals, left=left_time, color=PALETTE["time"], label="Travel time", height=0.64)
    left_car = left_time + time_vals
    if has_car:
        ax.barh(names, car_vals, left=left_car, color=PALETTE["car"], label="Car ownership", height=0.64)

    totals = left_car + car_vals
    offset = max(18.0, float(np.max(totals)) * 0.015)
    for i in range(len(names)):
        t_name = names[i]
        tot = totals[i]
        tag = ""
        text_colour = PALETTE["ink"]
        weight = "normal"
        if best is not None and t_name == best["town"]:
            tag = "  best value"
            text_colour = PALETTE["sapphire_deep"]
            weight = "bold"
        elif cheap is not None and t_name == cheap["town"]:
            tag = "  cheapest rent"
            text_colour = PALETTE["apricot_deep"]
            weight = "bold"
        ax.text(tot + offset, i, money(tot) + tag, va="center", fontsize=8.3, color=text_colour, fontweight=weight)

    ax.set_xlim(0, float(np.max(totals)) * 1.48)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=4, steps=[1, 2, 5, 10]))
    ax.xaxis.set_major_formatter(_dollar_formatter())
    ax.tick_params(axis="x", labelsize=8.5)
    ax.set_xlabel("Monthly cost (Singapore dollars)")
    ax.set_ylabel("")
    ax.set_title("True monthly cost for " + hub_label, loc="left", pad=26, fontsize=10.0)
    ax.legend(fontsize=8.0, loc="lower left", bbox_to_anchor=(-0.01, 1.01), ncol=4, frameon=False, handlelength=1.4, columnspacing=1.1)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_cost_map(tables, result, hub_row, width=7.2):
    elig = result["eligible"]
    best = result["best"]
    cheap = result["cheap"]

    val_dict = {}
    for i, row in elig.iterrows():
        val_dict[row["town"]] = row["total"]

    highlight = {}
    title = "True monthly cost by town"
    if best is not None:
        highlight[best["town"]] = PALETTE["ink"]
        title = f"Best value: {best['town']} (off black)"
        if cheap is not None and cheap["town"] != best["town"]:
            highlight[cheap["town"]] = PALETTE["apricot_deep"]
            title = title + f" | Cheapest rent: {cheap['town']} (apricot)"

    work_point = (float(hub_row["lon"]), float(hub_row["lat"]), hub_row["label"])
    fig, ax = plt.subplots(figsize=(width, width * 0.65))
    draw_town_map(
        ax, fig, tables["outline"], tables["towns"], val_dict,
        BRAND_CMAP, "True monthly cost (Singapore dollars); grey means outside filter or too few rentals",
        title, highlight_dict=highlight, work_point=work_point,
    )
    fig.tight_layout()
    return fig


def make_workplace_chart(ans_df, figsize=(10.6, 5.0)):
    a = ans_df[ans_df["best_cost"].notnull()].sort_values("saving", ascending=True).reset_index(drop=True)
    y_pos = np.arange(len(a))

    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    span = max(300.0, float(max(a["best_cost"].max(), a["cheap_cost"].max()) - min(a["best_cost"].min(), a["cheap_cost"].min())))
    text_pad = max(24.0, span * 0.04)

    for i in range(len(a)):
        r = a.iloc[i]
        ax.plot([r["best_cost"], r["cheap_cost"]], [i, i], color="#C5C0B6", linewidth=3.4)
        if r["saving"] > 0:
            note = f"{r['best_town']}: save {money(r['saving'])} versus {r['cheap_town']}"
        else:
            note = f"{r['best_town']}: cheapest is also best"
        ax.text(max(r["best_cost"], r["cheap_cost"]) + text_pad, i, note, va="center", fontsize=9.3, color=PALETTE["ink"])

    ax.scatter(a["cheap_cost"], y_pos, color=PALETTE["apricot"], edgecolors=PALETTE["apricot_deep"], linewidth=1.3, s=135, label="Cheapest-rent town", zorder=3)
    ax.scatter(a["best_cost"], y_pos, color=PALETTE["sapphire"], edgecolors=PALETTE["sapphire_deep"], linewidth=1.0, s=135, label="Best-value town", zorder=4)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(list(a["workplace"]), fontsize=9.8)
    lo = float(min(a["best_cost"].min(), a["cheap_cost"].min())) - max(80.0, span * 0.14)
    hi = float(max(a["best_cost"].max(), a["cheap_cost"].max())) + max(720.0, span * 1.15)
    ax.set_xlim(lo, hi)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
    ax.xaxis.set_major_formatter(_dollar_formatter())
    ax.tick_params(axis="x", labelsize=9.2)
    ax.set_xlabel("True monthly cost (Singapore dollars)", fontsize=10.0)
    ax.set_title("Best-value versus cheapest-rent town by workplace", loc="left", pad=24, fontsize=11.4)
    ax.legend(fontsize=8.8, loc="lower left", bbox_to_anchor=(-0.01, 1.01), ncol=2, frameon=False, handlelength=1.4, columnspacing=1.4)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig
