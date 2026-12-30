import os
import pandas as pd

# 1. Carregamento dos dado
df = pd.read_csv('data/sales.csv')

# 2. Exploração inicial
print("---Diagnóstico inicial---")
print(df.head())
print(df.shape)
print(df.dtypes)
print("-"*30)

# 3. Tratamento dos dados
df['data'] = pd.to_datetime(df['data'], errors='coerce')
df['mes'] = df['data'].dt.to_period('M').astype(str)
df['status'] = df['status'].str.strip().str.lower()
df = df.drop_duplicates()

# 4. Engenharia de atributos
df['receita'] = df['quantidade'] * df['preco_unitario']

os.makedirs('data_processed', exist_ok=True)
df.to_csv('data_processed/sales_clean.csv', index=False, decimal=",", sep=";")
print("\n[Sucesso] Dados tratados e salvos em 'data_processed/sales_clean.csv'.")

