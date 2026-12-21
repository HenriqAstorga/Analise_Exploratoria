import json
from pathlib import Path

import numpy as np
import pandas as pd



PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR.parent / "data"
DOCS_DIR = PROJECT_DIR.parent / "docs"
df = pd.read_csv(DATA_DIR / "data.csv", sep=";")


def check_duplicates(df):
#Aqui vamos extrair o que está duplicado considerando o "Id_Venda" como parametro 
    duplicates = {}

    duplicate_count = df.duplicated(subset=["id_venda"]).sum()
    duplicate_pct = (duplicate_count / len(df)) * 100 if len(df) > 0 else 0.0

    duplicates["quantidade"] = int(duplicate_count)
    duplicates["percentual"] = round(float(duplicate_pct), 2)

    print("Duplicados obtidos...")
    return df, duplicates


def check_nulls(df):
    #Identifica colunas com valores nulos e calcula o percentual em relação ao total de linhas.
    nulls = {}

    for column in df.columns:
        if df[column].isnull().any():
            null_count = int(df[column].isnull().sum())
            null_pct = round(float((null_count / len(df)) * 100), 2) if len(df) > 0 else 0.0

            nulls[column] = {
                "quantidade": null_count,
                "percentual": null_pct,
            }
    print("Nulos obtidos...")

    return df, nulls


def check_outliers(df):
    #Detecta outliers numéricos pelo método IQR (1.5x), exibindo apenas colunas acima de 5%.

    outliers = {}
    # Remove id_venda porque identificadores não possuem distribuição estatística
    numeric_cols = df.select_dtypes(include=[np.number]).columns.drop("id_venda", errors="ignore")

    for column in numeric_cols:
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outlier_rows = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
        outlier_count = int(len(outlier_rows))
        outlier_pct = round(float((outlier_count / len(df)) * 100), 2) if len(df) > 0 else 0.0

        # Filtra > 5% para manter o relatório executivo focado apenas em distorções relevantes
        if outlier_pct > 5:
            outliers[column] = {
                "quantidade": outlier_count,
                "percentual": outlier_pct,
            }
    print("Outliers obtidos...")

    return df, outliers


def check_central_tendency(df):

    #Calcula média, mediana, desvio padrão e CV para colunas numéricas com dispersão relevante.
    central_tendency = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns.drop("id_venda", errors="ignore")

    for column in numeric_cols:
        mean_val = round(float(df[column].mean()), 2)
        median_val = round(float(df[column].median()), 2)
        std_val = round(float(df[column].std()), 2)

        # Ignora colunas constantes (desvio == 0) e evita divisão por zero quando a média é 0
        if std_val != 0 and mean_val != 0:
            cv_val = round((std_val / mean_val) * 100, 2)
            # Registra apenas colunas com desvio padrão > 5 para evitar ruído com campos de baixa variação
            if std_val > 5:
                central_tendency[column] = {
                    "media": mean_val,
                    "mediana": median_val,
                    "desvio_padrao": std_val,
                    "coeficiente_variacao": cv_val,
                }
    print("Informações de tendência central obtidas...")

    return df, central_tendency


def sales_metrics(df):

    #Calcula faturamento bruto/líquido e os 5 principais produtos, canais de venda e estados por receita.
    revenue = {}

    # Multiplica linha a linha antes de somar para não inflar o faturamento bruto
    gross_revenue = round(float((df["preco_unitario"] * df["quantidade"]).sum()), 2)
    # A coluna valor_total já considera os descontos aplicados em cada venda
    net_revenue = round(float(df["valor_total"].sum()), 2)

    # Ordena por valor_total em vez de quantidade para destacar onde a receita está concentrada
    top_products = df.groupby("produto")["valor_total"].sum().round(2).nlargest(5).to_dict()
    top_channels = df.groupby("canal_venda")["valor_total"].sum().round(2).nlargest(5).to_dict()
    top_states = df.groupby("estado")["valor_total"].sum().round(2).nlargest(5).to_dict()

    revenue["faturamento_total"] = gross_revenue
    revenue["faturamento_liquido"] = net_revenue
    revenue["top_produto"] = top_products
    revenue["top_canal_vendas"] = top_channels
    revenue["top_estado"] = top_states

    print('Métricas de vendas obtidas...')

    return df, revenue


def temporal_behavior(df):
    #Analisa o faturamento anual e extrai os 3 melhores e 2 piores meses de cada ano.
    temporal = {}

    # Converte datas inválidas para NaT e remove essas linhas para o resample não falhar
    dates = pd.to_datetime(df["data_venda"], errors="coerce")
    valid_df = df.assign(data_venda=dates).dropna(subset=["data_venda"])

    if valid_df.empty:
        return df, temporal

    yearly = valid_df.groupby(valid_df["data_venda"].dt.year)["valor_total"].sum().round(2)
    temporal["faturamento_por_ano"] = {str(year): float(value) for year, value in yearly.items()}

    # Reagrupa por fim de mês ('ME') para comparar o desempenho mensal dentro de cada ano
    monthly = valid_df.set_index("data_venda")["valor_total"].resample("ME").sum().round(2)

    highlights_by_year = {}
    for year, year_series in monthly.groupby(monthly.index.year):
        best_3 = year_series.nlargest(3)
        worst_2 = year_series.nsmallest(2)

        highlights_by_year[str(year)] = {

            "3_melhores_meses": {
                date.strftime("%Y-%m"): float(value) for date, value in best_3.items()
            },
            "2_piores_meses": {
                date.strftime("%Y-%m"): float(value) for date, value in worst_2.items()
            },
        }

    temporal["meses_por_ano"] = highlights_by_year
    print('Comportamento temporal obtido...')

    return df, temporal


def export_analysis_json(df):

    #Executa todas as análises exploratórias e salva o resumo estruturado em dados.json.
    df, central_tendency = check_central_tendency(df)
    df, outliers = check_outliers(df)
    df, nulls = check_nulls(df)
    df, duplicates = check_duplicates(df)
    df, revenue = sales_metrics(df)
    df, temporal = temporal_behavior(df)

    data = {
        "dados": {
            "estatisticas_descritivas": central_tendency,
            "outliers": outliers,
            "nulos": nulls,
            "duplicados": duplicates,
            "principais_indicadores": revenue,
            "comportamento_temporal": temporal,
        }
    }
    

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    with open(DOCS_DIR / "dados.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    return data



