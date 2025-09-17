# ------------- Metadata -------------
.PHONY: env clean dbt_run dbt_test pipeline help clean_account clean_customer


# ------------- Reusable Variables -----------
PY=python -m
VENV= venv
ACTIVATE=. $(VENV)/Scripts/activate

DBT=dbt --project-dir dbt_bank_churn --profiles-dir dbt_bank_churn
SEEDS=dbt_bank_churn/seeds/clean_account.csv dbt_bank_churn/seeds/clean_customer.csv

# ------------- FAST HELP  ----------------------
help:
	@echo "Commands disponible:"
	@echo "  make env                -> Creat environment"
	@echo "  make clean_account      -> Clean dataset account"
	@echo "  make clean_customer     -> Clean dataset customer"
	@echo "  make dbt_run    		 -> Run dbt (deps, seed, run)"
	@echo "  make dbt_test   		 -> Run tests of dbt"
	@echo "  make pipeline   		 -> All: env + clean_account + clean_customer + dbt_run + dbt_test"

# ------------- Create env & install deps -----
env:
	@test -d $(VENV) || $(PY) venv $(VENV)
	@$(ACTIVATE) && python -m pip install -U pip
	@$(ACTIVATE) && python -m pip install -r requirements.txt

# ------------- Clean  ----------------
clean:
	- rm -rf dbt_bank_churn/target .pytest_cache .mypy_cache __pycache__ logs/*.log


# ------------- Load data ----------------------

dbt_bank_churn/seeds:
	mkdir -p dbt_bank_churn/seeds

clean_account: | dbt_bank_churn/seeds
	@$(ACTIVATE) && python scr/clean.py \
		--in data_raw/Bank_Churn_Account_Info.csv \
		--out dbt_bank_churn/seeds/clean_account.csv \
		--dataset account

clean_customer: | dbt_bank_churn/seeds
	@$(ACTIVATE) && python scr/clean.py \
		--in data_raw/Bank_Churn_Customer_Info.csv \
		--out dbt_bank_churn/seeds/clean_customer.csv \
		--dataset customer

# ------------- Run dbt ----------------------
dbt_run:
	@$(ACTIVATE) && cd dbt_bank_churn && dbt deps
	@$(ACTIVATE) && cd dbt_bank_churn && dbt seed
	@$(ACTIVATE) && cd dbt_bank_churn && dbt run

dbt_test:
	@$(ACTIVATE) && cd dbt_bank_churn && dbt test

# ------------ Create Docs & SEED

dbt_docs:
	@$(ACTIVATE) && cd dbt_bank_churn && dbt docs generate
	@$(ACTIVATE) && cd dbt_bank_churn && dbt docs serve

dbt_seed: $(SEEDS)
	@$(ACTIVATE) && cd dbt_bank_churn && dbt seed


# ------------- Pipeline complete  -----------------
# 
pipeline: env clean_account clean_customer dbt_run dbt_test
	@echo "Pipeline complete, To generate docs and serve: make dbt_docs"
