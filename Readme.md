# 🛒 ShopFlow: Daily Sales Data Pipeline

An end-to-end data engineering project that takes messy daily online-shop orders, cleans them, and turns them into business-ready reports and a Power BI dashboard.

## 🏗️ Architecture

```
Python (generate orders + fetch exchange rates)
        ↓  CSV / JSON files
Databricks Volume (shopflow_raw)  ← new file arrives → pipeline starts automatically
        ↓
🥉 Bronze  → raw data, loaded as-is
🥈 Silver  → cleaned: duplicates removed, bad quantities dropped, prices filled, dates fixed, all prices converted to GBP
🥇 Gold    → business tables: sales by country, sales by product, daily sales
        ↓
❄️ Snowflake (SHOPFLOW.GOLD) → serving layer + SQL business reports
        ↓
📊 Power BI dashboard
```

## 🧰 Tools Used
| Area | Tool |
|---|---|
| Data generation | Python (`random`, `csv`, `datetime`) |
| External data | Frankfurter exchange-rate API (`requests`) |
| Processing | Databricks, PySpark, Delta tables |
| Orchestration | Databricks Jobs (manual, scheduled, and file-arrival triggers) |
| Warehouse | Snowflake |
| Reporting | SQL (window functions), Power BI |
| Version