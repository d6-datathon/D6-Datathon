# Rent Compass Singapore (Team Parallax)

Our **BuildingBloCS Dec 2026 Datathon** project exploring Singapore HDB rental and resale trends from **2020 to 2026**—which towns rose fastest, what drives rents, and where renters get the lowest true monthly cost once fares and commute time are included.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py` — Streamlit web app (3 tabs: Best Value & Map, Rental & Resale Growth, Data & Method)
- `helpers.py` — Data loading, cost/growth calculations, charts, and interactive PyDeck map
- `clean_data.py` — Script that cleans raw datasets into `data/tables/`
- `data/tables/` — Cleaned CSV tables used by the app
- `raw/` — Official raw datasets from `data.gov.sg` and OneMap
- `charts/` — Saved PNG charts
- `assets/` — Team Parallax logo files

## Data sources

All data comes from official Singapore government datasets (`data.gov.sg` and OneMap, Singapore Open Data Licence v1.0):
HDB median rents, rental approvals (218,650), resale transactions (182,624 in 2020–2026), HDB property info (1,179,156 residential units), MOM 2020–2025 median income by age, URA Master Plan 2019 planning areas, LTA MRT/LRT exits and bus stops, and OneMap commute routes.
