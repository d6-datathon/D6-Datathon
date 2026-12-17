# rent compass app
import base64
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import helpers
from helpers import (
    CLEAN_TABLE_NAMES, DRV_LBLS, FLAT_NAMES, HOME_NAMES, TABLES,
    build_interactive_map, build_locked_table_html, colorbar_html,
    load_tables, make_breakdown_chart, make_driver_corr_chart,
    make_driver_scatter, make_fastest_bar_chart, make_town_compare_chart,
    make_trend_chart, make_workplace_chart, money, set_chart_style,
)

# pg cfg
st.set_page_config(
    page_title="D6-Datathon",
    page_icon="assets/parallax_favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)
set_chart_style()

# css
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600;6..72,700&display=swap');

/* Base layout & hide sidebar */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #202020 !important; background: #F2F0EF !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stMainBlockContainer"] { max-width: 1260px !important; padding: 1.5rem 1rem 3rem !important; }
[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"] { display: none !important; }

/* Fonts: Newsreader for headings/big numbers, IBM Plex Sans for everything else */
h1, h2, h3, [data-testid="stMetricValue"] {
    font-family: 'Newsreader', Georgia, serif !important;
    color: #202020 !important; letter-spacing: -0.015em !important;
}
h1 { font-size: 2.3rem !important; font-weight: 600 !important; }
h2 { font-size: 1.65rem !important; font-weight: 600 !important; }
h3 { font-size: 1.32rem !important; font-weight: 600 !important; }
h4, h5, h6 { font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 600 !important; }
[data-testid="stMetricValue"] { font-size: 1.55rem !important; font-weight: 600 !important; line-height: 1.15 !important; }
[data-testid="stMetricDelta"] svg { display: none !important; }
body, p, li, label, button, td, th { font-variant-numeric: tabular-nums; }

/* Hero section */
.hero-logo { display: block; width: 230px; margin: 0 auto 14px; user-select: none; }
.hero {
    display: flex; flex-direction: column; align-items: center; text-align: center;
    max-width: 860px; margin: 10px auto 24px; padding: 0 12px;
}
.hero-tag {
    color: #245D99; font-weight: 600; font-size: 0.74rem;
    text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 10px;
}
.hero-title {
    font-family: 'Newsreader', Georgia, serif !important; font-size: clamp(2.15rem, 3.8vw, 3.05rem) !important;
    font-weight: 600 !important; line-height: 1.12 !important; color: #202020 !important;
    margin: 0 auto 12px !important; max-width: 780px; text-align: center;
}
.hero-sub {
    color: #575553; font-size: 0.96rem; line-height: 1.6;
    margin: 0 auto 20px; max-width: 660px; text-align: center;
}
.stat-strip {
    display: inline-flex; flex-wrap: wrap; justify-content: center;
    background: #FAF9F8; border: 1px solid #DCD8D4; border-top: 2px solid #E5A071;
    border-radius: 14px; corner-shape: squircle; overflow: hidden;
}
.stat-item {
    padding: 10px 20px; border-right: 1px solid #E6E2DE;
    display: flex; flex-direction: column; align-items: center; gap: 1px;
}
.stat-item:last-child { border-right: none; }
.stat-item b { font-family: 'Newsreader', Georgia, serif; font-size: 1.28rem; font-weight: 600; color: #202020; }
.stat-item.olive b { color: #245D99; }
.stat-item span { color: #575553; font-size: 0.74rem; font-weight: 500; }
@media (max-width: 720px) {
    .stat-strip { display: grid; grid-template-columns: repeat(2, 1fr); width: 100%; }
    .stat-item { border-right: none; border-bottom: 1px solid #E6E2DE; }
    .stat-item:nth-child(odd) { border-right: 1px solid #E6E2DE; }
    .stat-item:nth-last-child(-n+2) { border-bottom: none; }
}

/* Squircle navigation tabs with smooth colour transition */
[data-testid="stTabs"] [role="tablist"] {
    display: grid !important; grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    width: 100% !important; gap: 6px !important; background: #E8E5E2 !important;
    padding: 5px !important; border-radius: 16px !important; corner-shape: squircle !important;
    border: 1px solid #D8D4D0 !important; margin-bottom: 20px !important;
}
[data-testid="stTabs"] button[role="tab"] {
    display: flex !important; align-items: center !important; justify-content: center !important;
    width: 100% !important; border-radius: 12px !important; corner-shape: squircle !important;
    padding: 10px 14px !important; font-weight: 500 !important; font-size: 0.9rem !important;
    color: #4D4B49 !important; background: transparent !important; border: 1px solid transparent !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}
[data-testid="stTabs"] button[role="tab"] p { width: 100% !important; text-align: center !important; margin: 0 auto !important; }
[data-testid="stTabs"] button[role="tab"]:hover { background: #F2F0EF !important; color: #202020 !important; }
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: #202020 !important; color: #F2F0EF !important; font-weight: 600 !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p { color: #F2F0EF !important; }
[data-testid="stTabHighlight"] { display: none !important; }

/* KPI cards & insight banners */
.kpi-grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin: 14px 0 12px; }
.kpi-grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 14px 0 12px; }
@media (max-width: 900px) { .kpi-grid-4, .kpi-grid-3 { grid-template-columns: repeat(2, 1fr); } }
.kpi-card {
    background: #FAF9F8; border: 1px solid #DCD8D4; border-top: 3px solid #202020;
    border-radius: 16px; corner-shape: squircle; padding: 15px 18px;
    display: flex; flex-direction: column; justify-content: space-between; gap: 5px;
    transition: transform 0.15s ease;
}
.kpi-card:hover { transform: translateY(-2px); }
.kpi-card.olive { border-top-color: #367FC9; }
.kpi-card.amber { border-top-color: #E5A071; }
.kpi-card.terra { border-top-color: #C9723B; }
.kpi-top { font-size: 0.72rem; font-weight: 600; color: #575553; text-transform: uppercase; letter-spacing: 0.06em; }
.kpi-val { font-family: 'Newsreader', Georgia, serif; font-size: clamp(1.48rem, 2.15vw, 2.0rem); font-weight: 600; color: #202020; line-height: 1.12; }
.kpi-note { font-size: 0.78rem; color: #575553; line-height: 1.35; }
.kpi-card.olive .kpi-note { color: #245D99; }
.kpi-card.terra .kpi-note, .kpi-card.amber .kpi-note { color: #9B5125; }

.insight-bar {
    background: #EAE7E4; border: 1px solid #DCD8D4; border-left: 3px solid #367FC9;
    border-radius: 12px; corner-shape: squircle; padding: 11px 16px;
    font-size: 0.88rem; line-height: 1.5; color: #202020; margin: 6px 0 18px;
}
.insight-bar.navy { border-left-color: #E5A071; }
.insight-tag {
    color: #245D99; font-size: 0.72rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.08em; margin-right: 10px;
}
.insight-bar.navy .insight-tag { color: #9B5125; }

/* Vertical map colour legend */
.colorbar-card {
    background: #FAF9F8; border: 1px solid #DCD8D4; border-radius: 16px; corner-shape: squircle;
    padding: 16px 10px; display: flex; flex-direction: column; justify-content: space-between; align-items: center;
}
.colorbar-title { font-size: 0.78rem; font-weight: 600; color: #202020; text-align: center; line-height: 1.28; }
.colorbar-body { display: flex; align-items: stretch; gap: 8px; height: 300px; width: 100%; justify-content: center; }
.colorbar-grad { width: 14px; border-radius: 10px; corner-shape: squircle; border: 1px solid #D4D0CB; flex-shrink: 0; }
.colorbar-labels { display: flex; flex-direction: column; justify-content: space-between; font-size: 0.73rem; font-weight: 600; color: #202020; white-space: nowrap; }
.colorbar-labels span small { display: block; font-weight: 400; color: #575553; font-size: 0.68rem; }
.colorbar-foot { font-size: 0.66rem; color: #575553; text-align: center; }

/* Native Streamlit containers, buttons, inputs, map, tables */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FAF9F8 !important; border: 1px solid #DCD8D4 !important;
    border-radius: 16px !important; corner-shape: squircle !important; padding: 16px 20px !important;
}
[data-testid="stButton"] button {
    border-radius: 12px !important; corner-shape: squircle !important; font-weight: 500 !important;
    font-size: 0.84rem !important; border: 1px solid #CFCBC6 !important;
    background: #F2F0EF !important; color: #202020 !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}
[data-testid="stButton"] button:hover { background: #367FC9 !important; color: #FAF9F8 !important; border-color: #367FC9 !important; }
[data-testid="stDeckGlJsonChart"] { border-radius: 16px !important; corner-shape: squircle !important; border: 1px solid #DCD8D4 !important; }
[data-testid="stDataFrame"] { border-radius: 14px !important; corner-shape: squircle !important; border: 1px solid #DCD8D4 !important; }
[data-testid="stMetric"] {
    background: #F2F0EF !important; border: 1px solid #DFDBD7 !important;
    border-radius: 12px !important; corner-shape: squircle !important; padding: 10px 14px !important;
}
.hint { color: #575553; font-size: 0.84rem; margin: -4px 0 10px; line-height: 1.45; }
.footer-box { margin-top: 28px; padding-top: 14px; border-top: 1px solid #D8D4D0; text-align: center; color: #575553; font-size: 0.78rem; }
footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)


# hlprs
def summary_card(label, value, note, tone="navy"):
    return (
        f'<div class="kpi-card {tone}">'
        f'<div class="kpi-top">{label}</div>'
        f'<div class="kpi-val">{value}</div>'
        f'<div class="kpi-note">{note}</div></div>'
    )


def insight_banner(tag, text, tone="olive"):
    st.markdown(
        f'<div class="insight-bar {tone}"><span class="insight-tag">{tag}</span>{text}</div>',
        unsafe_allow_html=True,
    )


def signed_money(val):
    sign = "+" if val >= 0 else "-"
    return f"{sign}S${abs(val):,.0f}"


def show_chart(fig):
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def show_locked_table(df, max_height=440, wrap_text=False, page_size=100, money_cols=None):
    html, height = build_locked_table_html(
        df, max_height=max_height, wrap_text=wrap_text, page_size=page_size, money_cols=money_cols
    )
    if hasattr(st, "iframe"):
        st.iframe(html, width="stretch", height=height)
    else:
        components.html(html, height=height, scrolling=False)


def encode_png(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def hero_logo_html():
    b1 = encode_png("assets/parallax_logo_1x.png")
    b2 = encode_png("assets/parallax_logo_2x.png")
    b3 = encode_png("assets/parallax_logo.png")
    return (
        f'<img class="hero-logo" width="230" alt="Parallax logo" '
        f'src="data:image/png;base64,{b2}" '
        f'srcset="data:image/png;base64,{b1} 1x, data:image/png;base64,{b2} 2x, data:image/png;base64,{b3} 3x" />'
    )


def get_status(row):
    if row["missing"] == "rent":
        return "Too few rentals"
    if row["missing"] == "route":
        return "No route"
    if not row["ok_budget"]:
        return "Over limit by " + money(row["over"])
    if not row["ok_time"]:
        return "Too far"
    return "Fits"


def get_driver_label(col_name, market_code):
    if col_name == "base":
        return "Starting resale price in base year (Singapore dollars)" if market_code == "resale" else "Starting monthly rent in base year (Singapore dollars)"
    return DRV_LBLS[col_name]


# tbl col names
COL_NAMES = {
    "quarter": "Quarter", "year": "Year", "town": "Town", "flat_type": "Flat type",
    "median_rent": "Median monthly rent (Singapore dollars)",
    "avg_median_rent": "Average median monthly rent (Singapore dollars)",
    "quarters_reported": "Quarters reported",
    "p25": "25th percentile rent (Singapore dollars)",
    "p75": "75th percentile rent (Singapore dollars)",
    "rentals": "Number of rentals", "approvals": "Rental approvals",
    "median_price": "Median resale price (Singapore dollars)",
    "median_sqm": "Median floor area (square metres)",
    "median_lease": "Median lease start year", "sales": "Number of resale transactions",
    "flat_age": "Median flat age (years)", "age_group": "Age band (years)",
    "male": "Male median income (Singapore dollars)",
    "female": "Female median income (Singapore dollars)",
    "average": "Average median income (Singapore dollars)",
    "workplace": "Workplace", "label": "Workplace name",
    "park_per_day": "Daily parking estimate (Singapore dollars)",
    "median_min": "Median travel time (minutes)", "fastest_min": "Fastest travel time (minutes)",
    "slowest_min": "Slowest travel time (minutes)", "fare": "Adult card fare (Singapore dollars)",
    "transfers": "Transfers", "walk_min": "Walking time (minutes)",
    "drive_min": "Driving time (minutes)", "drive_km": "Driving distance (kilometres)",
    "mature": "Estate maturity", "lat": "Latitude", "lon": "Longitude",
    "km_to_cbd": "Distance to Central Business District (kilometres)",
    "mrt_lrt_stations": "Mass Rapid Transit and Light Rail Transit stations",
    "bus_stops_per_km2": "Bus stops per square kilometre",
    "total_dwelling_units": "Total residential dwelling units",
    "commercial_blocks": "Commercial blocks", "hawker_blocks": "Market and hawker blocks",
}

FLAT_LABELS = {
    "2-RM": "2-Room", "3-RM": "3-Room", "4-RM": "4-Room", "5-RM": "5-Room", "EXEC": "Executive",
    "1-ROOM": "1-Room", "2-ROOM": "2-Room", "3-ROOM": "3-Room", "4-ROOM": "4-Room",
    "5-ROOM": "5-Room", "EXECUTIVE": "Executive",
}


def format_table_for_display(df):
    out = df.copy()
    if "flat_type" in out.columns:
        out["flat_type"] = out["flat_type"].map(lambda v: FLAT_LABELS.get(str(v), str(v)))
    if "quarter" in out.columns:
        out["quarter"] = out["quarter"].map(lambda v: helpers.format_quarter(str(v)))
    if "mature" in out.columns:
        out["mature"] = out["mature"].map(lambda v: "Mature" if int(v) == 1 else "Non-mature")
    if "label" in out.columns:
        out["label"] = out["label"].str.replace("(CBD)", "(Central Business District)", regex=False)
    return out.rename(columns={c: COL_NAMES.get(c, c.replace("_", " ").capitalize()) for c in out.columns})


# load csvs
tables = load_tables()
wp_df = tables["workplaces"]
towns_df = tables["towns"]
ry_df = tables["rent_yearly"]
rsy_df = tables["resale_2020"]
outline_df = tables["outline"]

hub_labels = wp_df["label"].tolist()
lbl_hub = dict(zip(wp_df["label"], wp_df["workplace"]))
hub_lbls = dict(zip(wp_df["workplace"], wp_df["label"]))

home_labels = list(HOME_NAMES.values())
lbl_home = {v: k for k, v in HOME_NAMES.items()}

ft_labels = ["All flat types"] + list(FLAT_NAMES.values())
label_to_ft = {"All flat types": "ALL", **{v: k for k, v in FLAT_NAMES.items()}}


# ss init + cbs
def sync_income_from_age():
    _, base_pay = helpers.get_income_for_age(tables, st.session_state["user_age"])
    mult = 2 if st.session_state["household_mode"] == "Couple (2 earners)" else 1
    st.session_state["income"] = min(16000, base_pay * mult)


def sync_household_change():
    sync_income_from_age()
    if st.session_state["household_mode"] == "Couple (2 earners)":
        st.session_state["home_label"] = HOME_NAMES["3-ROOM"]
        if st.session_state["hub2_label"] == "None":
            st.session_state["hub2_label"] = (
                hub_lbls["Raffles Place"] if st.session_state["hub_label"] == "Tampines" else "Tampines"
            )
    else:
        st.session_state["home_label"] = HOME_NAMES["ROOM"]
        st.session_state["hub2_label"] = "None"


_, default_pay = helpers.get_income_for_age(tables, 27)
defaults = {
    "user_age": 27, "household_mode": "Solo (1 earner)",
    "hub_label": hub_lbls["Raffles Place"], "hub2_label": "None",
    "income": default_pay, "share": 30, "home_label": HOME_NAMES["ROOM"],
    "mode_label": "Public transport", "days": 5, "time_value": 50, "max_min": 90,
    "car_km": 0.30, "car_fixed": 1500, "room_div": 3.0, "min_n": 20,
}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)


# hero + tabs
tot_appr = int(tables["rent_approvals_yearly"]["approvals"].sum())
tot_resale = int(tables["resale_2020"]["sales"].sum())
total_units = int(towns_df["total_dwelling_units"].sum())

st.markdown(
    f"""
<div class="hero">
    {hero_logo_html()}
    <div class="hero-tag">D6-Datathon &nbsp;&middot;&nbsp; Singapore Housing and Development Board Analysis &nbsp;&middot;&nbsp; 2020 to 2026</div>
    <h1 class="hero-title">Where House Costs Rose the Fastest and Value for Money</h1>
    <p class="hero-sub">Compare real Housing and Development Board rents, resale prices, and OneMap commutes across 27 towns to find the lowest true monthly cost. All amounts are in Singapore dollars.</p>
    <div class="stat-strip">
        <div class="stat-item"><b>2020 to 2026</b><span>Quarterly Medians</span></div>
        <div class="stat-item olive"><b>{tot_appr:,}</b><span>Rental Approvals</span></div>
        <div class="stat-item"><b>{tot_resale:,}</b><span>Resale Transactions</span></div>
        <div class="stat-item olive"><b>{total_units:,}</b><span>Residential Homes</span></div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

tab_value, tab_growth, tab_data = st.tabs(["Best Value and Map", "Rental and Resale Growth", "Data and Method"])


# t1 best val
with tab_value:
    with st.container(border=True):
        a_col, h_col = st.columns([2.2, 1.3])
        a_col.slider("Your age (years) — slides across all official income age bands", 15, 75, step=1, key="user_age", on_change=sync_income_from_age)
        age_band, band_pay = helpers.get_income_for_age(tables, st.session_state["user_age"])
        pay_note = f"{money(band_pay)} per earner ({money(band_pay * 2)} combined for 2 earners)" if st.session_state["household_mode"] == "Couple (2 earners)" else f"{money(band_pay)} per month"
        a_col.markdown(
            f"<p class='hint' style='margin-top:-8px;'>Ministry of Manpower 2025 median income (age band {age_band}, excluding employer Central Provident Fund): <b>{pay_note}</b>. You can fine-tune your exact income below.</p>",
            unsafe_allow_html=True,
        )
        h_col.radio("Household size", ["Solo (1 earner)", "Couple (2 earners)"], key="household_mode", horizontal=True, on_change=sync_household_change)

        q1, q2, q3, q4 = st.columns([1.35, 1.35, 1.15, 1.05])
        q1.selectbox("Workplace", hub_labels, key="hub_label")
        q2.selectbox("Partner workplace", ["None"] + hub_labels, key="hub2_label")
        q3.selectbox("Home type", home_labels, key="home_label")
        q4.radio("Transport mode", ["Public transport", "Private car"], key="mode_label", horizontal=True)

    # rank 27
    hub = lbl_hub[st.session_state["hub_label"]]
    hub2 = "" if st.session_state["hub2_label"] == "None" else lbl_hub[st.session_state["hub2_label"]]
    home = lbl_home[st.session_state["home_label"]]
    mode = "car" if st.session_state["mode_label"] == "Private car" else "pt"

    result = helpers.rank_towns(
        tables, hub, hub2,
        st.session_state["income"], st.session_state["share"], home, mode,
        st.session_state["days"], st.session_state["time_value"], st.session_state["max_min"],
        st.session_state["car_km"], st.session_state["car_fixed"],
        st.session_state["room_div"], st.session_state["min_n"],
    )
    best, cheap = result["best"], result["cheap"]
    where_text = hub_lbls[hub] if hub2 == "" else f"{hub_lbls[hub]} and {hub_lbls[hub2]}"

    if best is None:
        insight_banner("No match", "Raise your rent budget, lengthen your maximum commute, or pick a smaller home in the editor below.", "navy")
    else:
        cost_parts = "Rent, fuel, parking, time, and car ownership" if mode == "car" else "Rent, fares, and travel time"
        cards_html = "".join([
            summary_card("Best-Value Town", best["town"], f"Rank 1 of {len(result['eligible'])} fitting towns", "olive"),
            summary_card("True Monthly Cost", money(best["total"]), cost_parts, "navy"),
            summary_card("Monthly Rent", money(best["rent"]), f"{best['basis']} (limit {money(result['budget'])})", "amber"),
            summary_card("One-Way Commute", f"{round(best['max_min_trip'])} minutes", f"Time value: {money(best['time'])} per month", "terra" if best["max_min_trip"] > 50 else "olive"),
        ])
        st.markdown(f'<div class="kpi-grid-4">{cards_html}</div>', unsafe_allow_html=True)

        if cheap is not None and cheap["town"] != best["town"]:
            be_txt = f" ({cheap['town']} wins only if you value your time below <b>S${result['break_even']:.2f} per hour</b>)" if result["break_even"] is not None else ""
            insight_banner("Key insight", f"<b>{best['town']}</b> beats the cheapest-rent town <b>{cheap['town']}</b> ({money(cheap['rent'])}) by <b>{money(result['saving'])} per month</b> once fares and commute time are counted{be_txt}.")
        else:
            insight_banner("Key insight", f"For <b>{where_text}</b>, <b>{best['town']}</b> has both the lowest rent and the best overall value.")

        # poly map
        val_dict, tip_dict = {}, {}
        for _, row in result["table"].iterrows():
            tn = row["town"]
            if row["missing"] == "" and row["ok_budget"] and row["ok_time"]:
                val_dict[tn] = float(row["total"])
                fare_lbl = "Fuel and parking" if mode == "car" else "Fares"
                lines = [f"Rank {int(row['rank'])}  |  {money(row['total'])} per month", f"Rent: {money(row['rent'])}  |  {fare_lbl}: {money(row['fare'])}"]
                lines.append(f"Travel time: {money(row['time'])}  |  Car: {money(row['fixed'])}" if mode == "car" else f"Travel time: {money(row['time'])}")
                lines.append(f"Commute: {round(row['max_min_trip'])} minutes one way")
                tip_dict[tn] = "\n".join(lines)
            else:
                tip_dict[tn] = get_status(row)

        hl = {best["town"]: [32, 32, 32, 255]}
        if cheap is not None and cheap["town"] != best["town"]:
            hl[cheap["town"]] = [184, 98, 46, 255]

        hub_row = helpers.get_workplace_row(tables, hub)
        deck, vmin, vmax = build_interactive_map(
            outline_df, towns_df, val_dict, tip_dict, mode="cost",
            highlight_dict=hl, work_point=(hub_row["lon"], hub_row["lat"], hub_row["label"]), height=450,
        )

        st.markdown("### Interactive True-Cost Map by Town")
        st.markdown("<p class='hint'>Hover over any town for exact monthly figures. Zoom or drag freely. Off black outline marks the best-value town.</p>", unsafe_allow_html=True)
        m_col, leg_col = st.columns([5.0, 1.25])
        with m_col:
            st.pydeck_chart(deck, width="stretch")
        with leg_col:
            st.markdown(colorbar_html("True Cost<br/>per Month", vmin, vmax, mode="cost", is_money=True, height=450), unsafe_allow_html=True)

        # brkdn + wp
        st.write("")
        with st.container(border=True):
            show_chart(make_breakdown_chart(result, where_text, width=9.6))

        st.write("")
        with st.container(border=True):
            wp_rows = []
            for _, wr in wp_df.iterrows():
                r_w = helpers.rank_towns(
                    tables, wr["workplace"], "", st.session_state["income"], st.session_state["share"], home, mode,
                    st.session_state["days"], st.session_state["time_value"], st.session_state["max_min"],
                    st.session_state["car_km"], st.session_state["car_fixed"],
                    st.session_state["room_div"], st.session_state["min_n"],
                )
                if r_w["best"] is not None and r_w["cheap"] is not None:
                    wp_rows.append({
                        "workplace": wr["workplace"],
                        "best_town": r_w["best"]["town"], "best_cost": int(np.round(r_w["best"]["total"])),
                        "cheap_town": r_w["cheap"]["town"], "cheap_cost": int(np.round(r_w["cheap"]["total"])),
                        "saving": int(np.round(r_w["saving"])),
                    })
            if wp_rows:
                show_chart(make_workplace_chart(pd.DataFrame(wp_rows), figsize=(10.6, 5.0)))
            else:
                st.write("Adjust your budget to compare all 7 workplaces.")

    # ed + insp
    st.write("")
    edit_col, insp_col = st.columns([1.05, 1.25])
    with edit_col:
        with st.container(border=True):
            st.markdown("### Edit Budget and Commute")
            budget_now = st.session_state["income"] * st.session_state["share"] / 100
            st.markdown(f"<p class='hint'>Rent limit: <b>{money(budget_now)} per month</b>  |  Time value: <b>S${result['hourly_time_val']:.2f} per hour</b></p>", unsafe_allow_html=True)

            e1, e2 = st.columns(2)
            e1.slider("Monthly household income (Singapore dollars)", 1500, 16000, step=10, key="income")
            e2.slider("Maximum rent share of income (%)", 10, 60, key="share")
            e3, e4 = st.columns(2)
            e3.slider("Office days per week", 1, 6, key="days")
            e4.slider("Value of commute time (% of hourly pay)", 0, 100, step=5, key="time_value")
            st.slider("Longest one-way commute (minutes)", 20, 120, step=5, key="max_min")

            if st.checkbox("More assumptions (private car, room split, sample size)"):
                x1, x2 = st.columns(2)
                x1.slider("Driving running cost (Singapore dollars per kilometre)", 0.15, 0.60, step=0.01, key="car_km")
                x2.slider("Monthly car ownership cost (Singapore dollars)", 0, 3000, step=50, key="car_fixed")
                x3, x4 = st.columns(2)
                x3.slider("Single room equals 4-Room rent divided by", 2.0, 4.0, step=0.5, key="room_div")
                x4.slider("Minimum 2026 rental approvals", 5, 100, step=5, key="min_n")

    with insp_col:
        with st.container(border=True):
            st.markdown("### Inspect One Town")
            t_all = result["table"].copy()
            t_all["Status"] = t_all.apply(get_status, axis=1)
            valid_t = t_all[t_all["missing"] == ""].copy()
            if valid_t.empty:
                st.write("No towns have enough rentals for this setting.")
            else:
                valid_names = list(valid_t["town"])
                default_idx = valid_names.index(best["town"]) if (best is not None and best["town"] in valid_names) else 0
                pick = st.selectbox("Select town", valid_names, index=default_idx)
                rp = valid_t[valid_t["town"] == pick].iloc[0]
                tf = towns_df[towns_df["town"] == pick].iloc[0]
                leg0 = result["legs_by_town"][pick][0]

                im1, im2 = st.columns(2)
                im1.metric("Typical Monthly Rent", money(rp["rent"]), f"Middle 50 percent: {money(rp['p25'])} to {money(rp['p75'])}")
                im2.metric("True Monthly Cost", money(rp["total"]), rp["Status"])

                im3, im4 = st.columns(2)
                if mode == "pt":
                    tr_word = "transfer" if float(leg0["transfers"]) == 1 else "transfers"
                    im3.metric("Public Transport Commute", f"{leg0['min']:.0f} minutes", f"{leg0['fastest']:.0f} to {leg0['slowest']:.0f} minutes, {leg0['transfers']:g} {tr_word}")
                    im4.metric("Transit Access", f"{int(tf['mrt_lrt_stations'])} train stations", f"{tf['bus_stops_per_km2']:.1f} bus stops per square kilometre")
                else:
                    im3.metric("Driving Commute", f"{leg0['min']:.0f} minutes", f"{leg0['km']:.1f} kilometres")
                    im4.metric("One-Way Trip Cost", f"S${leg0['cost']:.2f}", f"{tf['km_to_cbd']:.1f} kilometres to centre")

                st.markdown(
                    f"<p class='hint' style='margin-top:8px;'>Housing stock: <b>{int(tf['total_dwelling_units']):,} residential homes</b>  |  "
                    f"<b>{int(tf['commercial_blocks']):,} commercial blocks</b>  |  <b>{int(tf['hawker_blocks']):,} market and hawker blocks</b>  |  "
                    f"<b>{tf['km_to_cbd']:.1f} kilometres</b> from Central Business District</p>",
                    unsafe_allow_html=True,
                )

                if best is not None and pick != best["town"]:
                    diff = float(rp["total"] - best["total"])
                    insight_banner("Comparison", f"<b>{pick}</b> is <b>{money(abs(diff))} per month {'more' if diff >= 0 else 'less'}</b> than <b>{best['town']}</b> in true cost ({int(rp['rentals'])} rentals in 2026).", "navy")
                else:
                    insight_banner("Top pick", f"<b>{pick}</b> is currently rank 1 for your setup ({int(rp['rentals'])} rentals in 2026).", "olive")

    # rank tbl
    st.write("")
    st.markdown("### All Towns Ranked")
    filt = st.radio("Show", ["All towns", "Fits only", "Outside limit or missing"], horizontal=True)
    disp = t_all.copy()
    if filt == "Fits only":
        disp = disp[disp["Status"] == "Fits"]
    elif filt == "Outside limit or missing":
        disp = disp[disp["Status"] != "Fits"]

    disp["Town"] = disp["town"]
    disp["Rank"] = disp["rank"]
    disp["Rent (Singapore dollars)"] = np.round(disp["rent"], 0)
    disp["Fares (Singapore dollars)"] = np.round(disp["fare"], 0)
    disp["Travel time (Singapore dollars)"] = np.round(disp["time"], 0)
    disp["Car ownership (Singapore dollars)"] = np.round(disp["fixed"], 0)
    disp["True monthly cost (Singapore dollars)"] = np.round(disp["total"], 0)
    disp["One-way minutes"] = np.round(disp["max_min_trip"], 0)

    cols = ["Rank", "Town", "Rent (Singapore dollars)", "Fares (Singapore dollars)", "Travel time (Singapore dollars)"]
    if mode == "car":
        cols.append("Car ownership (Singapore dollars)")
    cols += ["True monthly cost (Singapore dollars)", "One-way minutes", "Status"]
    st.markdown("<p class='hint'>Click any column heading to sort ascending or descending. Scroll sideways to view all columns.</p>", unsafe_allow_html=True)
    money_cols = {"Rent (Singapore dollars)", "Fares (Singapore dollars)", "Travel time (Singapore dollars)", "Car ownership (Singapore dollars)", "True monthly cost (Singapore dollars)"}
    show_locked_table(disp[cols], max_height=480, money_cols=money_cols)


# t2 grw
with tab_growth:
    with st.container(border=True):
        gc1, gc2, gc3 = st.columns([1.2, 1.0, 1.45])
        mkt_pick = gc1.radio("Housing market", ["Rental houses", "Resale houses"], index=0, horizontal=True, key="growth_market")
        ft_lbl = gc2.selectbox("Flat type", ft_labels, index=2, key="growth_flat_type")
        map_mode = gc3.radio("Map colour", ["Percentage change (base year to 2026)", "Median value (by year)"], horizontal=True, key="growth_map_mode")

        by_col, sy_col = st.columns([1.6, 1.1])
        base_year = by_col.radio("Base year (2020 to 2026)", [2020, 2021, 2022, 2023, 2024, 2025, 2026], index=0, horizontal=True, key="growth_base_year")
        snap_year = 2026
        if map_mode == "Median value (by year)":
            snap_year = sy_col.slider("Inspect map year", 2020, 2026, 2026, key="growth_snap_year")
        elif base_year == 2026:
            sy_col.markdown("<p class='hint' style='margin-top:26px;'>Base year 2026 compares 2026 Quarter 1 against the latest reported 2026 quarter.</p>", unsafe_allow_html=True)

    market_code = "resale" if mkt_pick == "Resale houses" else "rent"
    mkt_lbl = "Resale" if market_code == "resale" else "Rental"
    unit_suffix = "" if market_code == "resale" else " per month"
    series_df, value_col = helpers.get_market_series(tables, market_code)
    latest_q = helpers.get_latest_quarters(series_df)[-1]
    per_lbl = helpers.get_per_lbl(series_df, base_year)

    ft_code = label_to_ft[ft_lbl]
    if ft_code == "ALL":
        g = helpers.get_all_growth(series_df, base_year, value_col)
        if not g.empty:
            g["label"] = g["town"] + " - " + g["flat_type"].map(FLAT_NAMES)
    else:
        g = helpers.get_growth(series_df, ft_code, base_year, value_col)
        if not g.empty:
            g["label"] = g["town"]

    if g.empty:
        insight_banner("No data", "Not enough reported quarters for this selection. Choose another base year or flat type.", "navy")
    else:
        high_row, low_row = g.iloc[0], g.iloc[-1]
        g_cards = "".join([
            summary_card("Highest Growth", f"{high_row['growth']:+.1f}%", high_row["label"], "terra"),
            summary_card("Lowest Growth", f"{low_row['growth']:+.1f}%", low_row["label"], "navy"),
            summary_card("Pairs Compared", str(len(g)), per_lbl, "olive"),
        ])
        st.markdown(f'<div class="kpi-grid-3">{g_cards}</div>', unsafe_allow_html=True)

        # top drv
        driver_df = helpers.build_driver_table(tables, base_year, market=market_code)
        best_key, best_corr = None, 0.0
        for dk in helpers.DRIVER_KEYS:
            cv = helpers.calc_corr_within(driver_df, dk)
            if cv is not None and abs(cv) > abs(best_corr):
                best_key, best_corr = dk, cv

        drv_text = f" Strongest linked factor: <b>{get_driver_label(best_key, market_code)}</b> (Pearson correlation coefficient = <b>{best_corr:+.2f}</b>)." if best_key else ""
        insight_banner("Key insight", f"Across {len(g)} compared {mkt_pick.lower()} groups ({per_lbl}), changes ranged from <b>{low_row['growth']:+.1f}%</b> ({low_row['label']}) to <b>{high_row['growth']:+.1f}%</b> ({high_row['label']}).{drv_text}", "navy")

        # cmp 1-2
        st.write("")
        with st.container(border=True):
            st.markdown("### Compare Desired Towns")
            st.markdown("<p class='hint'>Choose one town to view its growth alone, or pick a second town to compare side by side.</p>", unsafe_allow_html=True)

            if ft_code == "ALL":
                t_sum = g.groupby("town")[["base", "latest", "growth"]].median().reset_index()
                t_sum["diff"] = t_sum["latest"] - t_sum["base"]
                scope_note = "Median across flat types"
            else:
                t_sum = g[["town", "base", "latest", "diff", "growth"]].copy()
                scope_note = f"{FLAT_NAMES[ft_code]} flats"
            t_sum = t_sum.sort_values("growth", ascending=False, kind="mergesort").reset_index(drop=True)
            t_sum["rank"] = range(1, len(t_sum) + 1)

            av_towns = sorted(t_sum["town"].tolist())
            default_t1 = av_towns.index("Tampines") if "Tampines" in av_towns else 0
            no_second = "None (view one town only)"

            tc_a, tc_b, tc_c = st.columns([1.4, 1.4, 1.0])
            town1 = tc_a.selectbox("First town", av_towns, index=default_t1, key="compare_town_1")
            second_opts = [no_second] + [t for t in av_towns if t != town1]
            if st.session_state.get("compare_town_2") not in second_opts:
                st.session_state["compare_town_2"] = no_second
            town2_pick = tc_b.selectbox("Second town (optional)", second_opts, key="compare_town_2")
            town2 = "" if town2_pick == no_second else town2_pick
            cmp_index = tc_c.checkbox("Index to base year = 100", key="compare_index")

            r1 = t_sum[t_sum["town"] == town1].iloc[0]
            base_cap = "2026 Quarter 1" if base_year == 2026 else f"{base_year} average"
            late_cap = helpers.format_quarter(latest_q) if base_year == 2026 else f"Latest 4 quarters to {helpers.format_quarter(latest_q)}"

            if town2 == "":
                cmp_cards = "".join([
                    summary_card(f"{town1} Change", f"{r1['growth']:+.1f}%", f"Rank {int(r1['rank'])} of {len(t_sum)} towns ({scope_note})", "olive"),
                    summary_card(f"{town1} Base Value", money(r1["base"]), base_cap, "navy"),
                    summary_card(f"{town1} Latest Value", money(r1["latest"]), late_cap, "amber"),
                    summary_card("Dollar Change", signed_money(r1["diff"]), f"{mkt_lbl} change{unit_suffix}", "terra" if r1["diff"] >= 0 else "olive"),
                ])
                st.markdown(f'<div class="kpi-grid-4">{cmp_cards}</div>', unsafe_allow_html=True)
            else:
                r2 = t_sum[t_sum["town"] == town2].iloc[0]
                gap_pct, gap_dlr = float(r1["growth"] - r2["growth"]), float(r1["diff"] - r2["diff"])
                if abs(gap_pct) < 0.05:
                    l_title, l_note = "Same growth rate", f"Dollar change gap: {signed_money(gap_dlr)}"
                elif gap_pct > 0:
                    l_title, l_note = f"{town1} faster", f"By {abs(gap_pct):.1f} percentage points ({signed_money(gap_dlr)} difference)"
                else:
                    l_title, l_note = f"{town2} faster", f"By {abs(gap_pct):.1f} percentage points ({signed_money(-gap_dlr)} difference)"
                cmp_cards = "".join([
                    summary_card(town1, f"{r1['growth']:+.1f}%", f"Rank {int(r1['rank'])} | {money(r1['base'])} to {money(r1['latest'])} ({signed_money(r1['diff'])})", "olive"),
                    summary_card(town2, f"{r2['growth']:+.1f}%", f"Rank {int(r2['rank'])} | {money(r2['base'])} to {money(r2['latest'])} ({signed_money(r2['diff'])})", "navy"),
                    summary_card("Comparison", l_title, l_note, "amber"),
                ])
                st.markdown(f'<div class="kpi-grid-3">{cmp_cards}</div>', unsafe_allow_html=True)

            chart_ft = "4-RM" if ft_code == "ALL" else ft_code
            if ft_code == "ALL":
                st.markdown("<p class='hint'>Line chart shows 4-Room quarterly medians. Select a specific flat type above to plot another flat size.</p>", unsafe_allow_html=True)
            show_chart(make_town_compare_chart(series_df, value_col, chart_ft, town1, town2, base_year=base_year, start_year=2020, mkt_lbl=mkt_lbl, use_index=cmp_index))

        # grw/yr map
        st.write("")
        g_vals, g_tips = {}, {}
        if map_mode == "Percentage change (base year to 2026)":
            for tn, val in g.groupby("town")["growth"].median().items():
                g_vals[tn] = float(val)
                g_tips[tn] = f"{mkt_lbl} change: {float(val):+.1f}%\n{per_lbl}"
            hl_g = {high_row["town"]: [184, 98, 46, 255], town1: [54, 127, 201, 255]}
            if town2:
                hl_g[town2] = [32, 32, 32, 255]
            g_deck, g_min, g_max = build_interactive_map(outline_df, towns_df, g_vals, g_tips, mode="growth", highlight_dict=hl_g, height=440)
            cb_html = colorbar_html(f"{mkt_lbl} Change<br/>{base_year} to 2026", g_min, g_max, mode="growth", is_money=False, height=440)
            map_heading = f"Interactive {mkt_lbl} Change Map ({per_lbl})"
        else:
            yr_sub = rsy_df[rsy_df["year"] == snap_year] if market_code == "resale" else ry_df[ry_df["year"] == snap_year]
            yr_col = "median_price" if market_code == "resale" else "avg_median_rent"
            yr_label = "median resale price" if market_code == "resale" else "average median rent"
            if ft_code != "ALL":
                yr_sub = yr_sub[yr_sub["flat_type"] == ft_code]
            for tn, val in yr_sub.groupby("town")[yr_col].median().items():
                g_vals[tn] = float(val)
                g_tips[tn] = f"{money(float(val))}{unit_suffix}\n{snap_year} {yr_label}"
            hl_g = {town1: [54, 127, 201, 255]}
            if town2:
                hl_g[town2] = [32, 32, 32, 255]
            g_deck, g_min, g_max = build_interactive_map(outline_df, towns_df, g_vals, g_tips, mode="cost", highlight_dict=hl_g, height=440)
            cb_html = colorbar_html(f"Median {mkt_lbl}<br/>{snap_year}", g_min, g_max, mode="cost", is_money=True, height=440)
            map_heading = f"Interactive Median {mkt_lbl} Map ({snap_year})"

        st.markdown(f"### {map_heading}")
        st.markdown("<p class='hint'>Hover over any town for exact values. Blue outline marks your first selected town; off black outline marks your second town (when selected).</p>", unsafe_allow_html=True)
        gm_col, gl_col = st.columns([5.0, 1.25])
        with gm_col:
            st.pydeck_chart(g_deck, width="stretch")
        with gl_col:
            st.markdown(cb_html, unsafe_allow_html=True)

        # bar + sg
        st.write("")
        b_col, tr_col = st.columns([1.0, 1.25])
        with b_col:
            with st.container(border=True):
                show_chart(make_fastest_bar_chart(g, base_year, latest_q, 12, mkt_lbl))
        with tr_col:
            with st.container(border=True):
                avail_towns = sorted(series_df["town"].unique().tolist())
                tc1, tc2, tc3 = st.columns([2.1, 1.1, 1.0])
                pk_towns = tc1.multiselect("Overlay towns (up to 4)", avail_towns, key="trend_overlay_towns")[:4]
                use_index = tc2.checkbox("Index to base year = 100", key="trend_index")
                min_yr = 2017 if market_code == "resale" else 2015
                show_hist = tc3.checkbox(f"Show from {min_yr}", key="trend_hist")
                start_yr = min_yr if show_hist else 2020
                show_fts = helpers.GRW_TYPES if ft_code == "ALL" else [ft_code]
                show_chart(make_trend_chart(series_df, show_fts, base_year, start_yr, pk_towns, use_index=use_index, value_col=value_col, mkt_lbl=mkt_lbl))

        # scat + corr
        st.write("")
        st.markdown(f"### What Goes With Faster {mkt_lbl} Growth?")
        st.markdown("<p class='hint'>The <b>Pearson correlation coefficient</b> measures how closely two numbers move together, from <b>-1.00</b> (strong opposite relationship) to <b>0.00</b> (no relationship) to <b>+1.00</b> (strong same-direction relationship). Correlation does not prove cause.</p>", unsafe_allow_html=True)
        d1, d2 = st.columns(2)
        drv_labels = [get_driver_label(k, market_code) for k in helpers.DRIVER_KEYS]
        lbl_drv = {get_driver_label(k, market_code): k for k in helpers.DRIVER_KEYS}
        with d1:
            with st.container(border=True):
                drv_label = st.selectbox("Compare growth with", drv_labels, key="driver_select")
                show_chart(make_driver_scatter(driver_df, lbl_drv[drv_label], base_year, ft_code, mkt_lbl))
        with d2:
            with st.container(border=True):
                show_chart(make_driver_corr_chart(driver_df, mkt_lbl))
                st.markdown("<p class='hint' style='margin-top:4px;'>Calculated within each flat type so flat-size differences do not distort the relationship.</p>", unsafe_allow_html=True)


# t3 data
with tab_data:
    st.markdown("### Official Data Sources (2020 to 2026)")
    src_df = pd.DataFrame([
        ["Median Rent by Town and Flat Type", "Housing and Development Board", "2005 Quarter 2 to 2026 Quarter 3 (2020 to 2026 focus)", "Rental growth rankings, yearly map, and trend charts"],
        ["Renting Out of Flats (from January 2021)", "Housing and Development Board", f"January 2021 to November 2026 ({tot_appr:,} approvals)", "Current 2026 town medians, spread, and counts"],
        ["Resale Flat Prices (from January 2017)", "Housing and Development Board", f"2020 to 2026 ({tot_resale:,} transactions; quarterly to 2026 Quarter 4)", "Resale growth comparison, yearly map, and median flat age"],
        ["Housing and Development Board Property Information", "Housing and Development Board", f"13,392 blocks (10,817 residential; {total_units:,} dwelling units)", "Town housing stock, commercial blocks, and market or hawker blocks"],
        ["Median Gross Monthly Income by Age and Sex", "Ministry of Manpower", "2020 to 2025 (all 10 age bands, 15 to 19 through 60 and over)", "All-ages income slider defaults (excluding employer Central Provident Fund)"],
        ["OneMap Routing (Public Transport and Driving)", "Singapore Land Authority", f"{len(tables['commute_pt'])} public transport and {len(tables['commute_car'])} driving routes (08:00 weekday)", "Door-to-workplace travel times, transfers, walking minutes, and adult card fares"],
        ["Master Plan 2019 Planning Areas, Train Exits, and Bus Stops", "Urban Redevelopment Authority and Land Transport Authority", "55 planning areas, train station exits, and bus stops", "Interactive map boundaries and transit access counts"],
    ], columns=["Dataset", "Agency", "Coverage", "Used For"])
    st.markdown("<p class='hint'>Click any column heading to sort ascending or descending.</p>", unsafe_allow_html=True)
    show_locked_table(src_df, max_height=460, wrap_text=True)

    st.write("")
    mc1, mc2 = st.columns(2)
    with mc1:
        with st.container(border=True):
            st.markdown("### Method")
            st.markdown(
                "- **True monthly cost:** rent plus fares plus travel time (plus car ownership when driving).\n"
                "- **Travel time cost:** `minutes / 60 × monthly trips × hourly wage × chosen percentage` (173 working hours/month).\n"
                "- **Single room rent:** `4-Room median rent / 3` (adjustable).\n"
                "- **Growth (2020 to 2025):** latest 4-quarter average vs base-year average (min 3 quarters each).\n"
                "- **Growth (2026):** latest 2026 quarter vs 2026 Quarter 1.\n"
                "- **Drivers:** within-flat-type Pearson correlation coefficient (-1.00 to +1.00)."
            )
    with mc2:
        with st.container(border=True):
            st.markdown("### Cleaning and Limits")
            st.markdown(
                "- Trimmed trailing spaces on text columns (fixes extra space in Queenstown from 2016 Quarter 4).\n"
                "- Dropped suppressed cells with fewer than 20 rental approvals and kept the latest copy of 4 duplicated quarters.\n"
                "- Standardised Central and Central Area names and mapped all 27 contract town codes.\n"
                "- Transaction-level rentals start in January 2021; 2020 rents come from quarterly medians.\n"
                "- Resale quarterly medians require at least 3 transactions per quarter for stability.\n"
                "- Tengah is excluded from best-value rankings due to too few 2026 rentals."
            )

    st.write("")
    st.markdown("### Browse Cleaned Data Tables")
    cl_lbls = [pair[0] for pair in CLEAN_TABLE_NAMES]
    lbl_file = {pair[0]: pair[1] for pair in CLEAN_TABLE_NAMES}
    ch_lbl = st.selectbox("Choose a table", cl_lbls)
    chosen_path = os.path.join(TABLES, lbl_file[ch_lbl])
    if os.path.exists(chosen_path):
        tbl_df = pd.read_csv(chosen_path)
        st.markdown(f"<p class='hint'>{ch_lbl} — {len(tbl_df):,} rows. Click any column heading to sort; scroll sideways to view all columns.</p>", unsafe_allow_html=True)
        disp_tbl = format_table_for_display(tbl_df)
        dollar_cols = [c for c in disp_tbl.columns if "(Singapore dollars)" in c]
        show_locked_table(disp_tbl, max_height=460, page_size=100, money_cols=dollar_cols)


# ftr
st.markdown(
    "<div class='footer-box'>Team Parallax  |  D6-Datathon  |  BuildingBloCS December Conference 2026  |  "
    "Public data from data.gov.sg and OneMap (Singapore Open Data Licence)  |  All amounts in Singapore dollars</div>",
    unsafe_allow_html=True,
)
