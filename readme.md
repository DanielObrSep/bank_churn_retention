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
├── notebooks/              # Cleaning and analysis
│   ├── see_data.ipynb
├── reports/                # Power BI .pbix and screenshots
├── scr/
│   ├── clean.py            # Cleaning python
├── requirements.txt        # Python dependencies
├── .gitignore              # Excludes .duckdb, target/, checkpoints, etc.
├── README.md               # This file
├──MAKEFILE                 # Automation commands (env, clean, dbt, docs)
└── dev.duckdb              # DuckDB database file
```

# CREATE ENV
make env                    # Generates VENV

# CLEANING & GENERATE SEED
make clean_account          # RUN CLEANING DATABASE ACCOUNT
make clean_customer         # RUN CLEANING DATABASE CUSTOMER

# dbt
make dbt_run     # dbt deps + dbt seed + dbt run
make dbt_test    # dbt test
make dbt_docs    # dbt docs generate + dbt docs serve

# Pipeline completo
make pipeline    # env + clean + clean_account + clean_customer + dbt_run + dbt_test



