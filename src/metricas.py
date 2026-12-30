
import pandas as pd


# ==========================================
# INDICADORES GERAIS
# ==========================================

def pedidos_concluidos(df):
    return df[df["status"] == "concluido"].copy()


def receita_total(df):
    validos = pedidos_concluidos(df)
    return float(validos["receita"].sum())


def total_pedidos(df):
    return pedidos_concluidos(df)["pedido_id"].nunique()


def produtos_vendidos(df):
    return int(pedidos_concluidos(df)["quantidade"].sum())


def clientes_unicos(df):
    return pedidos_concluidos(df)["cliente_id"].nunique()


def ticket_medio(df):
    pedidos = total_pedidos(df)

    if pedidos == 0:
        return 0.0

    return receita_total(df) / pedidos


def taxa_cancelamento(df):
    total = df["pedido_id"].nunique()

    cancelados = df.loc[
        df["status"] == "cancelado", "pedido_id"
    ].nunique()

    return (cancelados / total) * 100 if total else 0.0


def receita_por_mes(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )


# ==========================================
# ANÁLISE POR CATEGORIA
# ==========================================

def receita_por_categoria(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("categoria", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
    )


def quantidade_por_categoria(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("categoria", as_index=False)["quantidade"]
        .sum()
        .sort_values("quantidade", ascending=False)
    )


# ==========================================
# ANÁLISE GEOGRÁFICA
# ==========================================

def vendas_por_cidade(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("cidade")
        .agg(
            pedidos=("pedido_id", "nunique"),
            receita=("receita", "sum"),
            clientes=("cliente_id", "nunique"),
        )
        .reset_index()
        .sort_values("pedidos", ascending=False)
    )


def ticket_medio_por_cidade(df):
    validos = pedidos_concluidos(df)

    resultado = (
        validos.groupby("cidade")
        .agg(
            receita=("receita", "sum"),
            pedidos=("pedido_id", "nunique"),
        )
        .reset_index()
    )

    resultado["ticket_medio"] = (
        resultado["receita"] / resultado["pedidos"]
    )

    return resultado.sort_values(
        "ticket_medio", ascending=False
    )


def clientes_por_cidade(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("cidade", as_index=False)["cliente_id"]
        .nunique()
        .rename(columns={"cliente_id": "clientes"})
        .sort_values("clientes", ascending=False)
    )


# ==========================================
# ANÁLISE DE PRODUTOS
# ==========================================

def vendas_por_produto(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("produto")
        .agg(
            quantidade=("quantidade", "sum"),
            receita=("receita", "sum"),
        )
        .reset_index()
        .sort_values("quantidade", ascending=False)
    )


def produtos_menos_vendidos(df):
    return vendas_por_produto(df).sort_values(
        "quantidade", ascending=True
    )


# ==========================================
# ANÁLISE DE CLIENTES
# ==========================================

def compras_por_cliente(df):
    validos = pedidos_concluidos(df)

    return (
        validos.groupby("cliente_id")
        .agg(
            pedidos=("pedido_id", "nunique"),
            valor_gasto=("receita", "sum"),
        )
        .reset_index()
        .sort_values("valor_gasto", ascending=False)
    )


def clientes_recorrentes(df):
    clientes = compras_por_cliente(df)

    return int((clientes["pedidos"] > 1).sum())


def gasto_medio_por_cliente(df):
    clientes = compras_por_cliente(df)

    if clientes.empty:
        return 0.0

    return float(clientes["valor_gasto"].mean())


def frequencia_media_compra(df):
    clientes = compras_por_cliente(df)

    if clientes.empty:
        return 0.0

    return float(clientes["pedidos"].mean())
