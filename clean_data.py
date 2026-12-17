# raw -> clean csvs
import os
import numpy as np
import pandas as pd

RAW = "raw/"
OUT = "data/tables/"
os.makedirs(OUT, exist_ok=True)

MAT_TOWNS = [
    "ANG MO KIO", "BEDOK", "BISHAN", "BUKIT MERAH", "BUKIT TIMAH",
    "CENTRAL", "CLEMENTI", "GEYLANG", "KALLANG/WHAMPOA", "MARINE PARADE",
    "PASIR RIS", "QUEENSTOWN", "SERANGOON", "TAMPINES", "TOA PAYOH",
]

SP_NAMES = {
    "KALLANG/WHAMPOA": "Kallang/Whampoa",
    "CENTRAL": "Central Area",
    "CENTRAL AREA": "Central Area",
}

CODE_TOWN = {
    "AMK": "ANG MO KIO", "BB": "BUKIT BATOK", "BD": "BEDOK", "BH": "BISHAN",
    "BM": "BUKIT MERAH", "BP": "BUKIT PANJANG", "BT": "BUKIT TIMAH",
    "CCK": "CHOA CHU KANG", "CL": "CLEMENTI", "CT": "CENTRAL", "GL": "GEYLANG",
    "HG": "HOUGANG", "JE": "JURONG EAST", "JW": "JURONG WEST",
    "KWN": "KALLANG/WHAMPOA", "MP": "MARINE PARADE", "PG": "PUNGGOL",
    "PRC": "PASIR RIS", "QT": "QUEENSTOWN", "SB": "SEMBAWANG", "SGN": "SERANGOON",
    "SK": "SENGKANG", "TAP": "TAMPINES", "TG": "TENGAH", "TP": "TOA PAYOH",
    "WL": "WOODLANDS", "YS": "YISHUN",
}

AGE_LBLS = {
    "15-19": "15 to 19",
    "20-24": "20 to 24",
    "25-29": "25 to 29",
    "30-34": "30 to 34",
    "35-39": "35 to 39",
    "40-44": "40 to 44",
    "45-49": "45 to 49",
    "50-54": "50 to 54",
    "55-59": "55 to 59",
    "60_and_over": "60 and over",
}


def tidy_text(text):
    # strip sp
    return " ".join(str(text).split())


def nice_name(town):
    t = tidy_text(town)
    if t in SP_NAMES:
        return SP_NAMES[t]
    if t == "" or t == "nan":
        return ""
    words = [w[0].upper() + w[1:].lower() for w in t.split()]
    return " ".join(words)


def get_p25(col):
    return col.describe()["25%"]


def get_p75(col):
    return col.describe()["75%"]


def keep_last(col):
    return col.iloc[-1]


def save_csv(df, filename):
    df.to_csv(OUT + filename, index=False)
    print(f"  saved {OUT + filename} ({len(df)} rows)")


# 1. rent appr
if os.path.exists(RAW + "rent_approvals_2021_2026.csv"):
    rent_all = pd.read_csv(RAW + "rent_approvals_2021_2026.csv")
else:
    rent_all = pd.read_csv(RAW + "rent_approvals_2026.csv")

rent_all["town"] = rent_all["town"].apply(tidy_text)
rent_all["flat_type"] = rent_all["flat_type"].apply(tidy_text)
rent_all["year"] = rent_all["rent_approval_date"].str.slice(0, 4).astype(int)
rent_all["town_nice"] = rent_all["town"].apply(nice_name)

# yrly tx
rent_yr_g = rent_all.groupby(["year", "town_nice", "flat_type"])["monthly_rent"]
appr_yr = rent_yr_g.agg(["median", "count"]).reset_index()
appr_yr.columns = ["year", "town", "flat_type", "median_rent", "approvals"]
appr_yr["median_rent"] = np.round(appr_yr["median_rent"]).astype(int)
print(f"Total rental approvals loaded (2021-2026): {len(rent_all):,}")
save_csv(appr_yr, "rent_approvals_yearly.csv")

# 26 snap
rent_26_raw = rent_all.query('rent_approval_date >= "2026-01" and rent_approval_date <= "2026-11"').copy()
rent_2026 = rent_26_raw.groupby(["town_nice", "flat_type"])["monthly_rent"].agg(
    ["median", get_p25, get_p75, "count"]
).reset_index()
rent_2026.columns = ["town", "flat_type", "median_rent", "p25", "p75", "rentals"]
rent_2026["median_rent"] = np.round(rent_2026["median_rent"]).astype(int)
rent_2026["p25"] = np.round(rent_2026["p25"]).astype(int)
rent_2026["p75"] = np.round(rent_2026["p75"]).astype(int)
print(f"2026 rentals used: {len(rent_26_raw):,} (Jan 2026 to Nov 2026)")
save_csv(rent_2026, "rent_2026.csv")


# 2. qtr rent
quarterly = pd.read_csv(RAW + "median_rent_quarterly.csv")
quarterly["town"] = quarterly["town"].apply(tidy_text)          # fix qtown sp
quarterly["flat_type"] = quarterly["flat_type"].apply(tidy_text)
quarterly["quarter"] = quarterly["quarter"].apply(tidy_text)
quarterly["median_rent"] = quarterly["median_rent"].apply(tidy_text)

# drop na/-
keep_types = ["2-RM", "3-RM", "4-RM", "5-RM", "EXEC"]
quarterly = quarterly.query('median_rent != "na" and median_rent != "-" and flat_type in @keep_types').copy()
quarterly["median_rent"] = quarterly["median_rent"].astype(float)

# keep last dup
quarterly = quarterly.groupby(["quarter", "town", "flat_type"])["median_rent"].agg(keep_last).reset_index()
quarterly["town"] = quarterly["town"].apply(nice_name)
quarterly["year"] = quarterly["quarter"].str.slice(0, 4).astype(int)
quarterly = quarterly.sort_values(["quarter", "town", "flat_type"]).reset_index(drop=True)
save_csv(quarterly, "quarterly_rent.csv")

q_2020 = quarterly.query("year >= 2020 and year <= 2026").copy()
save_csv(q_2020, "quarterly_rent_2020_2026.csv")

# 20-26 yr med
yr_rent = q_2020.groupby(["year", "town", "flat_type"])["median_rent"].agg(["mean", "count"]).reset_index()
yr_rent.columns = ["year", "town", "flat_type", "avg_median_rent", "quarters_reported"]
yr_rent["avg_median_rent"] = np.round(yr_rent["avg_median_rent"]).astype(int)
save_csv(yr_rent, "rent_yearly_2020_2026.csv")


# 3. resale + age
flat_map = {
    "2 ROOM": "2-RM",
    "3 ROOM": "3-RM",
    "4 ROOM": "4-RM",
    "5 ROOM": "5-RM",
    "EXECUTIVE": "EXEC",
}

if os.path.exists(RAW + "resale_2017_2026.csv"):
    resale_all = pd.read_csv(RAW + "resale_2017_2026.csv")
else:
    resale_all = pd.read_csv(RAW + "resale_recent.csv")

resale_all["town"] = resale_all["town"].apply(tidy_text)
resale_all["flat_type"] = resale_all["flat_type"].apply(tidy_text).map(flat_map)
resale_all = resale_all[resale_all["flat_type"].notnull()].copy()
resale_all["year"] = resale_all["month"].str.slice(0, 4).astype(int)
resale_all["month_num"] = resale_all["month"].str.slice(5, 7).astype(int)
resale_all["quarter"] = (
    resale_all["year"].astype(str) + "-Q" + (((resale_all["month_num"] - 1) // 3) + 1).astype(str)
)
resale_all["town_nice"] = resale_all["town"].apply(nice_name)

# qtr rsl 17-26
rq_g = resale_all.groupby(["quarter", "town_nice", "flat_type"])["resale_price"]
rs_q = rq_g.agg(["median", "count"]).reset_index()
rs_q.columns = ["quarter", "town", "flat_type", "median_price", "sales"]
rs_q["median_price"] = np.round(rs_q["median_price"]).astype(float)
rs_q["year"] = rs_q["quarter"].str.slice(0, 4).astype(int)
# >=3 tx
rs_q = rs_q[rs_q["sales"] >= 3].sort_values(["quarter", "town", "flat_type"]).reset_index(drop=True)
save_csv(rs_q, "resale_quarterly.csv")

rs_q20 = rs_q.query("year >= 2020 and year <= 2026").copy()
save_csv(rs_q20, "resale_quarterly_2020_2026.csv")

resale_2020 = resale_all.query("year >= 2020 and year <= 2026").copy()
r_yr_g = resale_2020.groupby(["year", "town_nice", "flat_type"])
rs_yr = pd.DataFrame({
    "median_price": np.round(r_yr_g["resale_price"].agg("median")).astype(int),
    "median_sqm": np.round(r_yr_g["floor_area_sqm"].agg("median"), 1),
    "median_lease": np.round(r_yr_g["lease_commence_date"].agg("median")).astype(int),
    "sales": r_yr_g["resale_price"].agg("count"),
}).reset_index()
rs_yr.columns = ["year", "town", "flat_type", "median_price", "median_sqm", "median_lease", "sales"]
rs_yr["flat_age"] = rs_yr["year"] - rs_yr["median_lease"]
print(f"Resale transactions (2020-2026): {len(resale_2020):,}")
save_csv(rs_yr, "resale_2020_2026.csv")

# 26 age snap
resale_rec = resale_all.query('month >= "2025-10"').copy()
rg = resale_rec.groupby(["town_nice", "flat_type"])
resale_age = pd.DataFrame({
    "median_price": np.round(rg["resale_price"].agg("median")).astype(int),
    "flat_age": np.round(2026 - rg["lease_commence_date"].agg("median"), 1),
    "median_sqm": np.round(rg["floor_area_sqm"].agg("median"), 1),
    "sales": rg["resale_price"].agg("count"),
}).reset_index()
resale_age.columns = ["town", "flat_type", "median_price", "flat_age", "median_sqm", "sales"]
save_csv(resale_age, "resale_age.csv")


# 4. wp + cmt
hubs = pd.read_csv(RAW + "onemap_hubs.csv")
workplaces = pd.DataFrame({
    "workplace": hubs["hub"],
    "label": hubs["label"],
    "park_per_day": hubs["park_per_day"],
    "lat": hubs["lat"],
    "lon": hubs["lon"],
})
save_csv(workplaces, "workplaces.csv")

pt = pd.read_csv(RAW + "onemap_routes_pt.csv")
pt["town"] = pt["town"].apply(tidy_text)
pt_g = pt.groupby(["town", "hub"])
pt_town = pd.DataFrame({
    "median_min": np.round(pt_g["min"].agg("median"), 1),
    "fastest_min": np.round(pt_g["min"].agg("min"), 1),
    "slowest_min": np.round(pt_g["min"].agg("max"), 1),
    "fare": np.round(pt_g["fare"].agg("median"), 2),
    "transfers": pt_g["transfers"].agg("median"),
    "walk_min": np.round(pt_g["walk_min"].agg("median"), 1),
}).reset_index()
pt_town.columns = ["town", "workplace", "median_min", "fastest_min", "slowest_min", "fare", "transfers", "walk_min"]
pt_town["town"] = pt_town["town"].apply(nice_name)
save_csv(pt_town, "commute_pt.csv")

car = pd.read_csv(RAW + "onemap_routes_drive.csv")
car["town"] = car["town"].apply(tidy_text)
car_g = car.groupby(["town", "hub"])
car_town = pd.DataFrame({
    "drive_min": np.round(car_g["drive_min"].agg("median"), 1),
    "drive_km": np.round(car_g["drive_km"].agg("median"), 2),
}).reset_index()
car_town.columns = ["town", "workplace", "drive_min", "drive_km"]
car_town["town"] = car_town["town"].apply(nice_name)
save_csv(car_town, "commute_car.csv")


# 5. town + poly
towns = pd.read_csv(RAW + "town_facts.csv")
towns["town"] = towns["town"].apply(tidy_text)
towns["mature"] = towns["town"].apply(lambda t: 1 if t in MAT_TOWNS else 0)
towns["bus_stops_per_km2"] = np.round(towns["bus_stops"] / towns["area_km2"], 1)

blocks = pd.read_csv(RAW + "onemap_blocks.csv")
blocks["town"] = blocks["town"].apply(tidy_text)
avg_lat = blocks.groupby("town")["lat"].agg("mean")
avg_lon = blocks.groupby("town")["lon"].agg("mean")
towns["lat"] = towns["town"].map(avg_lat)
towns["lon"] = towns["town"].map(avg_lon)

# tengah ctr
towns.loc[towns["town"] == "TENGAH", "lat"] = 1.36384
towns.loc[towns["town"] == "TENGAH", "lon"] = 103.72871

cbd = workplaces.query('workplace == "Raffles Place"').iloc[0]
dx = (towns["lon"] - cbd["lon"]) * 111.3
dy = (towns["lat"] - cbd["lat"]) * 110.6
towns["km_to_cbd"] = np.round(np.sqrt(dx ** 2 + dy ** 2), 1)

# hdb stock
if os.path.exists(RAW + "hdb_property_info.csv"):
    prop = pd.read_csv(RAW + "hdb_property_info.csv")
    prop["town_code"] = prop["bldg_contract_town"].apply(tidy_text)
    prop["town_full"] = prop["town_code"].map(CODE_TOWN)
    prop = prop[prop["town_full"].notnull()].copy()
    prop_res = prop[prop["residential"] == "Y"].copy()
    units_sum = prop_res.groupby("town_full")["total_dwelling_units"].agg("sum")
    comm_sum = prop.groupby("town_full")["commercial"].agg(lambda s: int((s == "Y").sum()))
    hawker_sum = prop.groupby("town_full")["market_hawker"].agg(lambda s: int((s == "Y").sum()))
    towns["total_dwelling_units"] = towns["town"].map(units_sum).fillna(0).astype(int)
    towns["commercial_blocks"] = towns["town"].map(comm_sum).fillna(0).astype(int)
    towns["hawker_blocks"] = towns["town"].map(hawker_sum).fillna(0).astype(int)
    print(f"Property info blocks mapped: {len(prop):,} total ({len(prop_res):,} residential)")
else:
    towns["total_dwelling_units"] = 0
    towns["commercial_blocks"] = 0
    towns["hawker_blocks"] = 0

towns["town"] = towns["town"].apply(nice_name)
towns = towns[[
    "town", "mature", "lat", "lon", "km_to_cbd",
    "mrt_lrt_stations", "bus_stops_per_km2",
    "total_dwelling_units", "commercial_blocks", "hawker_blocks",
]]
save_csv(towns, "towns.csv")

outline = pd.read_csv(RAW + "sg_outline.csv")
outline["town"] = outline["town"].apply(nice_name)
save_csv(outline, "sg_outline.csv")


# 6. mom inc
income = pd.read_csv(RAW + "income_by_age.csv")
income["year"] = income["year"].astype(int)
inc_20_25 = income.query("year >= 2020 and year <= 2026").copy()

inc_rows = []
for (yr, age_grp), part in inc_20_25.groupby(["year", "age"]):
    m_rows = part.query('sex == "male"')
    f_rows = part.query('sex == "female"')
    if len(m_rows) > 0 and len(f_rows) > 0:
        m_val = int(m_rows.iloc[0]["median_income_excl_emp_cpf"])
        f_val = int(f_rows.iloc[0]["median_income_excl_emp_cpf"])
        avg_val = int(np.floor((m_val + f_val) / 2 / 10 + 0.5) * 10)
        clean_age = AGE_LBLS[age_grp] if age_grp in AGE_LBLS else str(age_grp)
        inc_rows.append({"year": yr, "age_group": clean_age, "male": m_val, "female": f_val, "average": avg_val})

income_all = pd.DataFrame(inc_rows).sort_values(["year", "age_group"]).reset_index(drop=True)
save_csv(income_all, "income_2020_2025.csv")

latest_year = int(income_all["year"].max())
inc_last = income_all[income_all["year"] == latest_year][["age_group", "male", "female", "average"]].copy()
save_csv(inc_last, "income_2025.csv")
print("MOM income years:", int(income_all["year"].min()), "to", latest_year)
print("Done.")
