# Supply Chain Risk Radar 📦

A lightweight Python toolkit that pulls public supply chain data, runs a few predictive models on it, and spits out a dashboard you can actually use. Built this because I got tired of waiting three weeks for a report that should take an afternoon.

---

## What it does

- Ingests CSV/Excel supply chain data (inventory, lead times, SKUs, demand history)
- Flags SKUs at risk of stockout using a simple threshold model + a trained classifier
- Outputs an interactive HTML dashboard (no Tableau license needed)
- Sends a daily digest email with the top 10 at-risk items

The classifier isn't magic — it's a Random Forest trained on lag features and rolling averages. But it catches about 78% of real disruptions in the test set, which is good enough to be useful.

---

## Why I built this

During my internship at Viatris, I spent a lot of time manually pulling reports and reformatting them before anyone could read them. Most of the underlying logic was straightforward — if safety stock drops below reorder point AND lead time is trending up, something's probably about to go wrong. I wanted to see how far a clean Python script could take that idea without needing an enterprise system.

Turns out, pretty far.

---

## Tech stack

| Layer | Tools |
|---|---|
| Data wrangling | Python, Pandas, NumPy |
| Modeling | scikit-learn (Random Forest, Logistic Regression) |
| Visualization | Plotly, Chart.js |
| Dashboard | Jinja2 HTML template |
| Alerts | smtplib + schedule |
| Data source | CSV / Excel (swap in any ERP export) |

---

## Project structure

```
supply-chain-risk-radar/
│
├── data/
│   └── sample_inventory.csv       # sample data to get started
│
├── src/
│   ├── ingest.py                  # load and validate input data
│   ├── features.py                # engineer lag/rolling features
│   ├── model.py                   # train + evaluate classifier
│   ├── dashboard.py               # generate HTML report
│   └── alerts.py                  # email digest (optional)
│
├── templates/
│   └── dashboard.html             # Jinja2 template
│
├── notebooks/
│   └── exploration.ipynb          # EDA and model selection notes
│
├── requirements.txt
└── README.md
```

---

## Getting started

```bash
git clone https://github.com/dakshitap/supply-chain-risk-radar
cd supply-chain-risk-radar
pip install -r requirements.txt
```

Drop your inventory CSV into `/data/` — it needs at minimum:
- `sku_id`
- `on_hand_qty`
- `safety_stock_qty`
- `avg_lead_time_days`
- `demand_last_30d`

Then run:

```bash
python src/model.py --data data/your_file.csv
python src/dashboard.py
```

Open `output/dashboard.html` in any browser.

---

## Sample output

The dashboard shows:

- **Risk heatmap** — SKUs ranked by combined stockout probability + lead time volatility
- **Trend lines** — 90-day demand vs. inventory for top-risk items
- **Model confidence** — probability scores so you can calibrate your own threshold
- **Summary table** — sortable by risk score, category, or region

---

## Model notes

I tried a few approaches before landing on Random Forest:

- Logistic Regression was fast but missed nonlinear patterns in lead time spikes
- Decision Tree overfit badly on small SKU sets
- Random Forest with `n_estimators=200`, `max_depth=8` hit the sweet spot

Feature importance showed that `rolling_demand_cv` (coefficient of variation over 30 days) and `lead_time_delta` were the two strongest predictors — which makes intuitive sense.

---

## Limitations (being honest)

- Trained on pharmaceutical supply chain data patterns — may need retuning for other industries
- No real-time API connections yet (planned)
- Email alerts require SMTP setup — see `alerts.py` comments
- Dashboard is static HTML, not a live app

---

## Roadmap

- [ ] REST API wrapper (FastAPI) so it can plug into existing systems
- [ ] Snowflake / BigQuery connector for direct DB ingestion
- [ ] Slack alert integration
- [ ] Retrain loop when new data arrives

---

## About

Built by Dakshita Prabhandhakavi as part of ongoing work in supply chain analytics and ML applications. MS in AI & Business Analytics, University of South Florida (May 2026).

Feel free to open an issue or fork it — this is a working project, not a showcase piece, so rough edges are expected.
