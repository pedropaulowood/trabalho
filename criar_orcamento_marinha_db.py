from pathlib import Path
import os
import sqlite3

import pandas as pd

DB_NAME = "orcamento_marinha.db"

FILES_TO_TABLES = [
    ("planos_20260220183156.xls", "planos"),
    ("planos_meta_20260220183152.xls", "planos_meta"),
    ("ai_20260220182056.xls", "ai"),
    ("airomeu_20260220182321.xls", "ai_reserva"),
    ("ai_nd_proposta_orcamentaria_20260220182238.xls", "ai_nd_proposta"),
    ("ai_conograma_fisico_financeiro_20260220182117.xls", "ai_cronograma"),
    ("nd_20260220183425.xls", "nd"),
    ("fr_20260220183410.xls", "fr"),
    ("pt_20260220183336.xls", "pt"),
    ("ptres_20260220183341.xls", "ptres"),
    ("uo_20260220183246.xls", "uo"),
    ("usuarios_20260220183217.xls", "usuarios"),
    ("estrutura_orcamentaria_20260220182332.xls", "estrutura_orcamentaria"),
]


def clean_column_name(col: object) -> str:
    return str(col).replace("\t", "").strip()


def load_dataframe(file_name: str) -> pd.DataFrame:
    df = pd.read_excel(file_name, dtype=str)

    if file_name == "ai_20260220182056.xls":
        df.columns = [clean_column_name(col) for col in df.iloc[0].tolist()]
        df = df.iloc[1:].reset_index(drop=True)
    else:
        df.columns = [clean_column_name(col) for col in df.columns]

    return df


def main() -> None:
    missing_files = [fname for fname, _ in FILES_TO_TABLES if not Path(fname).exists()]
    if missing_files:
        raise FileNotFoundError(
            "Os seguintes arquivos .xls não foram encontrados no diretório atual:\n"
            + "\n".join(f"- {name}" for name in missing_files)
        )

    conn = sqlite3.connect(DB_NAME)
    try:
        for file_name, table_name in FILES_TO_TABLES:
            df = load_dataframe(file_name)
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            print(f"Tabela '{table_name}' importada: {df.shape[0]} linhas, {df.shape[1]} colunas")

        conn.commit()
    finally:
        conn.close()

    size_kb = os.path.getsize(DB_NAME) / 1024
    print(f"Arquivo '{DB_NAME}' criado com tamanho de {size_kb:.2f} KB")


if __name__ == "__main__":
    main()
