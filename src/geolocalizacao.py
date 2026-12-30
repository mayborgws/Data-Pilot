
import pandas as pd


COORDENADAS_CIDADES = {
    "São Paulo": (-23.5505, -46.6333),
    "Rio de Janeiro": (-22.9068, -43.1729),
    "Brasília": (-15.7939, -47.8828),
    "Curitiba": (-25.4284, -49.2733),
    "Manaus": (-3.1190, -60.0217),
    "Recife": (-8.0476, -34.8770),
    "Salvador": (-12.9777, -38.5016),
    "Fortaleza": (-3.7319, -38.5267),
    "Goiânia": (-16.6869, -49.2648),
    "Belo Horizonte": (-19.9167, -43.9345),
    "Florianópolis": (-27.5954, -48.5480),
    "Porto Alegre": (-30.0346, -51.2177),
}


def adicionar_coordenadas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adiciona latitude e longitude ao DataFrame
    com base no nome da cidade.
    """

    resultado = df.copy()

    resultado["latitude"] = resultado["cidade"].map(
        lambda cidade: COORDENADAS_CIDADES.get(cidade, (None, None))[0]
    )

    resultado["longitude"] = resultado["cidade"].map(
        lambda cidade: COORDENADAS_CIDADES.get(cidade, (None, None))[1]
    )

    return resultado


def dados_geograficos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Agrupa o faturamento por cidade e adiciona
    as coordenadas geográficas.
    """

    dados = df.copy()

    dados = dados[dados["status"] == "concluido"]

    resultado = (
        dados.groupby("cidade", as_index=False)
        .agg(
            faturamento=("receita", "sum"),
            pedidos=("pedido_id", "nunique"),
        )
    )

    resultado = adicionar_coordenadas(resultado)

    return resultado.dropna(subset=["latitude", "longitude"])
