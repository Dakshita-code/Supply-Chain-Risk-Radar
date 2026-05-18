"""
dashboard.py
------------
Generate a static HTML dashboard from risk predictions.

Usage:
    python src/dashboard.py --data data/sample_inventory.csv
"""

import argparse
import json
import pandas as pd
from pathlib import Path
from datetime import datetime

from ingest import load
from model import predict


OUTPUT_DIR = Path("output")


def build_dashboard(df: pd.DataFrame, output_path: Path = None) -> Path:
    """
    Build a self-contained HTML dashboard from risk-scored data.
    No external dependencies needed at render time — everything is inline.
    """
    OUTPUT_DIR.mkdir(exist_ok=True)
    output_path = output_path or OUTPUT_DIR / "dashboard.html"

    top_risk = df.head(20).copy()
    at_risk_count = int(df["risk_label"].sum())
    total = len(df)

    # Prep chart data
    labels = top_risk["sku_id"].astype(str).tolist()
    scores = top_risk["risk_score"].round(3).tolist()
    colours = [
        "#e74c3c" if s >= 0.7 else "#e67e22" if s >= 0.4 else "#f1c40f"
        for s in scores
    ]

    # Build table rows
    table_rows = ""
    for _, row in top_risk.iterrows():
        risk_class = "high" if row["risk_score"] >= 0.7 else "med" if row["risk_score"] >= 0.4 else "low"
        label_text = "⚠ At Risk" if row["risk_label"] else "OK"
        table_rows += f"""
        <tr class="{risk_class}">
          <td>{row['sku_id']}</td>
          <td>{row.get('category', '—')}</td>
          <td>{row['on_hand_qty']:.0f}</td>
          <td>{row['safety_stock_qty']:.0f}</td>
          <td>{row['avg_lead_time_days']:.1f}d</td>
          <td>{row.get('days_of_supply', 0):.1f}d</td>
          <td><span class="badge {risk_class}">{row['risk_score']:.0%}</span></td>
          <td>{label_text}</td>
        </tr>"""

    generated = datetime.now().strftime("%B %d, %Y at %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Supply Chain Risk Radar</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.min.js"></script>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: #f4f6f9; color: #2c3e50; }}
  header {{ background: #1F6B75; color: white; padding: 20px 32px; }}
  header h1 {{ font-size: 1.5rem; font-weight: 600; }}
  header p  {{ font-size: 0.85rem; opacity: 0.8; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
           padding: 24px 32px 0; }}
  .card {{ background: white; border-radius: 8px; padding: 20px;
           box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  .card .num {{ font-size: 2rem; font-weight: 700; color: #1F6B75; }}
  .card .lbl {{ font-size: 0.8rem; color: #7f8c8d; margin-top: 4px; }}
  .chart-wrap {{ background: white; border-radius: 8px; margin: 24px 32px 0;
                 padding: 24px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  .chart-wrap h2 {{ font-size: 1rem; font-weight: 600; margin-bottom: 16px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th {{ background: #f8f9fa; text-align: left; padding: 10px 12px;
        border-bottom: 2px solid #dee2e6; font-weight: 600; color: #495057; }}
  td {{ padding: 9px 12px; border-bottom: 1px solid #f0f0f0; }}
  tr.high td {{ background: #fff5f5; }}
  tr.med  td {{ background: #fffbf0; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 12px;
            font-weight: 600; font-size: 0.8rem; }}
  .badge.high {{ background: #fde8e8; color: #c0392b; }}
  .badge.med  {{ background: #fef3e2; color: #d68910; }}
  .badge.low  {{ background: #e8f8f0; color: #1e8449; }}
  footer {{ text-align: center; padding: 24px; font-size: 0.75rem; color: #aaa; }}
</style>
</head>
<body>

<header>
  <h1>📦 Supply Chain Risk Radar</h1>
  <p>Generated {generated} &nbsp;·&nbsp; {total} SKUs analysed</p>
</header>

<div class="grid">
  <div class="card">
    <div class="num">{total}</div>
    <div class="lbl">Total SKUs</div>
  </div>
  <div class="card">
    <div class="num" style="color:#c0392b">{at_risk_count}</div>
    <div class="lbl">At-Risk SKUs</div>
  </div>
  <div class="card">
    <div class="num">{at_risk_count/total:.0%}</div>
    <div class="lbl">Risk Rate</div>
  </div>
</div>

<div class="chart-wrap">
  <h2>Top 20 SKUs by Risk Score</h2>
  <canvas id="riskChart" height="80"></canvas>
</div>

<div class="chart-wrap">
  <h2>Detailed Risk Table</h2>
  <table>
    <thead>
      <tr>
        <th>SKU</th><th>Category</th><th>On Hand</th><th>Safety Stock</th>
        <th>Lead Time</th><th>Days of Supply</th><th>Risk Score</th><th>Status</th>
      </tr>
    </thead>
    <tbody>{table_rows}</tbody>
  </table>
</div>

<footer>Supply Chain Risk Radar &nbsp;·&nbsp; github.com/dakshitap/supply-chain-risk-radar</footer>

<script>
const ctx = document.getElementById('riskChart');
new Chart(ctx, {{
  type: 'bar',
  data: {{
    labels: {json.dumps(labels)},
    datasets: [{{
      label: 'Risk Score',
      data: {json.dumps(scores)},
      backgroundColor: {json.dumps(colours)},
      borderRadius: 4,
    }}]
  }},
  options: {{
    plugins: {{ legend: {{ display: false }} }},
    scales: {{
      y: {{ min: 0, max: 1, ticks: {{ format: {{ style: 'percent' }} }} }},
      x: {{ ticks: {{ maxRotation: 45 }} }}
    }}
  }}
}});
</script>
</body>
</html>"""

    output_path.write_text(html)
    print(f"✅ Dashboard written to {output_path}")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    args = parser.parse_args()

    df = load(args.data)
    df = predict(df)
    build_dashboard(df)
