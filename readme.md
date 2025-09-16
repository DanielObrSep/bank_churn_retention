# BANK_CHURN_RETENTION

This project is a fully reproducible data pipeline and BI dashboard for analizing customer banking information. It covers data ingestion, transformation, testing, analysis, and visualization using dbt, DuckDB, Python, and Power BI.

# Tech Stack

- dbt (with DuckDB as the engine)  
- Python (pandas, pathlib, os, duckdb, argparse, re, unicodedata)  
- Power BI (for final dashboard)  

# Project Structure

```
BANK_CHURN_RETENTION/
├── data_raw/               # Original CSV file from Maven Analytics
├── dbt_bank_churn/         # dbt project (staging, marts, tests,seeds)
├── notebooks/              # Cleaning, analysis, and export
│   ├── see_data.ipynb
├── reports/                # Power BI .pbix and screenshots
|__ scr/                    # cleaning python
├── requirements.txt        # Python dependencies
├── .gitignore              # Excludes .duckdb, target/, checkpoints, etc.
├── README.md               # This file
└── dev.duckdb              # DuckDB database file
```




