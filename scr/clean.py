import pandas as pd
import re
from pathlib import Path
import argparse
import unicodedata

try: 
    import duckdb
except Exception: 
    duckdb = None

#--------- Utilites------------

def info(msg:str) -> None:
    print(f"[Info] {msg}")

def fail_if_missing(path:Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"No existe: {path}")
    
def ensurance_path(path: Path) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)

def sanitize_ident(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"Nombre de tabla inválido: {name}")
    return name

#---------- CLEAN COLUMNS------------------

def standardize_all_columns(df: pd.DataFrame) -> pd.DataFrame:
    def _to_snake(name: str) -> str:
        if name is None:
            return ""
        s = str(name).strip()
        s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
        s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
        s = re.sub(r"([A-Z]+)([A-Z][a-z0-9])", r"\1_\2", s)
        s = re.sub(r"([a-zA-Z])([0-9])", r"\1_\2", s)
        s = re.sub(r"([0-9])([a-zA-Z])", r"\1_\2", s)
        s = re.sub(r"[^A-Za-z0-9]+", "_", s)
        s = s.lower()
        s = re.sub(r"_+", "_", s).strip("_")
        return s

    out = df.copy()
    raw_cols = ["" if c is None else str(c).strip() for c in out.columns]
    keep_mask = [(c != "") and (c.lower() != "nan") for c in raw_cols]
    out = out.loc[:, keep_mask]
    out = out.replace(r"^\s*$", pd.NA, regex=True).dropna(axis=1, how="all")
    out.columns = [_to_snake(c) for c in out.columns]
    return out.reset_index(drop=True)

#------------ ClEAN DATA------------------


def clean_account (df:pd.DataFrame) -> pd.DataFrame:
    out= df.copy()

    tmp = out["balance"].astype(str).str.extract(r"([^\d\.,\-]+)?\s*([\-\d,\.]+)")
    out["balance_currency"] = tmp[0].fillna("")
    out["balance_value"] = pd.to_numeric(tmp[1].str.replace(",", "", regex=False), errors="coerce").astype("Float64")
    out = out[out["balance_value"].notna()]

    out['num_of_products']= pd.to_numeric(out['num_of_products'], errors='coerce').astype("Float64")

    out["has_cr_card"] = out["has_cr_card"].astype(str).str.lower().str.strip()
    out = out[out["has_cr_card"].isin(["yes", "no"])]

    out["tenure"] = pd.to_numeric(out["tenure"], errors="coerce").astype("Int64")

    out["is_active_member"] = out["is_active_member"].astype(str).str.lower().str.strip()
    out = out[out["is_active_member"].isin(["yes", "no"])]

    out['exited'] = pd.to_numeric(out["exited"], errors="coerce").astype("Int64")
    out = out[out["exited"].isin([0, 1])]

    out = out.dropna(subset=['customer_id','balance_value'])
    out = out.drop_duplicates(subset=['customer_id'])
    out = out.drop(columns=["balance"], errors="ignore")
    return out.reset_index(drop=True)

def clean_customer(df:pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    
    out["surname"]   = out["surname"].astype(str).str.replace(r"[^a-zA-Z]", "", regex=True).str.strip().str.lower()

    out['credit_score']= pd.to_numeric(out['credit_score'],errors= "coerce").astype("Int64")

    out["geography"] = out["geography"].astype(str).str.replace(r"[^a-zA-Z]", "", regex=True).str.strip().str.lower()
    countries = {
        "fra": "france",
        "french": "france"
    }
    out['geography']= out["geography"].replace(countries)

    out["gender"] = out["gender"].astype(str).str.replace(r"[^a-zA-Z]", "", regex=True)
    
    out['age']= pd.to_numeric(out["age"],errors= "coerce").astype("Int64")

    out['tenure']= pd.to_numeric(out["tenure"],errors= "coerce").astype("Int64")

    tmp = out['estimated_salary'].astype(str).str.extract(r"([^\d\.,\-]+)?\s*([\-\d,\.]+)")
    out['estimated_salary_currency']= tmp[0].fillna("")
    out['estimated_salary_value']= pd.to_numeric(tmp[1].str.replace(","," ",regex=False),errors="coerce").astype("Float64")
    out= out[(out['estimated_salary_value'].notna())]
                                             
    out = out.dropna(subset=['customer_id'])
    out = out.drop_duplicates(subset=['customer_id'])
    out = out.drop(columns=["estimated_salary"], errors="ignore")
    return out.reset_index(drop=True)

#------- DUCKDB ------------

def save_duckdb(df: pd.DataFrame, db_path: Path, table: str | None = None, mode: str = "replace", dataset: str | None = None,
    layer: str = "clean", ) -> str:
    if duckdb is None:
        info("duckdb no disponible?; omitiendo db")
        return "duckdb no disponible"
    
    if table is None:
        if not dataset:
            raise ValueError("Debes poner table= o dataset= para cambiar elegir la tabla")
        table= f"{layer}_{sanitize_ident(dataset)}"
    else:
        table= sanitize_ident(table)
    
    ensurance_path(db_path)
    with duckdb.connect(str(db_path)) as con:
        con.register("df_clean",df)
        if mode == "replace":
            con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM df_clean")
        elif mode == "append":
            con.execute(f"CREATE TABLE IF NOT EXISTS {table} AS SELECT * FROM df_clean where 1=0")
            con.execute(f"INSERT INTO {table} SELECT * FROM df_clean")
        else:
            raise ValueError("mode debe ser 'replace' o 'append'")
    info(f"Tabla escrita {table} en {db_path}")
    return table

#----------------- COMANDS ---------------------

def parse_args() -> argparse.Namespace:
    p= argparse.ArgumentParser( 
        description= " Limpieza csv-raw a csv_clean"
    )
    p.add_argument("--in", dest= "inp", required= True, help= "Ruta de excel de entrada")
    p.add_argument("--out", dest= "out", required= True,  help= "Ruta de excel de salida")
    p.add_argument("--duckdb", dest= "duckdb_path", default= None, help= "Ruta duckdb (opcional)")
    p.add_argument("--dataset", dest= "dataset", required= True, help= "Nombre logico del dataset (customer o account)")
    p.add_argument("--mode", dest= "mode", choices=["replace", "append"], default="replace", help="Modo DuckDB")
    return p.parse_args()

#----------------- MAIN ------------------------

def main() -> None:
    args = parse_args()
    inp = Path(args.inp).resolve()
    out = Path(args.out).resolve()
    if not inp.exists():
        raise ValueError(f"No existe {inp}")
    
    if inp.suffix.lower() in (".xlsx",".xls"):
        df= pd.read_excel(inp)
    else:
        df= pd.read_csv(inp)
    
    df = standardize_all_columns(df)

    info(f"Previo | rows ={df.shape[0]} cols={df.shape[1]}")
    cleaners = {
        "account" : clean_account,
        "customer" : clean_customer
    }

    cleaner = cleaners.get(args.dataset, standardize_all_columns)
    df_clean = cleaner(df)

    info(f"Post | rows ={df_clean.shape[0]} cols={df_clean.shape[1]}")

    ensurance_path(out)
    df_clean.to_csv(out, index= False, encoding= "utf-8-sig")
    info(f"CSV escrito: {out}")
    
    if args.duckdb_path:
        save_duckdb(
            df_clean,
            db_path= Path(args.duckdb_path).resolve(),
            dataset= args.dataset,
            mode= args.mode
        )
    
    info("Fin")

if __name__ == "__main__":
    main()
    


