# Supply Chain Risk Radar 📦

A machine learning-powered supply chain analytics toolkit designed to identify inventory stockout risks and surface operational insights through an interactive dashboard.

Built to streamline repetitive reporting workflows and provide faster visibility into supply chain disruptions using Python and predictive analytics.

---

## Overview

This project ingests supply chain inventory data, engineers predictive features, trains classification models, and generates a lightweight dashboard for operational monitoring.

### Core capabilities
- Inventory risk prediction
- Stockout risk scoring
- Lead-time trend analysis
- Interactive dashboard generation
- Automated reporting workflows

The prediction pipeline uses a Random Forest classifier trained on lag-based and rolling statistical features derived from inventory and demand history.

---

## Why I Built This

During my analytics experience working with operational reporting workflows, I noticed that many supply chain decisions still relied heavily on manual Excel reporting and delayed visibility into inventory risks.

This project was built to explore how machine learning and automation could simplify those workflows by:
- identifying at-risk inventory earlier,
- reducing repetitive reporting effort,
- and presenting operational insights in a more accessible format.

The goal was not to replace enterprise systems, but to prototype a lightweight and practical analytics solution using Python and ML.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | scikit-learn |
| Visualization | Plotly, Chart.js |
| Dashboard | Jinja2 |
| Automation | smtplib, schedule |
| Data Source | CSV / Excel |

---

## Project Structure

```text
supply-chain-risk-radar/
│
├── data/
│   └── sample_inventory.csv
│
├── src/
│   ├── ingest.py
│   ├── features.py
│   ├── model.py
│   ├── dashboard.py
│   └── alerts.py
│
├── templates/
│   └── dashboard.html
│
├── notebooks/
│   └── exploration.ipynb
│
├── requirements.txt
└── README.md
